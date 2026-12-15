"""Auditoria estática autônoma de HTML e contraste de tema em memória."""

from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser
import posixpath
import re

REQUIRED_ENTRYPOINTS = ("pt-BR/index.html", "en/index.html", "404.html")
PRINCIPAL_PAGES = frozenset(
    ("pt-BR/index.html", "en/index.html", "pt-BR/projetos.html", "en/projetos.html")
)
HOME_PAGES = frozenset(("pt-BR/index.html", "en/index.html"))
PROJECT_PAGES = frozenset(("pt-BR/projetos.html", "en/projetos.html"))
NOINDEX_EXACT = frozenset(
    (
        "pt-BR/experimentais.html",
        "pt-BR/estudos-visuais.html",
        "pt-BR/portfolio-experimental.html",
        "pt-BR/carreira-experimental.html",
    )
)
FORBIDDEN_TAGS = frozenset(("script", "form", "iframe"))
UNSAFE_URL_PREFIXES = ("javascript:", "data:", "vbscript:")
THEME_COLOR_TOKENS = ("--bg", "--panel", "--ink", "--muted", "--accent", "--button-text")
CONTRAST_PAIRS = (
    ("--ink", "--bg"),
    ("--muted", "--bg"),
    ("--ink", "--panel"),
    ("--muted", "--panel"),
    ("--accent", "--bg"),
    ("--button-text", "--accent"),
)
MIN_WCAG_AA_CONTRAST = 4.5
_HEADING_RE = re.compile(r"^h([1-6])$")
_REFRESH_URL_RE = re.compile(r"url\s*=\s*['\"]?([^'\";\s]+)", re.IGNORECASE)
_NONLOCAL_URL_RE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.IGNORECASE)
_DECL_RE = re.compile(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", re.IGNORECASE)
_HEX_RE = re.compile(r"^#([0-9a-f]{3}|[0-9a-f]{6})$", re.IGNORECASE)


@dataclass(frozen=True)
class AuditIssue:
    """Representa uma inconsistência encontrada pela auditoria estática."""

    path: str
    code: str
    message: str


class _HtmlInspector(HTMLParser):
    """Coleta estrutura, links e marcações relevantes de uma página HTML."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.h1_count = 0
        self.headings: list[int] = []
        self.landmarks: set[str] = set()
        self.forbidden_tags: list[str] = []
        self.external_resources: list[str] = []
        self.unsafe_urls: list[str] = []
        self.html_links: list[str] = []
        self.ids: set[str] = set()
        self.has_noindex = False
        self.redirect_target: str | None = None
        self.text_chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        tag_l = tag.lower()
        attrs = {k.lower(): (v or "") for k, v in attrs_list}
        if tag_l in FORBIDDEN_TAGS:
            self.forbidden_tags.append(tag_l)
        if tag_l in ("header", "nav", "main", "footer"):
            self.landmarks.add(tag_l)
        if tag_l == "h1":
            self.h1_count += 1
        heading_match = _HEADING_RE.match(tag_l)
        if heading_match:
            self.headings.append(int(heading_match.group(1)))
        if "id" in attrs and attrs["id"]:
            self.ids.add(attrs["id"])
        self._inspect_meta_and_urls(tag_l, attrs)

    def handle_data(self, data: str) -> None:
        if data.strip():
            self.text_chunks.append(data)

    def _inspect_meta_and_urls(self, tag: str, attrs: dict[str, str]) -> None:
        if tag == "meta":
            name = attrs.get("name", "").lower()
            http_eq = attrs.get("http-equiv", "").lower()
            content = attrs.get("content", "")
            if name == "robots" and "noindex" in re.split(r"[,\s]+", content.lower()):
                self.has_noindex = True
            if http_eq == "refresh":
                match = _REFRESH_URL_RE.search(content)
                self.redirect_target = match.group(1) if match else ""
        for attr in ("href", "src"):
            raw = attrs.get(attr, "").strip()
            if not raw:
                continue
            low = raw.lower()
            if low.startswith(UNSAFE_URL_PREFIXES):
                self.unsafe_urls.append(raw)
            is_resource = (tag == "link" and "stylesheet" in attrs.get("rel", "").lower()) or (
                attr == "src"
            )
            if is_resource and (low.startswith(("http://", "https://", "//"))):
                self.external_resources.append(raw)
            if tag == "a" and attr == "href":
                target = raw.split("#", 1)[0].split("?", 1)[0]
                if (
                    target.endswith(".html")
                    and not low.startswith(("http://", "https://", "//", "mailto:", "tel:", "#"))
                    and not low.startswith(UNSAFE_URL_PREFIXES)
                ):
                    self.html_links.append(target)


def _needs_noindex(path: str, is_redirect: bool) -> bool:
    if is_redirect or path in NOINDEX_EXACT:
        return True
    return (
        path.startswith("pt-BR/documentacao/")
        or path.startswith("pt-BR/estudo-")
        or "/perfil-experimental/" in path
    )


def _resolve_html_target(source_path: str, target: str) -> str:
    clean = target.split("#", 1)[0].split("?", 1)[0]
    if clean.startswith("/portfolio/"):
        return clean[len("/portfolio/") :].lstrip("/")
    if clean.startswith("/"):
        return clean.lstrip("/")
    base_dir = posixpath.dirname(source_path)
    return posixpath.normpath(posixpath.join(base_dir, clean))


def _audit_single_page(
    path: str, html: str, known_paths: set[str], *, requires_wip_redirect: bool
) -> list[AuditIssue]:
    issues: list[AuditIssue] = []
    if "{{" in html:
        issues.append(AuditIssue(path, "TEMPLATE_LEAK", "Marca '}}' ou '{{' encontrada no HTML."))
    parser = _HtmlInspector()
    parser.feed(html)
    parser.close()

    for tag in sorted(set(parser.forbidden_tags)):
        issues.append(AuditIssue(path, "FORBIDDEN_TAG", f"Tag proibida <{tag}> detectada."))
    for url in parser.unsafe_urls:
        issues.append(AuditIssue(path, "UNSAFE_URL", f"Esquema de URL inseguro: {url}"))
    for res in parser.external_resources:
        issues.append(AuditIssue(path, "EXTERNAL_RESOURCE", f"Recurso externo proibido: {res}"))

    target = parser.redirect_target
    if _needs_noindex(path, target is not None) and not parser.has_noindex:
        issues.append(AuditIssue(path, "MISSING_NOINDEX", "Página exige <meta name='robots' content='noindex'>."))

    if requires_wip_redirect:
        if (
            not target
            or _NONLOCAL_URL_RE.match(target)
            or "\\" in target
            or _resolve_html_target(path, target) != "wip.html"
            or "wip.html" not in known_paths
        ):
            issues.append(AuditIssue(
                path, "SUSPENDED_VARIANT_PAGE", "Página de Variante suspensa deve redirecionar para wip.html."
            ))

    if target is not None:
        if not target:
            issues.append(AuditIssue(path, "BROKEN_REDIRECT", "Redirect sem URL de destino."))
        elif not target.lower().startswith(("http://", "https://")):
            resolved = _resolve_html_target(path, target)
            if target.endswith(".html") and resolved not in known_paths:
                issues.append(
                    AuditIssue(path, "BROKEN_REDIRECT", f"Destino ausente: {target} ({resolved}).")
                )
        return issues

    if parser.h1_count != 1:
        issues.append(AuditIssue(path, "H1_COUNT", f"Esperado exatamente 1 <h1>, encontrado {parser.h1_count}."))
    for prev, curr in zip(parser.headings, parser.headings[1:]):
        if curr > prev + 1:
            issues.append(
                AuditIssue(path, "HEADING_SKIP", f"Salto de hierarquia de título: h{prev} -> h{curr}.")
            )

    if path in PRINCIPAL_PAGES:
        missing_landmarks = sorted({"header", "nav", "main", "footer"} - parser.landmarks)
        if missing_landmarks:
            issues.append(
                AuditIssue(path, "MISSING_LANDMARK", f"Landmarks ausentes: {', '.join(missing_landmarks)}.")
            )
    full_text = " ".join(parser.text_chunks)
    if path in HOME_PAGES:
        if "dados-curriculo" not in parser.ids:
            issues.append(AuditIssue(path, "MISSING_ATS_COPY", "Bloco #dados-curriculo ausente."))
        if "SFIA" not in full_text or "NICE" not in full_text:
            issues.append(AuditIssue(path, "MISSING_FRAMEWORK", "Referencial SFIA ou NICE ausente."))
    if path in PROJECT_PAGES and "dados-projetos" not in parser.ids:
        issues.append(AuditIssue(path, "MISSING_ATS_COPY", "Bloco #dados-projetos ausente."))

    for href in parser.html_links:
        resolved = _resolve_html_target(path, href)
        if resolved not in known_paths:
            issues.append(AuditIssue(path, "BROKEN_LINK", f"Link interno quebrado: {href} -> {resolved}."))
    return issues


def _hex_to_rgb(value: str) -> tuple[int, int, int] | None:
    match = _HEX_RE.match(value.strip())
    if not match:
        return None
    raw = match.group(1)
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    return int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16)


def _channel_luminance(channel: int) -> float:
    srgb = channel / 255.0
    return srgb / 12.92 if srgb <= 0.04045 else ((srgb + 0.055) / 1.055) ** 2.4


def _contrast_ratio(fg_hex: str, bg_hex: str) -> float | None:
    fg = _hex_to_rgb(fg_hex)
    bg = _hex_to_rgb(bg_hex)
    if fg is None or bg is None:
        return None
    lum1 = 0.2126 * _channel_luminance(fg[0]) + 0.7152 * _channel_luminance(fg[1]) + 0.0722 * _channel_luminance(fg[2])
    lum2 = 0.2126 * _channel_luminance(bg[0]) + 0.7152 * _channel_luminance(bg[1]) + 0.0722 * _channel_luminance(bg[2])
    lighter, darker = (lum1, lum2) if lum1 >= lum2 else (lum2, lum1)
    return (lighter + 0.05) / (darker + 0.05)


def _extract_root_tokens(css_block: str) -> dict[str, str]:
    tokens: dict[str, str] = {}
    root_idx = css_block.find(":root")
    if root_idx == -1:
        return tokens
    brace_start = css_block.find("{", root_idx)
    brace_end = css_block.find("}", brace_start)
    if brace_start == -1 or brace_end == -1:
        return tokens
    for name, val in _DECL_RE.findall(css_block[brace_start + 1 : brace_end]):
        tokens[name.lower()] = val.strip()
    return tokens


def _audit_theme_css(theme_css: str) -> list[AuditIssue]:
    issues: list[AuditIssue] = []
    cleaned = re.sub(r"/\*.*?\*/", "", theme_css, flags=re.DOTALL)
    dark_marker = "@media (prefers-color-scheme: dark)"
    dark_idx = cleaned.find(dark_marker)
    light_part = cleaned[:dark_idx] if dark_idx != -1 else cleaned
    dark_part = cleaned[dark_idx:] if dark_idx != -1 else ""

    light_tokens = _extract_root_tokens(light_part)
    dark_tokens = {**light_tokens, **_extract_root_tokens(dark_part)}
    modes = [("claro", light_tokens), ("escuro", dark_tokens)] if dark_idx != -1 else [("claro", light_tokens)]

    for mode_name, tokens in modes:
        for tok in THEME_COLOR_TOKENS:
            if tok not in tokens or _hex_to_rgb(tokens[tok]) is None:
                issues.append(
                    AuditIssue("assets/css/theme.css", "MISSING_THEME_TOKEN", f"Token {tok} ausente ou inválido no modo {mode_name}.")
                )
        for fg, bg in CONTRAST_PAIRS:
            if fg in tokens and bg in tokens:
                ratio = _contrast_ratio(tokens[fg], tokens[bg])
                if ratio is not None and ratio < MIN_WCAG_AA_CONTRAST:
                    issues.append(
                        AuditIssue(
                            "assets/css/theme.css",
                            "LOW_CONTRAST",
                            f"Contraste {fg}/{bg} no modo {mode_name} = {ratio:.2f}:1 (< {MIN_WCAG_AA_CONTRAST}:1).",
                        )
                    )
    return issues


def audit_static_html(
    html_files: dict[str, str],
    theme_css: str | None = None,
    *,
    wip_redirect_paths: frozenset[str] = frozenset(),
) -> tuple[AuditIssue, ...]:
    """Audita páginas HTML estáticas e tokens de tema visual em memória."""
    if not html_files:
        return (AuditIssue("", "EMPTY_SITE", "Nenhum arquivo HTML encontrado para auditoria."),)

    issues: list[AuditIssue] = []
    known_paths = set(html_files.keys())
    required_paths = set(REQUIRED_ENTRYPOINTS)
    required_paths.update(path for path in wip_redirect_paths if path.endswith("/index.html"))
    for required in sorted(required_paths - known_paths):
        issues.append(
            AuditIssue(required, "MISSING_ENTRYPOINT", f"Ponto de entrada obrigatório ausente: {required}.")
        )

    for path in sorted(known_paths):
        issues.extend(_audit_single_page(
            path, html_files[path], known_paths, requires_wip_redirect=path in wip_redirect_paths
        ))

    if theme_css is not None:
        issues.extend(_audit_theme_css(theme_css))

    return tuple(issues)
