"""Testes de contrato em pasta temporária para src/files.py."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from src.files import (
    ensure_within_root,
    read_content_bundle,
    read_html_tree,
    read_text_utf8,
    write_site,
)

REPO_CONTENT_DIR = Path(__file__).resolve().parents[2] / "content"


class FilesTests(unittest.TestCase):
    def test_read_html_tree_normalizes_posix_keys_and_utf8(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sub = root / "pt-BR" / "documentacao"
            sub.mkdir(parents=True)
            (root / "404.html").write_text("<h1>404</h1>", encoding="utf-8")
            (sub / "guia.html").write_text("<h1>Olá</h1>", encoding="utf-8")

            tree = read_html_tree(root)
            self.assertEqual(tree, {"404.html": "<h1>404</h1>", "pt-BR/documentacao/guia.html": "<h1>Olá</h1>"})
            self.assertEqual(read_text_utf8(Path("pt-BR/documentacao/guia.html"), root), "<h1>Olá</h1>")

    def test_ensure_within_root_blocks_traversal_and_outside_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            allowed = base / "static"
            outside = base / "secret.txt"
            allowed.mkdir()
            outside.write_text("segredo", encoding="utf-8")

            with self.assertRaises(ValueError):
                read_text_utf8(Path("../secret.txt"), allowed)
            with self.assertRaises(ValueError):
                ensure_within_root(outside, allowed)

    def test_ensure_within_root_blocks_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            allowed = base / "static"
            allowed.mkdir()
            target = allowed / "real.html"
            target.write_text("<h1>Ok</h1>", encoding="utf-8")
            link = allowed / "alias.html"
            try:
                link.symlink_to(target)
            except (OSError, NotImplementedError) as exc:
                self.skipTest(f"Sem permissão para criar symlink neste ambiente: {exc}")

            with self.assertRaises(ValueError):
                read_text_utf8(link, allowed)

    def test_read_content_bundle_loads_repo_content(self) -> None:
        bundle = read_content_bundle(REPO_CONTENT_DIR)
        self.assertGreaterEqual(len(bundle.locales_raw), 2)
        self.assertIn("pt-BR", bundle.ui_raw)
        self.assertIn("en-US", bundle.ui_raw)
        self.assertFalse(bundle.profile_raw.get("is_sample"))

    def test_write_site_blocks_sample_into_protected_dir_and_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            protected = base / "static"
            protected.mkdir()
            with self.assertRaises(ValueError):
                write_site(
                    {"pt-BR/index.html": "<h1>Teste</h1>"},
                    protected,
                    is_sample=True,
                    protected_dir=protected,
                )
            with self.assertRaises(ValueError):
                write_site(
                    {"../fora.html": "<h1>Fora</h1>"},
                    base / "preview",
                    is_sample=True,
                    protected_dir=protected,
                )

    def test_write_site_writes_utf8_lf_atomically_without_tmp_leftovers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            protected = base / "static"
            out_dir = base / "preview"
            protected.mkdir()
            payload = {"pt-BR/index.html": "<h1>Olá</h1>\n<p>Linha 2</p>\n"}

            write_site(payload, out_dir, is_sample=True, protected_dir=protected)

            written = out_dir / "pt-BR" / "index.html"
            self.assertEqual(written.read_bytes(), payload["pt-BR/index.html"].encode("utf-8"))
            self.assertEqual(list(out_dir.rglob("*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
