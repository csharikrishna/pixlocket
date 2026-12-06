from datetime import datetime, timedelta, timezone
from io import BytesIO
import unittest

from fastapi.testclient import TestClient
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject

from app import app
from src.pdf_expiry import build_expiring_pdf, PdfExpiryError, MAX_PDF_BYTES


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
        raw, deadline = build_expiring_pdf(sample_pdf(), 4320, now=now)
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
        self.assertIn('Document expired', js)
        for unsafe in ('launchURL', 'saveAs', 'submitForm', 'setInterval', 'closeDoc'):
            self.assertNotIn(unsafe, js)

    def test_invalid_inputs(self):
        for raw, minutes in [(b'not pdf', 1), (b'%PDF-invalid', 1),
                             (sample_pdf(), 0), (sample_pdf(), 43201),
                             (sample_pdf(True), 1)]:
            with self.subTest(minutes=minutes), self.assertRaises(PdfExpiryError):
                build_expiring_pdf(raw, minutes)

    def test_api(self):
        client = TestClient(app)
        response = client.post('/api/pdf-expiry?minutes=1', content=sample_pdf(),
                               headers={'Content-Type': 'application/pdf'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['content-type'], 'application/pdf')
        self.assertEqual(response.headers['cache-control'], 'no-store')
        self.assertTrue(response.headers['x-pixlocket-expires-at'])
        self.assertTrue(response.content.startswith(b'%PDF-'))
        self.assertEqual(client.post('/api/pdf-expiry', content=b'no').status_code, 415)
        self.assertEqual(client.post('/api/pdf-expiry?minutes=0', content=sample_pdf(),
                                    headers={'Content-Type': 'application/pdf'}).status_code, 422)
        self.assertEqual(client.post('/api/pdf-expiry', content=b'x' * (MAX_PDF_BYTES + 1),
                                    headers={'Content-Type': 'application/pdf'}).status_code, 413)


if __name__ == '__main__':
    unittest.main()
