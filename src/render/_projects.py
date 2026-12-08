"""Renderização da página de projetos e publicações (projetos.html)."""

from __future__ import annotations

from typing import Any

from src.content import LocaleConfig, ValidatedSite
from src.render._ats import render_dados_projetos
from src.render._layout import esc, render_footer, render_head, render_lang_switch, render_skill_tag, tr


def _localized_anchor(item: dict[str, Any], locale: LocaleConfig) -> str:
    aliases = item.get("anchor_aliases") or []
    if not locale.is_base and aliases:
        return str(aliases[0])
    return str(item["id"])


def _join_members(members: list[dict[str, Any]], code: str) -> str:
    parts = [
        f'<a href="{esc(m["href"])}">{esc(m["name"])}</a>' if m.get("href") else esc(m["name"])
        for m in members
    ]
    if not parts:
        return ""
    if len(parts) == 1:
        return parts[0] + "."
    conj = " e " if code.startswith("pt") else ", and "
    return ", ".join(parts[:-1]) + conj + parts[-1] + "."


def _render_team_block(team: dict[str, Any], code: str) -> str:
    title = esc(tr(team["title"], code))
    members_p = _join_members(team["members"], code)
    aria = esc(tr(team["profiles_aria"], code))
    profiles = "".join(
        f'<li><a href="{esc(p["href"])}">{esc(tr(p["label"], code))}</a></li>'
        for p in team["profiles"]
    )
    return (
        f"<h4>{title}</h4>"
        f"<p>{members_p}</p>"
        f'<ul class="profile-links" aria-label="{aria}">{profiles}</ul>'
    )


def _render_group_note(note: Any, code: str) -> str:
    if not isinstance(note, dict):
        return ""
    raw_text = note.get(code)
    if not isinstance(raw_text, str) or not raw_text.strip():
        return ""
    escaped = esc(raw_text)
    href = note.get("link_href")
    label = tr(note.get("link_label"), code) if note.get("link_label") else ""
    if href and label and label in raw_text:
        link_html = f'<a href="{esc(href)}">{esc(label)}</a>'
        escaped = escaped.replace(esc(label), link_html, 1)
    return f"<p>{escaped}</p>"


def _render_project_card(project: dict[str, Any], locale: LocaleConfig, ui: dict[str, Any]) -> str:
    code = locale.code
    plbl = ui["project_labels"]
    card_id = _localized_anchor(project, locale)

    contrib_html = ""
    if project.get("contribution") and project.get("show_contribution_in_card", True):
        contrib_html = (
            f'\n              <dt>{esc(plbl["contribution"])}</dt>'
            f'\n              <dd>{esc(tr(project["contribution"], code))}</dd>'
        )

    links_html = "\n".join(
        f'            <p><a href="{esc(tr(lnk["href"], code))}">{esc(tr(lnk["label"], code))}</a></p>'
        for lnk in project.get("links", [])
    )

    details_parts: list[str] = []
    if project.get("team_block"):
        details_parts.append(_render_team_block(project["team_block"], code))
    for grp in project.get("groups", []):
        note_html = _render_group_note(grp.get("note"), code)
        if note_html:
            details_parts.append(note_html)
        items = "".join(render_skill_tag(tag) for tag in grp["items"][code])
        details_parts.append(
            f'<h4 class="skill-subheading">{esc(tr(grp["title"], code))}</h4>'
            f'<ul class="skill-list" role="list">{items}</ul>'
        )

    details_html = ""
    if details_parts and project.get("summary_label"):
        summary_aria = (
            f' aria-label="{esc(tr(project["summary_aria"], code))}"'
            if project.get("summary_aria")
            else ""
        )
        summary_lbl = esc(tr(project["summary_label"], code))
        inner = "\n              ".join(details_parts)
        details_html = (
            f'\n            <details class="project-details">\n'
            f'              <summary{summary_aria}>{summary_lbl}</summary>\n'
            f'              {inner}\n'
            f'            </details>'
        )

    return f"""          <article class="card" id="{esc(card_id)}" tabindex="-1">
            <p class="meta">{esc(tr(project["meta"], code))}</p>
            <h3 data-icon="{esc(project["icon"])}"><a href="{esc(project["href"])}">{esc(tr(project["title"], code))}</a></h3>
            <dl class="project-summary">
              <dt>{esc(plbl["objective"])}</dt>
              <dd>{esc(tr(project["objective"], code))}</dd>{contrib_html}
              <dt>{esc(plbl["outcome"])}</dt>
              <dd>{esc(tr(project["outcome"], code))}</dd>
            </dl>
{links_html}{details_html}
          </article>"""


