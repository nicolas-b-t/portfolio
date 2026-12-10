"""Interface de linha de comando para validação e geração estática do portfólio."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from src.audit import audit_static_html
from src.content import Certificate, ContentErrors, parse_site
from src.files import check_certificate_assets, read_content_bundle, read_html_tree, read_text_utf8, write_site
from src.preview import run_preview_server
from src.render import check_sync, render_site, suspended_page_paths

DEFAULT_CONTENT_DIR = Path("content")
DEFAULT_STATIC_DIR = Path("static")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python3 -m src.cli")
    sub = parser.add_subparsers(dest="command", required=True)

    val = sub.add_parser("validate", help="Audita HTML estático, tema visual e conteúdo JSON.")
    val.add_argument("--static-dir", default="static", help="Diretório estático a validar.")
    val.add_argument(
        "--base-dir",
        default=None,
        help="Diretório base opcional cujas páginas são combinadas sob --static-dir na validação.",
    )
    val.add_argument(
        "--content-dir",
        default=None,
        help="Diretório de conteúdo JSON a validar (padrão: 'content' se presente).",
    )

    bld = sub.add_parser("build", help="Valida conteúdo JSON e gera/verifica HTML estático.")
    bld.add_argument("--content-dir", default="content", help="Diretório de conteúdo JSON de entrada.")
    bld.add_argument(
        "--out-dir",
        default=None,
        help="Diretório de saída (padrão: 'static' apenas quando --content-dir é 'content').",
    )
    bld.add_argument(
        "--check",
        action="store_true",
        help="Verifica sincronia byte a byte entre conteúdo gerado e disco sem gravar.",
    )

    srv = sub.add_parser("serve", help="Valida e inicia servidor HTTP local para testes no desktop.")
    srv.add_argument("--port", type=int, default=8001, help="Porta inicial em 127.0.0.1 (padrão: 8001).")
    srv.add_argument("--page", default="pt-BR/index.html", help="Página aberta no navegador (padrão: pt-BR/index.html).")
    srv.add_argument("--sample", action="store_true", help="Gera e serve prévia fictícia (content/sample) sobre static/.")
    srv.add_argument("--rebuild", action="store_true", help="Regenera static/ a partir de content/ antes de iniciar.")
    srv.add_argument("--skip-checks", action="store_true", help="Pula validate e build --check antes de servir.")
    srv.add_argument("--no-open", action="store_true", help="Não abre o navegador padrão automaticamente.")
    return parser


def _load_theme_css(primary_dir: Path, fallback_dir: Path | None = None) -> str | None:
    theme_rel = Path("assets") / "css" / "theme.css"
    for candidate_root in (primary_dir, fallback_dir):
        if candidate_root is not None and (candidate_root / theme_rel).is_file():
            return read_text_utf8(theme_rel, candidate_root)
    return None


def _check_certificate_media(
    certificates: tuple[Certificate, ...], static_dir: Path, base_dir: Path | None = None
) -> bool:
    issues = check_certificate_assets(certificates, static_dir, base_dir)
    for issue in issues:
        print(f"[CERT_MEDIA] {issue}", file=sys.stderr)
    return not issues


def _run_validate(args: argparse.Namespace) -> int:
    static_dir = Path(args.static_dir)
    base_dir = Path(args.base_dir) if args.base_dir else None
    html_files: dict[str, str] = {}
    if base_dir is not None:
        html_files.update(read_html_tree(base_dir))
    html_files.update(read_html_tree(static_dir))
    theme_css = _load_theme_css(static_dir, base_dir)
    issues = audit_static_html(html_files, theme_css)
    if issues:
        for issue in issues:
            print(f"[{issue.code}] {issue.path or '<root>'}: {issue.message}", file=sys.stderr)
        print(f"Falha na auditoria estática: {len(issues)} problema(s).", file=sys.stderr)
        return 1

    explicit_content = args.content_dir is not None
    content_dir = Path(args.content_dir) if explicit_content else DEFAULT_CONTENT_DIR
    if explicit_content or (content_dir / "locales.json").is_file():
        parsed = parse_site(read_content_bundle(content_dir))
        if isinstance(parsed, ContentErrors):
            for err in parsed.issues:
                print(f"[CONTENT] {err.path} ({err.record_id}): {err.message}", file=sys.stderr)
            print(f"Falha no conteúdo: {len(parsed.issues)} problema(s).", file=sys.stderr)
            return 1

        if not _check_certificate_media(parsed.certificates, static_dir, base_dir):
            return 1

    print(f"OK: {len(html_files)} páginas HTML e tema visual validados sem erros.")
    return 0


def _run_build(args: argparse.Namespace) -> int:
    content_dir = Path(args.content_dir)
    is_default_content = content_dir.resolve() == DEFAULT_CONTENT_DIR.resolve()
    if args.out_dir is None:
        if not is_default_content:
            print(
                "Erro: --out-dir é obrigatório quando --content-dir não aponta para 'content'.",
                file=sys.stderr,
            )
            return 1
        out_dir = DEFAULT_STATIC_DIR
    else:
        out_dir = Path(args.out_dir)

    parsed = parse_site(read_content_bundle(content_dir))
    if isinstance(parsed, ContentErrors):
        for err in parsed.issues:
            print(f"[CONTENT] {err.path} ({err.record_id}): {err.message}", file=sys.stderr)
        print(f"Abortado: {len(parsed.issues)} erro(s) de conteúdo.", file=sys.stderr)
        return 1

    protected = DEFAULT_STATIC_DIR.resolve()
    resolved_out = out_dir.resolve()
    if (not is_default_content or parsed.is_sample) and (
        resolved_out == protected or resolved_out.is_relative_to(protected)
    ):
        print(
            "Erro: --content-dir customizado ou is_sample=true não pode gravar na pasta protegida 'static'.",
            file=sys.stderr,
        )
        return 1

    base_dir = DEFAULT_STATIC_DIR if resolved_out != protected else None
    if not _check_certificate_media(parsed.certificates, out_dir, base_dir):
        return 1

    rendered = render_site(parsed)
    audit_tree = dict(read_html_tree(DEFAULT_STATIC_DIR)) if DEFAULT_STATIC_DIR.is_dir() else {}
    audit_tree.update(rendered)
    theme_css = _load_theme_css(out_dir, DEFAULT_STATIC_DIR)
    wip_redirect_paths = suspended_page_paths(parsed) if resolved_out == protected else frozenset()
    issues = audit_static_html(audit_tree, theme_css, wip_redirect_paths=wip_redirect_paths)
    if issues:
        for issue in issues:
            print(f"[{issue.code}] {issue.path or '<root>'}: {issue.message}", file=sys.stderr)
        print(f"Abortado: HTML gerado falhou na auditoria ({len(issues)} problema(s)).", file=sys.stderr)
        return 1

    if args.check:
        if not out_dir.is_dir():
            print(f"Erro: diretório de saída ausente para --check: {out_dir}", file=sys.stderr)
            return 1
        sync = check_sync(rendered, read_html_tree(out_dir))
        if not sync.is_clean:
            for item in sync.missing:
                print(f"[MISSING] {item}", file=sys.stderr)
            for item in sync.changed:
                print(f"[CHANGED] {item}", file=sys.stderr)
            print("Falha em --check: execute 'python3 -m src.cli build' para sincronizar.", file=sys.stderr)
            return 1
        print(f"OK: {len(rendered)} página(s) gerada(s) sincronizadas em {out_dir}.")
        return 0

    write_site(rendered, out_dir, is_sample=parsed.is_sample, protected_dir=DEFAULT_STATIC_DIR)
    print(f"OK: {len(rendered)} página(s) gerada(s) em {out_dir}.")
    return 0


def _run_serve(args: argparse.Namespace) -> int:
    if args.sample:
        overlay = Path("work") / "sample-preview"
        rc = _run_build(argparse.Namespace(content_dir="content/sample", out_dir=str(overlay), check=False))
        if rc != 0:
            return rc
        if not args.skip_checks:
            rc = _run_validate(argparse.Namespace(static_dir=str(overlay), base_dir="static", content_dir="content/sample"))
            if rc != 0:
                return rc
        return run_preview_server(
            DEFAULT_STATIC_DIR,
            port=args.port,
            page=args.page,
            overlay_dir=overlay,
            open_browser=not args.no_open,
        )

    if args.rebuild:
        rc = _run_build(argparse.Namespace(content_dir="content", out_dir=None, check=False))
        if rc != 0:
            return rc
    if not args.skip_checks:
        rc = _run_validate(argparse.Namespace(static_dir="static", base_dir=None, content_dir=None))
        if rc != 0:
            return rc
        rc = _run_build(argparse.Namespace(content_dir="content", out_dir=None, check=True))
        if rc != 0:
            return rc
    return run_preview_server(
        DEFAULT_STATIC_DIR,
        port=args.port,
        page=args.page,
        open_browser=not args.no_open,
    )


def main(argv: list[str] | None = None) -> int:
    """Executa subcomandos CLI e retorna código de saída compatível com CI."""
    args = _build_parser().parse_args(argv)
    if args.command == "validate":
        return _run_validate(args)
    if args.command == "build":
        return _run_build(args)
    if args.command == "serve":
        return _run_serve(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
