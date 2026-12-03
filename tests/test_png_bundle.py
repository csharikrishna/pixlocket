import base64
import io
from pathlib import Path
import unittest
import zipfile

from fastapi.testclient import TestClient

from app import app
from src.codebase_bundler import BundlerError, bundle_codebase, read_zip_to_files
from src.game_template import generate_game_html
from src.png_bundle import (
    PNGError,
    embed_html_into_jpeg,
    embed_html_into_webp,
    embed_html_source,
    extract_any_container,
    extract_html_source,
    inspect_png,
    validate_png,
)
from src.templates import list_templates, render_template

ROOT = Path(__file__).resolve().parents[1]
SAMPLE_PNG = ROOT / "assets" / "sample_cover.png"


class PNGBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.png = SAMPLE_PNG.read_bytes()

    def test_sample_is_valid_png(self):
        info = validate_png(self.png)
        self.assertEqual(info["width"], 1000)
        self.assertEqual(info["height"], 620)

    def test_polyglot_embed_and_extract_round_trip(self):
        source = "<!doctype html><title>hello 🚀</title><script>const x = '</script>';</script>"
        bundled = embed_html_source(self.png, source, polyglot=True)
        self.assertEqual(extract_html_source(bundled), source)
        self.assertEqual(validate_png(bundled)["width"], 1000)
        self.assertIn(b"<plaintext>", bundled)
        report = inspect_png(bundled)
        self.assertTrue(report["has_polyglot_payload"])
        self.assertTrue(report["is_polyglot_executable"])

    def test_legacy_raw_metadata_extracts_cleanly(self):
        source = "<!doctype html><title>raw</title>"
        bundled = embed_html_source(self.png, source, polyglot=False)
        self.assertEqual(extract_html_source(bundled), source)
        report = inspect_png(bundled)
        self.assertTrue(report["has_polyglot_payload"])
        self.assertFalse(report["is_polyglot_executable"])

    def test_embedding_replaces_previous_payload(self):
        first = embed_html_source(self.png, "first source")
        second = embed_html_source(first, "second source")
        self.assertEqual(extract_html_source(second), "second source")

    def test_corrupt_crc_is_rejected(self):
        corrupt = bytearray(self.png)
        corrupt[-5] ^= 0x01
        with self.assertRaises(PNGError):
            validate_png(bytes(corrupt))

    def test_trailing_data_is_rejected(self):
        with self.assertRaises(PNGError):
            validate_png(self.png + b"trailing")

    def test_missing_payload_is_rejected(self):
        with self.assertRaises(PNGError):
            extract_html_source(self.png)

    def test_non_png_is_rejected(self):
        with self.assertRaises(PNGError):
            validate_png(b"not a png")

    def test_whatsapp_converted_jpeg_and_stripped_png_diagnostics(self):
        with self.assertRaises(PNGError) as jpg_ctx:
            extract_html_source(b"\xff\xd8\xff\xe0\x00\x10JFIF\x00")
        self.assertIn("JPEG", str(jpg_ctx.exception))
        self.assertIn("Document", str(jpg_ctx.exception))

        with self.assertRaises(PNGError) as stripped_ctx:
            extract_html_source(self.png)
        self.assertIn("Document", str(stripped_ctx.exception))

    def test_extract_any_container_handles_jpeg_webp_and_zip(self):
        payload_html = "<!doctype html><title>Multi</title><h1>Hi</h1>"
        bundled_png = embed_html_source(self.png, payload_html, polyglot=True)

        # 1) ZIP bundle containing locked PNG
        zip_buf = io.BytesIO()
        with zipfile.ZipFile(zip_buf, "w") as zf:
            zf.writestr("keepsake.png", bundled_png)
        html_from_zip, info_from_zip = extract_any_container(zip_buf.getvalue())
        self.assertEqual(html_from_zip, payload_html)
        self.assertTrue(info_from_zip["has_polyglot_payload"])

        # 2) JPEG with COM segment preserving PixLocket marker
        marker_text = b"PixLocket HTML: " + payload_html.encode("utf-8")
        seg = b"\xff\xfe" + len(marker_text + b"  ").to_bytes(2, "big") + marker_text
        jpeg_with_com = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00" + seg + b"\xff\xd9"
        html_from_jpg, info_from_jpg = extract_any_container(jpeg_with_com)
        self.assertEqual(html_from_jpg, payload_html)
        self.assertEqual(info_from_jpg["color_label"], "JPEG Container")

        # 3) WebP RIFF container with custom PLKT chunk
        plkt = b"PLKT" + len(marker_text).to_bytes(4, "little") + marker_text + (b"\x00" if len(marker_text) % 2 else b"")
        riff_size = (4 + len(plkt)).to_bytes(4, "little")
        webp_blob = b"RIFF" + riff_size + b"WEBP" + plkt
        html_from_webp, info_from_webp = extract_any_container(webp_blob)
        self.assertEqual(html_from_webp, payload_html)
        self.assertEqual(info_from_webp["color_label"], "WebP Container")

        # 4) Multi-segment JPEG PLKTZ embed/extract (> 60 KB compressed payload)
        large_html = "<!doctype html><title>Large</title><p>" + ("ABCD1234!@#$" * 12000) + "</p>"
        base_jpeg = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xda\x00\x08\x01\x01\x00\x00?\x00\xff\xd9"
        locked_jpg = embed_html_into_jpeg(base_jpeg, large_html)
        extracted_jpg_html, _ = extract_any_container(locked_jpg)
        self.assertEqual(extracted_jpg_html, large_html)

        # 5) WebP PLKTZ embed/extract
        base_webp = b"RIFF\x0c\x00\x00\x00WEBPVP8 \x00\x00\x00\x00"
        locked_webp = embed_html_into_webp(base_webp, large_html)
        extracted_webp_html, _ = extract_any_container(locked_webp)
        self.assertEqual(extracted_webp_html, large_html)

        # 6) ZIP containing a locked JPEG or plain arbitrary files opens cleanly
        zip_jpg = io.BytesIO()
        with zipfile.ZipFile(zip_jpg, "w") as zf:
            zf.writestr("keepsake.jpg", locked_jpg)
        extracted_zip_jpg, _ = extract_any_container(zip_jpg.getvalue())
        self.assertEqual(extracted_zip_jpg, large_html)