def _render_publication_card(
    pub: dict[str, Any],
    proj_anchors: dict[str, str],
    locale: LocaleConfig,
) -> str:
    code = locale.code
    pub_id = _localized_anchor(pub, locale)
    doi_html = (
        f'\n            <p><a href="{esc(pub["doi_url"])}">{esc(tr(pub["doi_label"], code))}</a></p>'
        if pub.get("doi_url")
        else ""
    )
    proj_link_html = ""
    target_proj = pub.get("projeto_id")
    if target_proj and target_proj in proj_anchors and pub.get("project_link_label"):
        proj_link_html = (
            f'\n            <p><a href="#{esc(proj_anchors[target_proj])}">'
            f'{esc(tr(pub["project_link_label"], code))}</a></p>'
        )
    return f"""          <article class="card" id="{esc(pub_id)}" tabindex="-1">
            <p class="meta">{esc(tr(pub["meta"], code))} · <time datetime="{esc(pub["year"])}">{esc(pub["year"])}</time> · {esc(tr(pub["role"], code))}</p>
            <h3>{esc(tr(pub["title"], code))}</h3>
            <p><cite>{esc(pub["venue_title"])}</cite>. {esc(tr(pub["citation_suffix"], code))}</p>
            <p>{esc(tr(pub["summary"], code))}</p>{doi_html}{proj_link_html}
          </article>"""


def render_projects_page(site: ValidatedSite, locale: LocaleConfig) -> str:
    """Renderiza documento HTML5 completo para projetos.html da Variante."""
    code = locale.code
    ui = site.ui_texts[code]
    prof = site.profile_raw
    proj = site.projects_raw
    active_locales = [loc for loc in site.locales if loc.active]
    sids = ui["section_ids"]
    titles = ui["section_titles"]

    head = render_head(
        title=f'{ui["projects_title_prefix"]} — {prof["name"]}',
        description=tr(prof["meta_description"]["projects"], code),
        page_name="projetos.html",
        xdefault_href=ui["projects_xdefault"],
        css_version=ui["css_version_projects"],
        locale=locale,
        active_locales=active_locales,
    )
    lang_sw = render_lang_switch(locale, active_locales, "projetos.html", ui)
    lead_html = f'\n      <p class="lead">{esc(ui["projects_hero_lead"])}</p>' if ui.get("projects_hero_lead") else ""

    proj_anchors = {p["id"]: _localized_anchor(p, locale) for p in proj["projetos"]}
    project_cards = "\n".join(_render_project_card(p, locale, ui) for p in proj["projetos"])
    pub_cards = "\n".join(_render_publication_card(pub, proj_anchors, locale) for pub in proj["publicacoes"])
    footer = render_footer(site, locale, ui, links_key="footer_projects_links", include_tools=False)
    ats = render_dados_projetos(site, locale, ui)

    return f"""<!DOCTYPE html>
<html lang="{esc(code)}">
{head}
<body class="preview-page preview-projects">
  <a class="skip-link" href="#main">{esc(ui["skip_link"])}</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="index.html">{esc(prof["name"])}</a>
      <nav class="nav" aria-label="{esc(ui["nav_aria"])}">
        <a href="index.html">{esc(ui["nav_home"])}</a>
        <a href="projetos.html" aria-current="page">{esc(ui["nav_projects"])}</a>
        <a href="index.html#{esc(sids["contact"])}">{esc(ui["nav_contact"])}</a>
        <a href="galeria.html">{esc(ui["nav_gallery"])}</a>
        <a href="recomendacoes.html">{esc(ui["nav_recommendations"])}</a>
      </nav>
      {lang_sw}
    </div>
  </header>

  <main id="main" tabindex="-1">
    <section class="hero wrap">
      <h1>{esc(ui["projects_hero_title"])}</h1>{lead_html}
      <nav class="section-nav noprint" aria-label="{esc(ui["on_this_page_aria"])}">
        <a class="btn ghost" href="#{esc(sids["projects"])}">{esc(titles["projects"])}</a>
        <a class="btn ghost" href="#{esc(sids["publications"])}">{esc(titles["publications"])}</a>
      </nav>
    </section>

    <section id="{esc(sids["projects"])}" class="wrap preview-collection" tabindex="-1">
      <h2 data-icon="folder-code">{esc(titles["projects"])}</h2>
      <details open class="preview-details">
        <summary class="noprint">{esc(ui["projects_toggle"])}</summary>
        <div class="grid">
{project_cards}
        </div>
        <p class="preview-return noprint"><a href="#main">{esc(ui["back_to_top"])}</a></p>
      </details>
    </section>
    <section class="wrap preview-collection">
      <details open class="preview-details">
        <summary class="noprint">{esc(ui["publications_toggle"])}</summary>
        <h2 data-icon="book-open">{esc(titles["publications_research"])}</h2>
        <div id="{esc(sids["publications"])}" class="grid" tabindex="-1">
{pub_cards}
        </div>
        <p class="preview-return noprint"><a href="#main">{esc(ui["back_to_top"])}</a></p>
      </details>
    </section>
  </main>

{footer}

{ats}
</body>
</html>
"""
