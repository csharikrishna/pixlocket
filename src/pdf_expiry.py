"""Experimental, document-only expiry for static PDFs (not DRM)."""
from datetime import datetime, timedelta, timezone
from io import BytesIO

from pypdf import PdfReader, PdfWriter
from pypdf.actions import JavaScript
from pypdf.generic import (
    ArrayObject, DecodedStreamObject, DictionaryObject, NameObject, TextStringObject,
)

MAX_PDF_BYTES = 3 * 1024 * 1024
MAX_OUTPUT_BYTES = 4 * 1024 * 1024
MAX_PAGES = 100
MAX_MINUTES = 30 * 24 * 60
LAYER = "PixLocket time-limited pages"


class PdfExpiryError(ValueError):
    pass


def _dict(**items):
    return DictionaryObject({NameObject('/' + key): value for key, value in items.items()})


def _name(value):
    return NameObject('/' + value)


def _stream(writer, data):
    stream = DecodedStreamObject()
    stream.set_data(data)
    return writer._add_object(stream)


def _cover(writer, deadline):
    page = writer.add_blank_page(width=612, height=792)
    page[_name('Resources')] = _dict(Font=_dict(F1=_dict(
        Type=_name('Font'), Subtype=_name('Type1'), BaseFont=_name('Helvetica'))))
    lines = [
        (26, 'PixLocket | Time-limited PDF'),
        (15, 'Expires: ' + deadline.strftime('%Y-%m-%d %H:%M:%S UTC')),
        (12, 'Open in Adobe Acrobat Reader desktop with JavaScript enabled.'),
        (12, 'The original pages are intended to appear only before expiry.'),
        (12, 'After expiry, compatible viewers keep those pages hidden.'),
        (12, 'This is experimental: not encryption or reliable access control.'),
        (12, 'Other readers may ignore the expiry. Do not use for secrets.'),
        (12, 'No files are deleted. No network or background task is used.'),
    ]
    commands = ['0.97 0.94 0.90 rg 0 0 612 792 re f', '0.15 0.10 0.10 rg']
    for i, (size, line) in enumerate(lines):
        commands.append(f'BT /F1 {size} Tf 54 {685 - i * 39} Td ({line}) Tj ET')
    page[_name('Contents')] = _stream(writer, '\n'.join(commands).encode('ascii'))


def build_expiring_pdf(raw: bytes, minutes: int, *, now: datetime | None = None):
    """Return (PDF bytes, UTC deadline); original content is still extractable."""
    if not isinstance(minutes, int) or isinstance(minutes, bool) or not 1 <= minutes <= MAX_MINUTES:
        raise PdfExpiryError('Choose a duration between 1 minute and 30 days.')
    if not raw.startswith(b'%PDF-') or len(raw) > MAX_PDF_BYTES:
        raise PdfExpiryError('Upload a PDF no larger than 3 MB.')
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise PdfExpiryError('Creation time must include a timezone.')
    deadline = (now.astimezone(timezone.utc) + timedelta(minutes=minutes)).replace(microsecond=0)
    try:
        reader = PdfReader(BytesIO(raw), strict=False)
        if reader.is_encrypted:
            raise PdfExpiryError('Password-protected PDFs are not supported.')
        root = reader.root_object
        if any(key in root for key in ('/AcroForm', '/OCProperties', '/Perms', '/Collection', '/AA')):
            raise PdfExpiryError('Forms, signatures, portfolios and existing layers are not supported.')
        names = root.get('/Names')
        names_obj = names.get_object() if names is not None else None
        if isinstance(names_obj, DictionaryObject) and any(key in names_obj for key in ('/JavaScript', '/EmbeddedFiles')):
            raise PdfExpiryError('PDFs containing embedded scripts or attachments are not supported.')
        if not 1 <= len(reader.pages) <= MAX_PAGES:
            raise PdfExpiryError('Use a PDF with 1–100 pages.')
        writer = PdfWriter()
        writer.pdf_header = '%PDF-1.7'
        _cover(writer, deadline)
        layer = writer._add_object(_dict(Type=_name('OCG'), Name=TextStringObject(LAYER)))
        writer.root_object[_name('OCProperties')] = _dict(
            OCGs=ArrayObject([layer]), D=_dict(BaseState=_name('OFF'),
            OFF=ArrayObject([layer]), Order=ArrayObject([layer])))
        for original in reader.pages:
            raw_annots = original.get('/Annots')
            annots = raw_annots.get_object() if raw_annots is not None else []
            if isinstance(annots, (ArrayObject, list, tuple)) and any(
                a is not None and a.get_object().get('/Subtype') != '/Link' for a in annots
            ):
                raise PdfExpiryError('PDFs with comments, widgets or other annotations are not supported.')
            page = writer.add_page(original, excluded_keys=('/Annots', '/AA', '/B', '/Metadata', '/PieceInfo'))
            resources = DictionaryObject(page['/Resources']) if '/Resources' in page else DictionaryObject()
            properties = DictionaryObject(resources['/Properties']) if '/Properties' in resources else DictionaryObject()
            if '/PixLocketExpiry' in properties:
                raise PdfExpiryError('The PDF already uses a reserved layer name.')
            properties[_name('PixLocketExpiry')] = layer
            resources[_name('Properties')] = properties
            page[_name('Resources')] = resources
            # Keep the existing streams compressed; wrap the page in marked content.
            contents = page.get('/Contents')
            parts = [] if contents is None else (list(contents.get_object()) if isinstance(contents.get_object(), ArrayObject) else [contents])
            page[_name('Contents')] = ArrayObject([
                _stream(writer, b'/OC /PixLocketExpiry BDC\n'), *parts,
                _stream(writer, b'\nEMC\n')])
        stamp = int(deadline.timestamp() * 1000)
        writer.add_open_action(
            JavaScript(
                '(function(doc){\n'
                f'  var valid = new Date().getTime() < {stamp};\n'
                '  try {\n'
                '    var layers = doc.getOCGs() || [];\n'
                f'    for (var i=0; i<layers.length; i++) if (layers[i].name === "{LAYER}") layers[i].state = valid;\n'
                '    if (typeof doc.dirty === "boolean") doc.dirty = false;\n'
                '  } catch (e) {}\n'
                '  if (!valid) app.alert("Document expired. Contact the sender for a new copy.");\n'
                '})(this);'
            )
        )
        writer.add_metadata({'/Title': 'PixLocket time-limited PDF', '/Subject': 'Experimental expiry; not DRM',
                             '/PixLocketExpiryUTC': deadline.isoformat()})
        out = BytesIO()
        writer.write(out)
        if out.tell() > MAX_OUTPUT_BYTES:
            raise PdfExpiryError('The resulting PDF exceeds 4 MB. Use a smaller source.')
        return out.getvalue(), deadline
    except PdfExpiryError:
        raise
    except Exception as exc:
        raise PdfExpiryError('The PDF could not be processed. Use a valid, static PDF.') from exc
