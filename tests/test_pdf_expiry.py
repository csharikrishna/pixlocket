from datetime import datetime, timedelta, timezone
from io import BytesIO
import unittest
import warnings

from fastapi.testclient import TestClient
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DecodedStreamObject, DictionaryObject, NameObject

from app import app
from src.pdf_expiry import (
    MAX_PDF_BYTES,
    PdfExpiryError,
    build_browser_timed_pdf_html,
    build_expiring_pdf,
)


def sample_pdf(encrypted=False):
    writer = PdfWriter()
    page = writer.add_blank_page(300, 400)
    stream = DecodedStreamObject()
    stream.set_data(b'0 0 0 rg 10 10 100 100 re f')
    page[NameObject('/Contents')] = writer._add_object(stream)
    if encrypted:
        writer.encrypt('test')
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


class PdfExpiryTests(unittest.TestCase):
    def test_three_day_deadline_and_document_structure(self):
        now = datetime(2026, 12, 6, 12, tzinfo=timezone.utc)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always', DeprecationWarning)
            raw, deadline = build_expiring_pdf(sample_pdf(), 4320, now=now)
        self.assertEqual([w for w in caught if issubclass(w.category, DeprecationWarning)], [])
        self.assertEqual(deadline, now + timedelta(days=3))
        doc = PdfReader(BytesIO(raw), strict=True)
        self.assertEqual(len(doc.pages), 2)
        self.assertIn('Expires: 2026-12-09 12:00:00 UTC', doc.pages[0].extract_text())
        self.assertEqual(float(doc.pages[1].mediabox.width), 300)
        self.assertEqual(float(doc.pages[1].mediabox.height), 400)
        root = doc.trailer['/Root']
        self.assertEqual(root['/OCProperties']['/D']['/BaseState'], '/OFF')
        self.assertEqual(len(root['/OCProperties']['/D']['/OFF']), 1)
        content = doc.pages[1].get_contents().get_data()
        self.assertIn(b'/OC /PixLocketExpiry BDC', content)
        self.assertIn(b'10 10 100 100 re f', content)
        self.assertIn(b'EMC', content)
        js = str(root['/Names']['/JavaScript']['/Names'][1].get_object()['/JS'])
        self.assertIn(f'< {int(deadline.timestamp() * 1000)}', js)
        self.assertIn('layers[i].state = valid', js)
        self.assertIn('doc.dirty = false', js)
        self.assertIn('Document expired', js)
        for unsafe in ('launchURL', 'saveAs', 'submitForm', 'setInterval', 'closeDoc'):
            self.assertNotIn(unsafe, js)

    def test_indirect_annots_landscape_and_inherited_resources(self):
        writer = PdfWriter()
        p1 = writer.add_blank_page(792, 612)
        link = writer._add_object(DictionaryObject({
            NameObject('/Type'): NameObject('/Annot'),
            NameObject('/Subtype'): NameObject('/Link'),
            NameObject('/Rect'): ArrayObject([]),
        }))
        p1[NameObject('/Annots')] = writer._add_object(ArrayObject([link]))
        s1 = DecodedStreamObject()
        s1.set_data(b'BT /F9 12 Tf 40 500 Td (Landscape page) Tj ET')
        p1[NameObject('/Contents')] = writer._add_object(s1)
        pages_node = p1['/Parent'].get_object()
        pages_node[NameObject('/Resources')] = DictionaryObject({
            NameObject('/Font'): DictionaryObject({
                NameObject('/F9'): DictionaryObject({
                    NameObject('/Type'): NameObject('/Font'),
                    NameObject('/Subtype'): NameObject('/Type1'),
                    NameObject('/BaseFont'): NameObject('/Helvetica'),
                })
            })
        })
        if '/Resources' in p1:
            del p1['/Resources']
        buf = BytesIO()
        writer.write(buf)

        out_bytes, _ = build_expiring_pdf(buf.getvalue(), 60)
        doc = PdfReader(BytesIO(out_bytes), strict=False)
        self.assertEqual(len(doc.pages), 2)
        self.assertEqual(float(doc.pages[1].mediabox.width), 792)
        self.assertEqual(float(doc.pages[1].mediabox.height), 612)
        self.assertIn('/Font', doc.pages[1]['/Resources'])
        self.assertIn('/Properties', doc.pages[1]['/Resources'])

        bad_writer = PdfWriter()
        bad_page = bad_writer.add_blank_page(300, 400)
        note = bad_writer._add_object(DictionaryObject({
            NameObject('/Type'): NameObject('/Annot'),
            NameObject('/Subtype'): NameObject('/Text'),
            NameObject('/Rect'): ArrayObject([]),
        }))
        bad_page[NameObject('/Annots')] = bad_writer._add_object(ArrayObject([note]))
        bad_buf = BytesIO()
        bad_writer.write(bad_buf)
        with self.assertRaises(PdfExpiryError):
            build_expiring_pdf(bad_buf.getvalue(), 5)

    def test_invalid_inputs(self):
        for raw, minutes in [(b'not pdf', 1), (b'%PDF-invalid', 1),
                             (sample_pdf(), 0), (sample_pdf(), 43201),
                             (sample_pdf(True), 1)]:
            with self.subTest(minutes=minutes), self.assertRaises(PdfExpiryError):
                build_expiring_pdf(raw, minutes)

    def test_browser_timed_html_escapes_filename_and_respects_limit(self):
        now = datetime(2026, 12, 6, 12, tzinfo=timezone.utc)
        doc, deadline = build_browser_timed_pdf_html(
            sample_pdf(),
            1,
            filename='<script>alert(1)</script>.pdf',
            now=now,
        )
        self.assertEqual(deadline, now + timedelta(minutes=1))
        self.assertNotIn('<script>alert(1)</script>', doc)
        self.assertIn('id="pdf-payload"', doc)
        self.assertIn('showExpired()', doc)

    def test_api(self):
        client = TestClient(app)
        response = client.post('/api/pdf-expiry?minutes=1', content=sample_pdf(),
                               headers={'Content-Type': 'application/pdf'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['content-type'], 'application/pdf')
        self.assertEqual(response.headers['cache-control'], 'no-store')
        self.assertTrue(response.headers['x-pixlocket-expires-at'])
        self.assertTrue(response.content.startswith(b'%PDF-'))

        html_resp = client.post('/api/pdf-expiry?minutes=1&output_format=html', content=sample_pdf(),
                                headers={'Content-Type': 'application/pdf'})
        self.assertEqual(html_resp.status_code, 200)
        self.assertTrue(html_resp.headers['content-type'].startswith('text/html'))
        self.assertIn('PIXLOCKET · TIMED READER', html_resp.text)

        self.assertEqual(client.post('/api/pdf-expiry', content=b'no').status_code, 415)
        self.assertEqual(client.post('/api/pdf-expiry?minutes=0', content=sample_pdf(),
                                    headers={'Content-Type': 'application/pdf'}).status_code, 422)
        self.assertEqual(client.post('/api/pdf-expiry', content=b'x' * (MAX_PDF_BYTES + 1),
                                    headers={'Content-Type': 'application/pdf'}).status_code, 413)


if __name__ == '__main__':
    unittest.main()
