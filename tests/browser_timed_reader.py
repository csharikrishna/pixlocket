"""Real browser acceptance test; run separately from normal unit discovery."""
from contextlib import closing
from io import BytesIO
import os
from pathlib import Path
import socket
import sqlite3
from tempfile import TemporaryDirectory
import threading
import time
import unittest
from unittest.mock import patch

import httpx
from playwright.sync_api import sync_playwright, expect
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject
import uvicorn

from app import app


class BrowserTimedReaderTest(unittest.TestCase):
    def test_auto_start_reopen_and_live_blank(self):
        with TemporaryDirectory(ignore_cleanup_errors=True) as tmp, socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
            origin = f"http://127.0.0.1:{port}"
            db = str(Path(tmp) / "reader.sqlite")
            with patch.dict(os.environ, {"PIXLOCKET_TIMED_DB": db,
                    "PIXLOCKET_TIMED_ADMIN_KEY": "a" * 32,
                    "PIXLOCKET_PUBLIC_ORIGIN": origin, "VERCEL": ""}):
                server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
                thread = threading.Thread(target=server.run, kwargs={"sockets":[sock]}, daemon=True)
                thread.start()
                try:
                    for _ in range(100):
                        if server.started:
                            break
                        time.sleep(.05)
                    self.assertTrue(server.started)
                    writer = PdfWriter()
                    for _ in range(2):
                        page = writer.add_blank_page(300, 400)
                        content = DecodedStreamObject()
                        content.set_data(b"0 0 0 rg 10 10 100 100 re f")
                        page[NameObject("/Contents")] = writer._add_object(content)
                    buf = BytesIO()
                    writer.write(buf)
                    base = origin + "/api/timed-reader"
                    r = httpx.post(base + "/create?minutes=2", content=buf.getvalue(),
                        headers={"Authorization":"Bearer " + "a"*32, "Content-Type":"application/pdf"}, timeout=30)
                    r.raise_for_status()
                    url = r.json()["url"]
                    token = url.split("#")[1]
                    # Use a shortened test duration before activation, never a production API bypass.
                    with closing(sqlite3.connect(db)) as conn, conn:
                        conn.execute("UPDATE timed_docs SET duration=12000")
                    status = lambda: httpx.post(base + "/status", json={"token":token})
                    self.assertIsNone(status().json()["started"])
                    with sync_playwright() as p:
                        try:
                            browser = p.chromium.launch()
                        except Exception:
                            browser = p.chromium.launch(channel="msedge")
                        first = browser.new_page()
                        first.goto(url)
                        expect(first.locator("#pageImage")).to_be_visible(timeout=8000)
                        self.assertTrue(first.locator("#pageImage").evaluate("(img) => img.complete && img.naturalWidth > 0") or first.locator("#pageImage").evaluate("(img) => img.decode().then(()=>true)"))
                        started = status().json()["started"]
                        self.assertIsNotNone(started)
                        first.locator("#next").click()
                        expect(first.locator("#position")).to_have_text("Page 2 / 2")
                        first.close()
                        second = browser.new_page()
                        second.goto(url)
                        expect(second.locator("#pageImage")).to_be_visible(timeout=8000)
                        self.assertEqual(status().json()["started"], started)
                        expect(second.locator("#pageImage")).to_be_hidden(timeout=18000)
                        expect(second.locator("#paper")).to_be_visible()
                        expect(second.locator("#clock")).to_have_text("Expired")
                        self.assertIsNone(second.locator("#pageImage").get_attribute("src"))
                        self.assertEqual(httpx.post(base + "/page", json={"token":token,"index":0}).status_code,410)
                        second.reload()
                        expect(second.locator("#clock")).to_have_text("Expired")
                        expect(second.locator("#paper")).to_be_visible()
                        expect(second.locator("#pageImage")).to_be_hidden()
                        browser.close()
                finally:
                    server.should_exit = True
                    thread.join(timeout=10)


if __name__ == "__main__":
    unittest.main()
