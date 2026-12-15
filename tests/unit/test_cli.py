"""Testes de contrato para subcomandos CLI em src/cli.py."""

from __future__ import annotations

import contextlib
from base64 import b64decode
import io
import json
from pathlib import Path
from shutil import copytree
import tempfile
import unittest
from unittest.mock import patch

from src.audit import audit_static_html
from src.cli import main
from src.content import ValidatedSite, parse_site
from src.files import read_content_bundle, read_html_tree
from src.render import render_site

REPO_ROOT = Path(__file__).resolve().parents[2]
STATIC_DIR = REPO_ROOT / "static"

ALT_THEME_CSS = """@layer theme {
  :root {
    --bg: #fafaf9;
    --panel: #ffffff;
    --ink: #111827;
    --muted: #374151;
    --accent: #1d4ed8;
    --button-text: #ffffff;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #0f172a;
      --panel: #1e293b;
      --ink: #f8fafc;
      --muted: #cbd5e1;
      --accent: #93c5fd;
      --button-text: #0f172a;
    }
  }
}"""

LOW_CONTRAST_THEME_CSS = """@layer theme {
  :root {
    --bg: #ffffff;
    --panel: #fafafa;
    --ink: #b8b8b8;
    --muted: #c0c0c0;
    --accent: #a5b4fc;
    --button-text: #ffffff;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #111111;
      --panel: #1a1a1a;
      --ink: #2a2a2a;
      --muted: #2e2e2e;
      --accent: #333333;
      --button-text: #111111;
    }
  }
}"""


