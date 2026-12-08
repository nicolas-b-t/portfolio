"""Servidor HTTP local de prévia para testes em loopback com suporte a /portfolio/ e 404.html."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import mimetypes
from pathlib import Path
from typing import Any
from urllib.parse import unquote
import webbrowser

from src.files import ensure_within_root

LOOPBACK_HOSTS = frozenset(("127.0.0.1", "localhost"))
_TEXT_EXTENSIONS = frozenset((".html", ".htm", ".css", ".js", ".svg", ".json", ".txt", ".md", ".xml"))


def validate_loopback_host(host: str) -> str:
    """Garante que o servidor escuta apenas em interface loopback local."""
    if host not in LOOPBACK_HOSTS:
        raise ValueError(f"Host não permitido para prévia local (apenas loopback): {host!r}")
    return host


def _strip_portfolio_prefix(path: str) -> str:
    if path == "/portfolio":
        return "/"
    if path.startswith("/portfolio/"):
        return path[len("/portfolio") :]
    return path


def resolve_preview_file(
    url_path: str, static_dir: Path, overlay_dir: Path | None = None
) -> tuple[Path | None, int]:
    """Resolve rota HTTP para arquivo seguro em overlay_dir/static_dir ou 404.html."""
    raw_path = unquote(url_path.split("?", 1)[0].split("#", 1)[0])
    if "\x00" in raw_path or "\\" in raw_path:
        return None, 403

    clean = _strip_portfolio_prefix(raw_path)
    segments = [seg for seg in clean.split("/") if seg]
    if any(seg in (".", "..") for seg in segments):
        return None, 403

    rel_str = clean.lstrip("/")
    if not rel_str or rel_str.endswith("/"):
        rel_str += "index.html"

    roots = [r for r in (overlay_dir, static_dir) if r is not None]
    for root in roots:
        try:
            candidate = ensure_within_root(Path(rel_str), root)
        except ValueError:
            return None, 403
        if candidate.is_dir():
            try:
                candidate = ensure_within_root(Path(rel_str) / "index.html", root)
            except ValueError:
                return None, 403
        if candidate.is_file():
            return candidate, 200

    try:
        page_404 = ensure_within_root(Path("404.html"), static_dir)
    except ValueError:
        return None, 404
    return (page_404 if page_404.is_file() else None), 404


def _content_type_for(file_path: Path) -> str:
    ext = file_path.suffix.lower()
    if ext == ".svg":
        return "image/svg+xml; charset=utf-8"
    if ext == ".json":
        return "application/json; charset=utf-8"
    guessed, _ = mimetypes.guess_type(str(file_path))
    mime = guessed or "application/octet-stream"
    if mime.startswith("text/") or ext in _TEXT_EXTENSIONS:
        return f"{mime}; charset=utf-8"
    return mime


def create_preview_server(
    static_dir: Path,
    *,
    port: int = 8001,
    overlay_dir: Path | None = None,
    host: str = "127.0.0.1",
) -> ThreadingHTTPServer:
    """Cria servidor HTTP local sem cache para static_dir (com overlay opcional)."""
    safe_host = validate_loopback_host(host)
    resolved_static = static_dir.resolve()
    resolved_overlay = overlay_dir.resolve() if overlay_dir is not None else None

    class _PreviewHandler(BaseHTTPRequestHandler):
        def _serve(self, *, send_body: bool) -> None:
            target, status = resolve_preview_file(self.path, resolved_static, resolved_overlay)
            if target is None:
                body = b"403 Forbidden\n" if status == 403 else b"404 Not Found\n"
                content_type = "text/plain; charset=utf-8"
            else:
                body = target.read_bytes()
                content_type = _content_type_for(target)

            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store, must-revalidate")
            self.end_headers()
            if send_body:
                self.wfile.write(body)

        def do_GET(self) -> None:
            self._serve(send_body=True)

        def do_HEAD(self) -> None:
            self._serve(send_body=False)

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            status = args[1] if len(args) > 1 else "-"
            print(f"[{status}] {self.path}")

    if port == 0:
        return ThreadingHTTPServer((safe_host, 0), _PreviewHandler)

    for candidate_port in range(port, port + 20):
        try:
            return ThreadingHTTPServer((safe_host, candidate_port), _PreviewHandler)
        except OSError:
            continue
    return ThreadingHTTPServer((safe_host, 0), _PreviewHandler)


def run_preview_server(
    static_dir: Path,
    *,
    port: int = 8001,
    page: str = "pt-BR/index.html",
    overlay_dir: Path | None = None,
    open_browser: bool = True,
    host: str = "127.0.0.1",
) -> int:
    """Inicia servidor local, imprime atalhos úteis e abre o navegador padrão."""
    server = create_preview_server(static_dir, port=port, overlay_dir=overlay_dir, host=host)
    actual_port = int(server.server_address[1])
    base_url = f"http://{host}:{actual_port}"
    start_url = f"{base_url}/{page.lstrip('/')}"

    print(f"Servidor de prévia ativo em: {base_url}/")
    if overlay_dir is not None:
        print(f"Modo exemplo (--sample) sobreposto a partir de: {overlay_dir}")
    print("Atalhos principais:")
    print(f"  - Currículo pt-BR:  {base_url}/pt-BR/index.html")
    print(f"  - Currículo en-US:  {base_url}/en/index.html")
    print(f"  - Projetos pt-BR:   {base_url}/pt-BR/projetos.html")
    print(f"  - Projetos en-US:   {base_url}/en/projetos.html")
    print(f"  - Experimentais:    {base_url}/pt-BR/experimentais.html")
    print(f"  - Documentação:     {base_url}/pt-BR/documentacao/index.html")
    print(f"  - Teste 404:        {base_url}/rota-inexistente")
    print("Pressione Ctrl+C para encerrar.")

    if open_browser:
        webbrowser.open(start_url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        server.server_close()
    return 0
