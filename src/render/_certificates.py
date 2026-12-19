"""Página de evidências públicas dos certificados, sem carregar o documento completo."""

from typing import Any

from src.content import Certificate, LocaleConfig, ValidatedSite
from src.content._certificates import CERTIFICATE_GROUPS
from src.render._layout import esc, format_date, render_footer, render_head, render_lang_switch, tr


def _certificate_card(entry: Certificate, code: str, labels: dict[str, Any]) -> str:
    title = tr(entry.title, code)
    metadata = [esc(tr(entry.issuer, code))] if entry.issuer else []
    if entry.issued:
        date = format_date(entry.issued, code, spell_day=True)
        metadata.append(f'<time datetime="{esc(entry.issued)}">{date}</time>')
    if entry.expires:
        date = format_date(entry.expires, code, spell_day=True)
        metadata.append(f'{esc(labels["valid_until"])} <time datetime="{esc(entry.expires)}">{date}</time>')
    lang_attr = f' lang="{esc(entry.lang)}"' if entry.lang else ""
    caption = f'<p class="profile-muted">{" · ".join(metadata)}</p>' if metadata else ""
    verification = ""
    if entry.verification_url:
        verify_label = labels["verify"]
        accessible_label = f"{verify_label} · {title}"
        verification = (
            f'\n          <p><a href="{esc(entry.verification_url)}" aria-label="{esc(accessible_label)}">'
            f'{esc(verify_label)}</a></p>'
        )
    if entry.pdf_url:
        label = labels["open_pdf"]
        document = (
            f'          <p><a href="{esc(entry.pdf_url)}" aria-label="{esc(label)} · {esc(title)}">'
            f'{esc(label)}</a></p>'
        )
    else:
        document = f'''          <a class="certificate-image noprint" href="../{esc(entry.full_image)}">
            <img src="../{esc(entry.thumbnail)}" width="{entry.width}" height="{entry.height}" loading="lazy" decoding="async" alt="{esc(tr(entry.alt, code))}">
            <span>{esc(labels["open_image"])}</span>
          </a>'''
    return f'''        <article class="card" id="cert-{esc(entry.id)}" tabindex="-1">
          <h3{lang_attr}>{esc(title)}</h3>
          {caption}
{document}{verification}
        </article>'''


def render_certificates_page(site: ValidatedSite, locale: LocaleConfig) -> str:
    code = locale.code
    ui = site.ui_texts[code]
    labels = ui["certificates"]
    profile = site.profile_raw
    active = [item for item in site.locales if item.active]
    default = next(item for item in active if item.is_base)
    head = render_head(
        title=f'{labels["title"]} — {profile["name"]}',
        description=labels["description"],
        page_name="certificados.html",
        xdefault_href=f"../{default.dir}/certificados.html",
        css_version=ui["css_version_index"],
        locale=locale,
        active_locales=active,
    )
    groups: dict[str, list[str]] = {key: [] for key in CERTIFICATE_GROUPS}
    for entry in site.certificates:
        groups[entry.kind].append(_certificate_card(entry, code, labels))

    sections = []
    links = []
    for kind, cards in groups.items():
        if not cards:
            continue
        heading = esc(labels["groups"][kind])
        cards_html = "\n".join(cards)
        sections.append(
            f'    <section class="wrap" id="{kind}"><h2>{heading}</h2>\n'
            f'      <div class="grid">\n{cards_html}\n      </div>\n    </section>'
        )
        links.append(f'<a href="#{kind}">{heading}</a>')
    sections_html = "\n".join(sections)
    navigation = (
        f'<nav class="section-nav noprint" aria-label="{esc(ui["on_this_page_aria"])}">{"".join(links)}</nav>'
        if links else f'<p>{esc(labels["empty"])}</p>'
    )
    lang = render_lang_switch(locale, active, "certificados.html", ui)
    footer = render_footer(site, locale, ui, links_key="footer_projects_links", include_tools=False)
    return f'''<!DOCTYPE html>
<html lang="{esc(code)}">
{head}
<body class="certificate-catalog">
  <a class="skip-link" href="#main">{esc(ui["skip_link"])}</a>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="index.html">{esc(ui["nav_home"])}</a>
      {lang}
    </div>
  </header>
  <main id="main" tabindex="-1">
    <section class="hero wrap">
      <h1>{esc(labels["title"])}</h1>
      <p class="lead">{esc(labels["description"])}</p>
      {navigation}
    </section>
{sections_html}
  </main>
{footer}
</body>
</html>
'''
