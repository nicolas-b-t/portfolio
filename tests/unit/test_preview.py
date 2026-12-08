"""Testes unitários para o servidor de prévia local em src/preview.py."""

from __future__ import annotations

from pathlib import Path
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen

from src.preview import create_preview_server, resolve_preview_file, validate_loopback_host

REPO_ROOT = Path(__file__).resolve().parents[2]
STATIC_DIR = REPO_ROOT / "static"


class PreviewServerTests(unittest.TestCase):
    def test_validate_loopback_host_rejects_non_loopback(self) -> None:
        self.assertEqual(validate_loopback_host("127.0.0.1"), "127.0.0.1")
        self.assertEqual(validate_loopback_host("localhost"), "localhost")
        with self.assertRaises(ValueError):
            validate_loopback_host("0.0.0.0")

    def test_resolve_preview_file_blocks_path_traversal(self) -> None:
        self.assertEqual(resolve_preview_file("/../AGENTS.md", STATIC_DIR), (None, 403))
        self.assertEqual(resolve_preview_file("/%2e%2e/AGENTS.md", STATIC_DIR), (None, 403))
        self.assertEqual(resolve_preview_file("/portfolio/../README.md", STATIC_DIR), (None, 403))

    def test_server_serves_pages_portfolio_prefix_404_and_overlay(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            overlay = Path(tmp)
            pt_dir = overlay / "pt-BR"
            pt_dir.mkdir(parents=True)
            marker_html = "<!DOCTYPE html><html><head><title>Sample</title></head><body><h1>Overlay OK</h1></body></html>"
            (pt_dir / "index.html").write_text(marker_html, encoding="utf-8")

            server = create_preview_server(STATIC_DIR, port=0, overlay_dir=overlay)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                port = server.server_address[1]
                base = f"http://127.0.0.1:{port}"

                with urlopen(f"{base}/pt-BR/index.html") as resp:
                    self.assertEqual(resp.status, 200)
                    self.assertIn("no-store", resp.headers.get("Cache-Control", ""))
                    self.assertIn("Overlay OK", resp.read().decode("utf-8"))

                with urlopen(f"{base}/portfolio/pt-BR/index.html") as resp:
                    self.assertEqual(resp.status, 200)
                    self.assertIn("Overlay OK", resp.read().decode("utf-8"))

                with urlopen(f"{base}/assets/css/theme.css") as resp:
                    self.assertEqual(resp.status, 200)
                    self.assertIn("@layer theme", resp.read().decode("utf-8"))

                with self.assertRaises(HTTPError) as ctx:
                    urlopen(f"{base}/rota-inexistente-teste")
                self.assertEqual(ctx.exception.code, 404)
                body_404 = ctx.exception.read().decode("utf-8")
                self.assertIn("404", body_404)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_server_without_overlay_serves_real_index_html(self) -> None:
        server = create_preview_server(STATIC_DIR, port=0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            port = server.server_address[1]
            with urlopen(f"http://127.0.0.1:{port}/pt-BR/index.html") as resp:
                self.assertEqual(resp.status, 200)
                self.assertIn("no-store", resp.headers.get("Cache-Control", ""))
                self.assertIn("<!DOCTYPE html>", resp.read().decode("utf-8"))
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
