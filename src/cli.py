"""Interface de linha de comando para verificação estática do portfólio."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from src.audit import audit_static_html
from src.files import read_html_tree, read_text_utf8


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python3 -m src.cli")
    sub = parser.add_subparsers(dest="command", required=True)
    val = sub.add_parser("validate", help="Audita HTML estático e tema visual.")
    val.add_argument("--static-dir", default="static", help="Diretório estático a validar.")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Executa subcomandos CLI e retorna código de saída compatível com CI."""
    args = _build_parser().parse_args(argv)
    if args.command == "validate":
        static_dir = Path(args.static_dir)
        html_files = read_html_tree(static_dir)
        theme_rel = Path("assets") / "css" / "theme.css"
        theme_css = read_text_utf8(theme_rel, static_dir) if (static_dir / theme_rel).exists() else None
        issues = audit_static_html(html_files, theme_css)
        if issues:
            for issue in issues:
                print(f"[{issue.code}] {issue.path or '<root>'}: {issue.message}", file=sys.stderr)
            print(f"Falha na auditoria estática: {len(issues)} problema(s).", file=sys.stderr)
            return 1
        print(f"OK: {len(html_files)} páginas HTML e tema visual validados sem erros.")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
