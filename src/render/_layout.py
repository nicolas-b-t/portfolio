"""Utilitários de escape, localização e moldura HTML compartilhada."""

from __future__ import annotations

import html
from typing import Any

from src.content import LocaleConfig, ValidatedSite

_MONTHS_PT = {
    1: "janeiro", 2: "fevereiro", 3: "março", 4: "abril",
    5: "maio", 6: "junho", 7: "julho", 8: "agosto",
    9: "setembro", 10: "outubro", 11: "novembro", 12: "dezembro",
}
_MONTHS_EN = {
    1: "January", 2: "February", 3: "March", 4: "April",
    5: "May", 6: "June", 7: "July", 8: "August",
    9: "September", 10: "October", 11: "November", 12: "December",
}


def esc(value: Any) -> str:
    """Escapa texto para HTML5 seguro com aspas duplas."""
    return html.escape("" if value is None else str(value), quote=True)


def tr(value: Any, code: str) -> str:
    """Resolve LocalizedText (str simples ou mapa por código BCP-47)."""
    if isinstance(value, dict):
        return str(value.get(code, next(iter(value.values()), "")))
    return "" if value is None else str(value)


def format_date(iso: str, code: str, *, spell_day: bool = False) -> str:
    """Formata data ISO (YYYY, YYYY-MM ou YYYY-MM-DD) mantendo <time> semântico."""
    parts = iso.strip().split("-")
    if len(parts) == 1:
        return esc(parts[0])
    if len(parts) == 2:
        year, month = parts[0], int(parts[1])
        if code.startswith("pt"):
            return f"{_MONTHS_PT[month]} de {year}"
        return f"{_MONTHS_EN[month]} {year}"
    if len(parts) == 3:
        year, month, day = parts[0], parts[1], parts[2]
        if spell_day:
            if code.startswith("pt"):
                return f"{int(day)} de {_MONTHS_PT[int(month)]} de {year}"
            return f"{_MONTHS_EN[int(month)]} {int(day)}, {year}"
        return f"{day}/{month}/{year}"
    return esc(iso)


def render_skill_tag(tag: dict[str, Any]) -> str:
    """Renderiza item <li> de competência ou tecnologia com lang e nota opcional."""
    lang_attr = f' lang="{esc(tag["lang"])}"' if tag.get("lang") else ""
    note_html = f'<span class="skill-note">, {esc(tag["note"])}</span>' if tag.get("note") else ""
    if tag.get("abbr_title"):
        inner = f'<abbr title="{esc(tag["abbr_title"])}"{lang_attr}>{esc(tag["text"])}</abbr>'
        return f"<li>{inner}</li>"
    return f"<li{lang_attr}>{esc(tag['text'])}{note_html}</li>"


def render_lang_cert(cert: dict[str, Any], code: str, evidence: str = "") -> str:
    """Renderiza item <li> de certificação de idioma tolerando parceiro e validade opcionais."""
    partner = ""
    if cert.get("partner_name") and cert.get("partner_url"):
        prefix = f"{esc(tr(cert['partner_prefix'], code))} " if cert.get("partner_prefix") else ""
        partner = f' · {prefix}<a href="{esc(cert["partner_url"])}">{esc(cert["partner_name"])}</a>'
    expires = (
        f' – <time datetime="{esc(cert["expires"])}">{format_date(cert["expires"], code)}</time>'
        if cert.get("expires")
        else ""
    )
    return (
        f'<li class="card"><h4>{esc(cert["title"])}{esc(tr(cert["title_suffix"], code))}</h4>'
        f'<p class="profile-affiliation"><a href="{esc(cert["issuer_url"])}" hreflang="en">{esc(cert["issuer_name"])}</a>{partner}</p>'
        f'<p class="profile-affiliation">{esc(cert["score_breakdown"])}</p>'
        f'<p class="profile-muted"><time datetime="{esc(cert["date"])}">{format_date(cert["date"], code)}</time>{expires}</p>{evidence}</li>'
    )


