import base64
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import os
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from pypdf import PdfReader, PdfWriter
from app import app
from src import timed_reader as tr


def sample():
    out = BytesIO()
    pdf = PdfWriter()
    pdf.add_blank_page(300, 400)
    pdf.write(out)
    return out.getvalue()


class HostedReaderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = os.path.join(self.tmp.name, "timed.sqlite")
        self.env = patch.dict(os.environ, {"PIXLOCKET_TIMED_DB": self.db,
            "PIXLOCKET_TIMED_ADMIN_KEY": "a" * 32,
            "PIXLOCKET_PUBLIC_ORIGIN": "http://localhost:8765", "VERCEL": ""})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.clock = patch.object(tr, "now_ms", return_value=1000000)
        self.now = self.clock.start()
        self.addCleanup(self.clock.stop)
        self.client = TestClient(app)

    def create(self):
        r = self.client.post("/api/timed-reader/create?minutes=2", content=sample(),
            headers={"Content-Type":"application/pdf", "Authorization":"Bearer " + "a"*32})
        self.assertEqual(r.status_code, 200, r.text)
        data = r.json()
        return data["url"].split("#")[1], data

    def call(self, route, token, **extra):
        return self.client.post("/api/timed-reader/" + route, json={"token":token, **extra})

    def test_ticket_and_first_open(self):
        token, data = self.create()
        doc = PdfReader(BytesIO(base64.b64decode(data["ticket_base64"])))
        self.assertEqual(len(doc.pages), 1)
        self.assertEqual(doc.pages[0]["/Annots"][0].get_object()["/A"]["/URI"], data["url"])
        self.assertIsNone(self.call("status", token).json()["started"])
        self.assertEqual(self.call("page", token, index=0).status_code, 409)
        self.now.return_value = 1100000
        first = self.call("start", token).json()
        self.assertEqual(first["expires_at"], 1220000)
        self.now.return_value = 1199999
        with TestClient(app) as reopened:
            second = reopened.post("/api/timed-reader/start", json={"token":token}).json()
        self.assertEqual(first["expires_at"], second["expires_at"])
        image = self.call("page", token, index=0)
        self.assertEqual(image.status_code, 200)
        self.assertTrue(image.content.startswith(b"\xff\xd8"))
        self.assertIn("no-store", image.headers["cache-control"])
        self.assertEqual(self.call("page", token, index=1).status_code, 404)
        self.now.return_value = 1220000
        self.assertEqual(self.call("page", token, index=0).status_code, 410)
        self.assertEqual(self.call("start", token).status_code, 410)

    def test_concurrent_start(self):
        token, _ = self.create()
        with ThreadPoolExecutor(max_workers=4) as pool:
            starts = list(pool.map(lambda _:tr.access(self.db, token, start=True), range(4)))
        self.assertEqual({r["expires_at"] for r in starts}, {1120000})
        self.now.return_value = 1100000
        self.assertEqual(tr.access(self.db, token)["expires_at"], 1120000)

    def test_unauthorized_and_disabled(self):
        r = self.client.post("/api/timed-reader/create", content=sample(), headers={"Content-Type":"application/pdf"})
        self.assertEqual(r.status_code, 401)
        with patch.dict(os.environ, {"VERCEL":"1"}):
            self.assertEqual(self.call("status", "a"*43).status_code, 503)
        self.assertEqual(self.call("status", "a"*43).status_code, 410)
        self.assertEqual(self.client.get("/api/timed-reader").status_code, 200)
        self.assertEqual(self.client.get("/api/timed-reader/script.js").status_code, 200)


if __name__ == "__main__":
    unittest.main()