class CodebaseBundlerTests(unittest.TestCase):
    def test_bundles_multifile_zip_with_common_root(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr(
                "my-site/index.html",
                '<html><head><link rel="stylesheet" href="css/app.css"></head>'
                '<body><img src="img/icon.svg"><script src="js/main.js"></script></body></html>',
            )
            zf.writestr("my-site/css/app.css", "body{background:url('../img/icon.svg');}")
            zf.writestr("my-site/js/main.js", "console.log('</script> safe');")
            zf.writestr("my-site/img/icon.svg", "<svg xmlns='http://www.w3.org/2000/svg'></svg>")

        files = read_zip_to_files(buf.getvalue())
        self.assertIn("index.html", files)
        result = bundle_codebase(files)
        self.assertEqual(result.entry_path, "index.html")
        self.assertEqual(result.total_files, 4)
        self.assertIn("data:image/svg+xml;base64,", result.html)
        self.assertIn('<style data-bundled-src="css/app.css">', result.html)
        self.assertIn("<\\/script> safe", result.html)

    def test_rejects_zip_slip_path_traversal(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("../../evil.html", "<h1>bad</h1>")
        with self.assertRaises(BundlerError):
            read_zip_to_files(buf.getvalue())

    def test_bundles_arbitrary_non_html_zip_into_vault(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("secret/note.txt", "Meet at 6pm </script> safe")
            zf.writestr("secret/data.json", '{"key":"value"}')
            zf.writestr("secret/pic.png", SAMPLE_PNG.read_bytes())

        files = read_zip_to_files(buf.getvalue())
        result = bundle_codebase(files)
        self.assertEqual(result.entry_path, "__pixlocket_vault.html")
        self.assertEqual(result.total_files, 3)
        self.assertIn('id="vault-data"', result.html)
        self.assertNotIn("</script> safe", result.html)
        self.assertNotIn("https://", result.html)


class TemplateSecurityTests(unittest.TestCase):
    def test_all_templates_render_and_escape_xss(self):
        payload = '</script><img src=x onerror="alert(1)"><script>alert(1)</script>'
        specs = list_templates()
        self.assertGreaterEqual(len(specs), 10)
        for spec in specs:
            values = {field["key"]: payload for field in spec["fields"] if field["kind"] != "select"}
            html = render_template(spec["id"], values)
            self.assertNotIn("<img src=x onerror=", html)
            self.assertNotIn("<script>alert(1)</script>", html)
            self.assertNotIn("https://", html)

    def test_game_is_self_contained(self):
        html = generate_game_html("My Breakout")
        self.assertIn('<canvas id="game"', html)
        self.assertIn("My Breakout", html)
        self.assertIn("requestAnimationFrame", html)
        self.assertNotIn("https://", html)
        self.assertNotIn("<script src=", html)


class FastAPIEndpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.png_b64 = base64.b64encode(SAMPLE_PNG.read_bytes()).decode("ascii")

    def test_health_security_headers_and_templates(self):
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["name"], "PixLocket")
        self.assertIn("Content-Security-Policy", res.headers)
        self.assertEqual(res.headers.get("X-Frame-Options"), "DENY")
        self.assertEqual(res.headers.get("X-Content-Type-Options"), "nosniff")

        tpls = self.client.get("/api/templates")
        self.assertEqual(tpls.status_code, 200)
        self.assertGreaterEqual(len(tpls.json()["templates"]), 10)

        prev = self.client.post(
            "/api/templates/preview",
            json={"template_id": "love-letter", "values": {"recipient": "Maya"}},
        )
        self.assertEqual(prev.status_code, 200)
        self.assertIn("Maya", prev.json()["html"])
        self.assertTrue(prev.json()["audit"]["offline_ready"])

    def test_generate_template_extract_and_zip(self):
        gen = self.client.post(
            "/api/generate",
            json={
                "image_base64": self.png_b64,
                "filename": "maya_photo",
                "payload_mode": "template",
                "template_id": "love-letter",
                "template_values": {"recipient": "Maya", "sender": "Arjun"},
                "polyglot": True,
            },
        )
        self.assertEqual(gen.status_code, 200)
        data = gen.json()
        self.assertEqual(data["png_filename"], "maya_photo.png")
        self.assertTrue(data["inspect"]["is_polyglot_executable"])

        ext = self.client.post("/api/extract", json={"image_base64": data["png_base64"]})
        self.assertEqual(ext.status_code, 200)
        self.assertIn("Maya", ext.json()["html"])

        sb = self.client.post("/api/sandbox", json={"payload_base64": data["png_base64"]})
        self.assertEqual(sb.status_code, 200)
        sb_page = self.client.get(sb.json()["url"])
        self.assertEqual(sb_page.status_code, 200)
        self.assertIn("sandbox allow-scripts", sb_page.headers.get("Content-Security-Policy", ""))
        self.assertEqual(sb_page.headers.get("X-Frame-Options"), "SAMEORIGIN")
        self.assertEqual(sb_page.headers.get("X-Robots-Tag"), "noindex, nofollow")

        pkg = self.client.post(
            "/api/package-zip",
            json={"png_base64": data["png_base64"], "filename": "maya_photo", "payload_mode": "template"},
        )
        self.assertEqual(pkg.status_code, 200)
        with zipfile.ZipFile(io.BytesIO(pkg.content), "r") as zf:
            names = set(zf.namelist())
            self.assertIn("maya_photo.png", names)
            self.assertIn("maya_photo_standalone.html", names)
            self.assertIn("PixLocket_Viewer.html", names)
            self.assertIn("manifest.json", names)
            self.assertIn("README.txt", names)

        viewer_res = self.client.get("/api/offline-viewer")
        self.assertEqual(viewer_res.status_code, 200)
        self.assertIn("extractFromAnyBytes", viewer_res.text)

    def test_generate_multifile_bundle(self):
        gen = self.client.post(
            "/api/generate",
            json={
                "image_base64": self.png_b64,
                "filename": "my_app",
                "payload_mode": "bundle",
                "bundle_files": [
                    {
                        "path": "site/index.html",
                        "content_base64": base64.b64encode(
                            b'<!doctype html><link rel="stylesheet" href="app.css"><h1>Bundle</h1>'
                        ).decode("ascii"),
                    },
                    {
                        "path": "site/app.css",
                        "content_base64": base64.b64encode(b"h1{color:red}").decode("ascii"),
                    },
                ],
                "polyglot": True,
            },
        )
        self.assertEqual(gen.status_code, 200)
        data = gen.json()
        self.assertIn("h1{color:red}", data["html"])
        self.assertEqual(data["bundle"]["total_files"], 2)

    def test_seo_geo_agentic_endpoints_and_brand_assets(self):
        # Verify agentic onboarding docs & root SEO/GEO files are served cleanly
        self.assertTrue((ROOT / "AGENTS.md").is_file())
        self.assertTrue((ROOT / "CLAUDE.md").is_file())

        for path in (
            "/",
            "/robots.txt",
            "/sitemap.xml",
            "/llms.txt",
            "/llms-full.txt",
            "/manifest.webmanifest",
            "/og-banner.png",
            "/pixlocket-logo.png",
            "/favicon-32x32.png",
            "/apple-touch-icon.png",
            "/docs/ARCHITECTURE.md",
            "/docs/FORMAT.md",
            "/docs/SECURITY.md",
        ):
            res = self.client.get(path)
            self.assertEqual(res.status_code, 200, f"Expected 200 OK for {path}")

        home_html = self.client.get("/").text
        self.assertIn('property="og:image" content="/og-banner.png"', home_html)
        self.assertIn('name="twitter:card" content="summary_large_image"', home_html)
        self.assertIn("application/ld+json", home_html)
        self.assertIn('"SoftwareApplication"', home_html)
        self.assertIn('"FAQPage"', home_html)

        health_res = self.client.get("/api/health")
        self.assertEqual(health_res.headers.get("X-Robots-Tag"), "noindex, nofollow")

        viewer_html = self.client.get("/api/offline-viewer").text
        self.assertIn("DecompressionStream", viewer_html)
        self.assertIn("extractFromJpegBytes", viewer_html)
        self.assertIn("extractFromWebpBytes", viewer_html)


if __name__ == "__main__":
    unittest.main()