def render_head(
    *,
    title: str,
    description: str,
    page_name: str,
    xdefault_href: str,
    css_version: str,
    locale: LocaleConfig,
    active_locales: list[LocaleConfig],
) -> str:
    """Renderiza bloco <head> com hreflang dinâmico, styles.css e theme.css."""
    alt_links = []
    for loc in active_locales:
        href = page_name if loc.code == locale.code else f"../{loc.dir}/{page_name}"
        alt_links.append(f'  <link rel="alternate" hreflang="{esc(loc.code)}" href="{esc(href)}">')
    alt_links.append(f'  <link rel="alternate" hreflang="x-default" href="{esc(xdefault_href)}">')
    alts = "\n".join(alt_links)
    return "\n".join(
        [
            "<head>",
            '  <meta charset="utf-8">',
            '  <meta name="viewport" content="width=device-width, initial-scale=1">',
            f"  <title>{esc(title)}</title>",
            f'  <meta name="description" content="{esc(description)}">',
            '  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">',
            alts,
            f'  <link rel="stylesheet" href="../assets/css/styles.css?v={esc(css_version)}">',
            f'  <link rel="stylesheet" href="../assets/css/theme.css?v={esc(css_version)}">',
            "</head>",
        ]
    )


def render_lang_switch(
    locale: LocaleConfig,
    active_locales: list[LocaleConfig],
    page_name: str,
    ui: dict[str, Any],
) -> str:
    """Renderiza seletor de Variantes ativas e link para idiomas em preparação."""
    items = []
    for loc in active_locales:
        if loc.code == locale.code:
            items.append(f'<span class="is-current" aria-current="page" lang="{esc(loc.code)}">{esc(loc.label)}</span>')
        else:
            items.append(
                f'<a href="../{esc(loc.dir)}/{esc(page_name)}" hreflang="{esc(loc.code)}" lang="{esc(loc.code)}">{esc(loc.label)}</a>'
            )
    other_attr = f" {ui['other_langs_attr']}" if ui.get("other_langs_attr") else ""
    items.append(f'<a href="../wip.html"{other_attr}>{esc(ui["other_langs_label"])}</a>')
    inner = "\n        ".join(items)
    return f'<nav class="lang-switch" aria-label="{esc(ui["lang_switch_aria"])}">\n        {inner}\n      </nav>'


def render_footer(
    site: ValidatedSite,
    locale: LocaleConfig,
    ui: dict[str, Any],
    *,
    links_key: str,
    include_tools: bool,
) -> str:
    """Renderiza rodapé comum com links locais e ferramentas visuais opcionais."""
    prof = site.profile_raw
    links = " · ".join(
        f'<a href="{esc(item["href"])}">{esc(item["label"])}</a>' for item in ui[links_key]
    )
    extra = f' <span class="noprint">{esc(ui["footer_extra_note"])}</span>' if ui.get("footer_extra_note") else ""
    tools_html = ""
    if include_tools:
        tools = ui["footer_tools"]
        opts = []
        for idx, opt in enumerate(tools["options"]):
            chk = " checked" if idx == 0 else ""
            lbl = (
                f'<span lang="{esc(opt["lang"])}">{esc(opt["label"])}</span>'
                if opt.get("lang")
                else esc(opt["label"])
            )
            opts.append(
                f'<label for="{esc(opt["id"])}"><input type="radio" name="estilo-visual" value="{esc(opt["value"])}" id="{esc(opt["id"])}"{chk}> {lbl}</label>'
            )
        opts_block = "\n            ".join(opts)
        tools_html = f"""
      <div class="footer-tools noprint">
        <a class="version-switch" href="{esc(tools["switch_href"])}" title="{esc(tools["switch_label"])}" aria-label="{esc(tools["switch_label"])}"><span aria-hidden="true">⇄</span></a>
        <details class="style-switch">
          <summary title="{esc(tools["styles_title"])}"><span aria-hidden="true">◇</span><span class="visually-hidden">{esc(tools["styles_title"])}</span></summary>
          <fieldset>
            <legend>{esc(tools["legend"])}</legend>
            {opts_block}
          </fieldset>
        </details>
      </div>"""

    return f"""  <footer class="site-footer">
    <div class="wrap">
      <p class="noprint">{links}</p>
      <p>&copy; <span>{esc(prof["copyright_year"])}</span> {esc(prof["name"])}.{extra}</p>{tools_html}
    </div>
  </footer>"""