class CliTests(unittest.TestCase):
    def test_official_build_check_requires_wip_redirects_for_suspended_variant(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            content = root / "content"
            static = root / "static"
            copytree(REPO_ROOT / "content", content)
            copytree(STATIC_DIR, static)
            manifest_path = content / "locales.json"
            locales = json.loads(manifest_path.read_text(encoding="utf-8"))
            next(locale for locale in locales if locale["code"] == "en-US")["active"] = False
            manifest_path.write_text(json.dumps(locales), encoding="utf-8")
            site = parse_site(read_content_bundle(content))
            assert isinstance(site, ValidatedSite)
            for path, html in render_site(site).items():
                (static / path).write_text(html, encoding="utf-8", newline="\n")

            command = ["build", "--content-dir", str(content), "--check"]
            english_pages = ("index.html", "projetos.html", "certificados.html")
            redirect = (static / "pt-PT/index.html").read_text(encoding="utf-8")
            with patch.multiple("src.cli", DEFAULT_CONTENT_DIR=content, DEFAULT_STATIC_DIR=static):
                errors = io.StringIO()
                with contextlib.redirect_stderr(errors):
                    self.assertEqual(main(command), 1)
                for page in english_pages:
                    self.assertIn(f"[SUSPENDED_VARIANT_PAGE] en/{page}", errors.getvalue())

                suspended_home = static / "pt-PT/index.html"
                suspended_home.unlink()
                errors = io.StringIO()
                with contextlib.redirect_stderr(errors):
                    self.assertEqual(main(command), 1)
                self.assertIn("[MISSING_ENTRYPOINT] pt-PT/index.html", errors.getvalue())
                suspended_home.write_text(redirect, encoding="utf-8")

                (static / "en/index.html").write_text(redirect.replace("noindex", "x-noindex"), encoding="utf-8")
                (static / "en/projetos.html").write_text(
                    redirect.replace("../wip.html", "../pt-BR/index.html"), encoding="utf-8"
                )
                (static / "en/certificados.html").write_text(
                    redirect.replace("../wip.html", "https://example.org/wip.html"), encoding="utf-8"
                )
                errors = io.StringIO()
                with contextlib.redirect_stderr(errors):
                    self.assertEqual(main(command), 1)
                self.assertIn("[MISSING_NOINDEX] en/index.html", errors.getvalue())
                self.assertIn("[SUSPENDED_VARIANT_PAGE] en/projetos.html", errors.getvalue())
                self.assertIn("[SUSPENDED_VARIANT_PAGE] en/certificados.html", errors.getvalue())

                for page in english_pages:
                    (static / "en" / page).write_text(redirect, encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main(command), 0)

    def test_certificate_media_blocks_invalid_and_unregistered_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            content = root / "content"
            out_dir = root / "static"
            copytree(REPO_ROOT / "content", content)
            profile_path = content / "profile/profile.json"
            profile = json.loads(profile_path.read_text(encoding="utf-8"))
            profile["certificados"] = [
                {
                    "id": identifier,
                    "tipo": "cursos",
                    "registro_id": record,
                    "largura": 2,
                    "altura": 2,
                    "alt": {"pt-BR": "Exemplo", "en-US": "Sample"},
                }
                for identifier, record in (("curso-teste", "curso-1"), ("curso-teste-mini", "curso-2"))
            ]
            profile_path.write_text(json.dumps(profile), encoding="utf-8")
            webp = b64decode("UklGRiQAAABXRUJQVlA4IBgAAAAwAQCdASoCAAIAAUAmJaQAA3AA/v02aAA=")
            for entry in profile["certificados"]:
                directory = out_dir / "media/certificados" / entry["id"]
                directory.mkdir(parents=True)
                for filename in ("mini.webp", "ampliada.webp"):
                    (directory / filename).write_bytes(webp)

            build = ["build", "--content-dir", str(content), "--out-dir", str(out_dir)]
            validate = ["validate", "--content-dir", str(content), "--static-dir", str(out_dir), "--base-dir", "static"]
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(main(build), 0)
                self.assertEqual(main(validate), 0)
                self.assertEqual(main([*build, "--check"]), 0)
                archive = read_html_tree(out_dir)["en/certificados.html"]
                self.assertIn('src="../media/certificados/curso-teste/mini.webp"', archive)
                self.assertIn('href="../media/certificados/curso-teste-mini/ampliada.webp"', archive)

                full_image = out_dir / "media/certificados/curso-teste/ampliada.webp"
                full_image.write_bytes(b"RIFF\x04\x00\x00\x00WEBP")
                self.assertEqual(main(validate), 1)
                self.assertEqual(main([*build, "--check"]), 1)
                self.assertIn("estrutura WebP", errors.getvalue())
                full_image.write_bytes(webp)

                profile["certificados"].pop()
                profile_path.write_text(json.dumps(profile), encoding="utf-8")
                self.assertEqual(main(build), 1)
                self.assertEqual(main(validate), 1)
                self.assertIn("curso-teste-mini/mini.webp: arquivo sem certificado", errors.getvalue())

                orphan_dir = out_dir / "media/certificados/curso-teste-mini"
                for filename in ("mini.webp", "ampliada.webp"):
                    (orphan_dir / filename).unlink()
                self.assertEqual(main(build), 0)
                self.assertEqual(main(validate), 0)

    def test_sample_build_requires_out_dir_and_blocks_static(self) -> None:
        buf_err = io.StringIO()
        with contextlib.redirect_stderr(buf_err):
            code_missing = main(["build", "--content-dir", "content/sample"])
            code_protected = main(["build", "--content-dir", "content/sample", "--out-dir", "static"])
        self.assertEqual(code_missing, 1)
        self.assertEqual(code_protected, 1)

    def test_sample_build_renders_six_pages_and_supports_theme_swap(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            buf_out = io.StringIO()
            with contextlib.redirect_stdout(buf_out):
                code = main(["build", "--content-dir", "content/sample", "--out-dir", str(out_dir)])
            self.assertEqual(code, 0)

            generated = read_html_tree(out_dir)
            self.assertEqual(
                set(generated.keys()),
                {
                    "pt-BR/index.html", "en/index.html", "pt-BR/projetos.html",
                    "en/projetos.html", "pt-BR/certificados.html", "en/certificados.html",
                },
            )
            self.assertIn("Marina Alves da Silva (Exemplo)", generated["pt-BR/index.html"])
            self.assertIn("Sample Observability Board", generated["en/projetos.html"])
            self.assertIn("There are no certificate images", generated["en/certificados.html"])
            self.assertNotIn("certificados.html", generated["en/index.html"])

            merged = dict(read_html_tree(STATIC_DIR))
            merged.update(generated)
            self.assertEqual(audit_static_html(merged, ALT_THEME_CSS), ())

            low_codes = {i.code for i in audit_static_html(merged, LOW_CONTRAST_THEME_CSS)}
            self.assertIn("LOW_CONTRAST", low_codes)


if __name__ == "__main__":
    unittest.main()
