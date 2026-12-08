"""Testes de contrato em pasta temporária para src/files.py."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from src.files import ensure_within_root, read_html_tree, read_text_utf8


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


if __name__ == "__main__":
    unittest.main()
