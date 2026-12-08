"""Testes de contrato para subcomandos CLI em src/cli.py."""

from __future__ import annotations

import contextlib
import io
from pathlib import Path
import tempfile
import unittest

from src.audit import audit_static_html
from src.cli import main
from src.files import read_html_tree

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
    def test_sample_build_requires_out_dir_and_blocks_static(self) -> None:
        buf_err = io.StringIO()
        with contextlib.redirect_stderr(buf_err):
            code_missing = main(["build", "--content-dir", "content/sample"])
            code_protected = main(["build", "--content-dir", "content/sample", "--out-dir", "static"])
        self.assertEqual(code_missing, 1)
        self.assertEqual(code_protected, 1)

    def test_sample_build_renders_four_pages_and_supports_theme_swap(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            buf_out = io.StringIO()
            with contextlib.redirect_stdout(buf_out):
                code = main(["build", "--content-dir", "content/sample", "--out-dir", str(out_dir)])
            self.assertEqual(code, 0)

            generated = read_html_tree(out_dir)
            self.assertEqual(
                set(generated.keys()),
                {"pt-BR/index.html", "en/index.html", "pt-BR/projetos.html", "en/projetos.html"},
            )
            self.assertIn("Marina Alves da Silva (Exemplo)", generated["pt-BR/index.html"])
            self.assertIn("Sample Observability Board", generated["en/projetos.html"])

            merged = dict(read_html_tree(STATIC_DIR))
            merged.update(generated)
            self.assertEqual(audit_static_html(merged, ALT_THEME_CSS), ())

            low_codes = {i.code for i in audit_static_html(merged, LOW_CONTRAST_THEME_CSS)}
            self.assertIn("LOW_CONTRAST", low_codes)


if __name__ == "__main__":
    unittest.main()
