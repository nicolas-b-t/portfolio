"""Renderização da página principal (index.html) em todas as Variantes ativas."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from src.content import LocaleConfig, ValidatedSite
from src.render._ats import render_dados_curriculo
from src.render._layout import esc, format_date, render_footer, render_head, render_lang_cert, render_lang_switch, render_skill_tag, tr


def _render_overview(site: ValidatedSite, locale: LocaleConfig, ui: dict[str, Any]) -> str:
    code = locale.code
    prof = site.profile_raw
    proj = site.projects_raw
    sids = ui["section_ids"]

    dl_items = "\n".join(
        f'                <li><a{" class=\"profile-download\"" if f.get("primary") else ""} href="{esc(f["href"])}" download="{esc(f["filename"])}">{esc(f["label"])}</a></li>'
        for f in prof["downloads"]["files"][code]
    )
    ai_ps = "\n          ".join(f"<p>{esc(tr(p, code))}</p>" for p in prof["ai_notice"]["paragraphs"])
    doors = "\n".join(
        f'          <li><a class="panel-door" data-icon="{esc(d["icon"])}" href="#{esc(sids[d["section_key"]])}">'
        f'<span class="panel-door-title">{esc(tr(d["title"], code))}</span>'
        f'<span class="panel-door-note">{esc(tr(d["note"], code))}</span></a></li>'
        for d in prof["panel_doors"]
    )
    chips = "\n".join(
        f'          <li><a data-icon="{esc(c["icon"])}" href="#{esc(tr(c["anchor"], code))}">{esc(tr(c["label"], code))}</a></li>'
        for c in prof["panel_chips"]
    )
    featured = "\n".join(
        f'          <article class="card"><h3 data-icon="{esc(f["icon"])}"><a href="{esc(tr(f["href"], code))}">{esc(tr(f["title"], code))}</a></h3>'
        f'<p class="meta">{esc(tr(f["meta"], code))}</p>'
        f'<p>{esc(tr(f["summary"], code))}</p></article>'
        for f in proj["featured"]
    )
    name_span_id = "painel-nome" if code == "pt-BR" else "panel-name"
    ai_heading_id = "aviso-uso-ia" if code == "pt-BR" else "ai-use-notice"
    chips_label_id = "painel-competencias" if code == "pt-BR" else "panel-skills"
    cur = prof["currently"]

    return f"""    <section id="{esc(sids["overview"])}" class="hero panel wrap profile-overview-panel" aria-labelledby="profile-name" tabindex="-1">
      <div class="panel-main">
        <div class="profile-opening">
          <div>
            <p class="kicker">{esc(tr(prof["kicker"], code))}</p>
            <h1 id="profile-name"><span id="{name_span_id}">{esc(prof["name"])}</span></h1>
            <p class="lead">{esc(tr(prof["lead"], code))}</p>
            <p class="panel-now"><strong>{esc("Atualmente:" if code == "pt-BR" else "Currently:")}</strong> {esc(tr(cur["text"], code))} <time datetime="{esc(cur["start"])}">{format_date(cur["start"], code, spell_day=True)}</time>.</p>
            <div class="hero-actions profile-opening-actions">
              <a class="btn ghost" href="{esc(prof["downloads"]["network_href"])}">{esc(tr(prof["downloads"]["network_label"], code))}</a>
              <details class="cv-download">
                <summary class="btn">{esc(tr(prof["downloads"]["summary_label"], code))}</summary>
                <ul class="cv-download-options">
{dl_items}
                </ul>
              </details>
            </div>
          </div>
          <nav class="panel-nav" aria-label="{esc(ui["panel_shortcuts_aria"])}">
            <ul class="panel-doors" role="list">
{doors}
            </ul>
            <p class="panel-label" id="{chips_label_id}">{esc(tr(prof["panel_chips_title"], code))}</p>
            <ul class="panel-chips" role="list" aria-labelledby="{chips_label_id}">
{chips}
            </ul>
          </nav>
          <aside class="card profile-ai-notice" aria-labelledby="{ai_heading_id}">
            <h2 id="{ai_heading_id}">{esc(tr(prof["ai_notice"]["title"], code))}</h2>
            {ai_ps}
            <blockquote>{esc(tr(prof["ai_notice"]["quote"], code))}</blockquote>
          </aside>
        </div>
        <div class="panel-projects">
          <h2 data-icon="folder-code">{esc(ui["projects_featured_title"])}</h2>
          <div class="grid">
{featured}
          </div>
          <p class="panel-more"><a class="btn ghost" href="projetos.html"><span>{esc(ui["projects_all_link"])}</span><span aria-hidden="true">→</span></a></p>
        </div>
      </div>
    </section>"""


def _render_exp_card(exp: dict[str, Any], code: str, ui: dict[str, Any]) -> str:
    role = tr(exp["role"], code)
    org_text = esc(tr(exp["org"], code))
    org_html = f'<a href="{esc(exp["org_url"])}">{org_text}</a>' if exp.get("org_url") else org_text
    p = exp["period"]
    end_html = f'<time datetime="{esc(p["end"])}">{format_date(p["end"], code)}</time>' if p.get("end") else esc(ui["present_label"])
    acts = "".join(f"<p>{esc(tr(a, code))}</p>" for a in exp["activities"])
    role_skills = exp.get("role_skills", [])
    skills_html = ""
    if role_skills:
        items = "".join(f"<li>{esc(tr(skill, code))}</li>" for skill in role_skills)
        skills_html = (
            f'<h4 class="skill-subheading">{esc(ui["role_skills_label"])}</h4>'
            f'<ul class="skill-list" role="list">{items}</ul>'
        )
    more_html = (
        f'<p class="profile-more"><a href="{esc(exp["more_link"]["href"])}">{esc(tr(exp["more_link"]["label"], code))}<span aria-hidden="true"> →</span></a></p>'
        if exp.get("more_link")
        else ""
    )
    return (
        f'<li class="card" id="{esc(exp["id"])}" tabindex="-1"><h3>{esc(role)}</h3>'
        f'<p class="profile-affiliation">{org_html}</p>'
        f'<p class="profile-muted"><time datetime="{esc(p["start"])}">{format_date(p["start"], code, spell_day=True)}</time> – {end_html}<br>{esc(tr(exp["location"], code))}</p>'
        f'<details class="profile-activities"><summary aria-label="{esc(ui["view_activities_aria_prefix"] + role)}">{esc(ui["view_activities"])}</summary>'
        f'{acts}{skills_html}{more_html}</details></li>'
    )


def _render_experience_and_education(site: ValidatedSite, locale: LocaleConfig, ui: dict[str, Any]) -> str:
    code = locale.code
    prof = site.profile_raw
    sids = ui["section_ids"]
    titles = ui["section_titles"]

    exps = prof["experiencias"]
    top_exps = "\n          ".join(_render_exp_card(e, code, ui) for e in exps[:2])
    rest_html = ""
    if len(exps) > 2:
        rest_exps = "\n            ".join(_render_exp_card(e, code, ui) for e in exps[2:])
        rest_html = f"""
        <details class="profile-expand-list">
          <summary>{esc(ui["show_all_experiences"])}</summary>
          <ol class="profile-rows profile-experience" role="list" start="3">
            {rest_exps}
          </ol>
        </details>"""

    form_cards = []
    for f in prof["formacoes"]:
        inst = esc(tr(f["institution"], code))
        inst_html = f'<a href="{esc(f["institution_url"])}">{inst}</a>' if f.get("institution_url") else inst
        ppc = f'<p class="meta"><a href="{esc(f["ppc_url"])}">{esc(tr(f["ppc_label"], code))}</a></p>' if f.get("ppc_url") else ""
        groups = "".join(
            f'<h4 class="skill-subheading">{esc(tr(g["group"], code))}</h4><ul class="skill-list" role="list">'
            + "".join(f"<li>{esc(tr(it, code))}</li>" for it in g["items"])
            + "</ul>"
            for g in f["contents"]
        )
        p = f["period"]
        form_cards.append(
            f'<article class="card"><h3>{inst_html}</h3>'
            f'<p class="profile-affiliation">{esc(tr(f["degree"], code))}</p>'
            f'<p class="profile-muted">{esc(ui["education_start_label"])}: <time datetime="{esc(p["start"])}">{format_date(p["start"], code)}</time> · {esc(ui["education_expected_label"])}: <time datetime="{esc(p["end"])}">{format_date(p["end"], code)}</time></p>'
            f'<details class="profile-disclosure" id="grad-contents-title"><summary><h3>{esc(tr(f["contents_title"], code))}</h3></summary>{ppc}{groups}</details></article>'
        )

    return f"""      <section class="profile-panel" id="{esc(sids["experience"])}" tabindex="-1">
        <h2 data-icon="briefcase">{esc(titles["experience"])}</h2>
        <ol class="profile-rows profile-experience" role="list">
          {top_exps}
        </ol>{rest_html}
      </section>
      <section class="profile-panel" id="{esc(sids["education"])}" tabindex="-1">
        <h2 data-icon="graduation-cap">{esc(titles["education"])}</h2>
        {"".join(form_cards)}
      </section>"""


def _render_skills(site: ValidatedSite, locale: LocaleConfig, ui: dict[str, Any]) -> str:
    code = locale.code
    skills = site.skills_raw
    sids = ui["section_ids"]
    titles = ui["section_titles"]

    cats = []
    for grp in skills["grupos"]:
        subs = []
        for sub in grp["subgrupos"]:
            sub_title = tr(sub["title"], code)
            sid = tr(sub["id"], code)
            id_attr = f' id="{esc(sid)}"' if sid and not sid.startswith("sub-") else ""
            anchors = sub["anchors"][code]
            more = sub["more"][code]
            a_cls = "skill-list skill-anchors" if more else "skill-list"
            a_lis = "".join(render_skill_tag(t) for t in anchors)
            more_html = ""
            if more:
                m_lis = "".join(render_skill_tag(t) for t in more)
                more_html = f'<details class="skill-group"><summary class="skill-more" aria-label="{esc(ui["more_skills_aria_prefix"] + sub_title)}">{esc(ui["more_skills_label"])}</summary><ul class="skill-list" role="list">{m_lis}</ul></details>'
            subs.append(f'<h4 class="skill-subheading"{id_attr}>{esc(sub_title)}</h4><ul class="{a_cls}" role="list">{a_lis}</ul>{more_html}')
        cats.append(f'<details class="card profile-disclosure profile-skill-category" id="{esc(grp["id"])}"><summary><h3 data-icon="{esc(grp["icon"])}">{esc(tr(grp["title"], code))}</h3></summary>{"".join(subs)}</details>')

    sfia_items = "".join(
        f'<li class="sfia-item"><p class="sfia-skill"><span class="sfia-code">{esc(s["code"])}</span> {esc(tr(s["name"], code))}</p>'
        f'<p class="sfia-level">{esc(ui["sfia_level_prefix"])} {s["level"]} · {esc(ui["sfia_responsibilities"][str(s["level"])])}</p>'
        f'<p class="sfia-evidence">{esc(tr(s["evidence"], code))}</p></li>'
        for s in skills["sfia"]
    )
    nice = skills["nice"]
    nice_items = "".join(
        f'<li class="sfia-item"><p class="sfia-skill"><span class="sfia-code">{esc(n["code"])}</span> {esc(tr(n["title"], code))}</p>'
        f'<p class="sfia-evidence">{esc(tr(n["evidence"], code))}</p></li>'
        for n in nice["tasks"]
    )
    h2_inner = f'<span id="habilidades">{esc(titles["skills"])}</span>' if code == "pt-BR" else esc(titles["skills"])
    return f"""      <section class="profile-panel" id="{esc(sids["skills"])}" tabindex="-1">
        <h2 data-icon="sliders-horizontal">{h2_inner}</h2>
        <div class="profile-card-grid">
          {"".join(cats)}
        </div>
        <h3 class="profile-subsection" id="referenciais">{esc(titles["skills_frameworks"])}</h3>
        <details class="card profile-disclosure sfia-profile">
          <summary><h4 id="sfia-title">{esc(titles["sfia_title"])}</h4></summary>
          <div class="sfia-profile-body"><p>{esc(ui["sfia_self_eval"])}</p><ul class="sfia-list" role="list">{sfia_items}</ul></div>
        </details>
        <details class="card profile-disclosure nice-profile" id="nice">
          <summary><h4 id="nice-title">{esc(titles["nice_title"])}</h4></summary>
          <p>{esc(tr(nice["role_summary"], code))}</p>
          <ul class="sfia-list" role="list">{nice_items}</ul>
          <p class="sfia-note"><a href="#{esc(sids["experience"])}">{esc(titles["experience"])}</a> · <a href="{esc(nice["source_url"])}" hreflang="en">{esc(nice["source_label"])}</a>.</p>
        </details>
      </section>"""


def _render_courses_licenses_bottom(site: ValidatedSite, locale: LocaleConfig, ui: dict[str, Any]) -> str:
    code = locale.code
    prof = site.profile_raw
    proj = site.projects_raw
    sids = ui["section_ids"]
    titles = ui["section_titles"]

    certificates = site.certificates
    labels = ui["certificates"]
    evidence_by_record: dict[tuple[str, str], list[str]] = defaultdict(list)
    for entry in certificates:
        evidence_by_record[entry.kind, entry.record_id].append(entry.id)

    def evidence(kind: str, item: dict[str, Any]) -> str:
        links = evidence_by_record.get((kind, item.get("id")), [])
        return "".join(
            f'<p class="profile-more noprint"><a href="certificados.html#cert-{esc(identifier)}">'
            f'{esc(labels["evidence"] if len(links) == 1 else labels["evidence"] + " " + str(i))}'
            f'<span class="visually-hidden"> · {esc(tr(item["title"], code))}</span></a></p>'
            for i, identifier in enumerate(links, 1)
        )

    catalog_link = (
        f'\n        <p class="profile-more noprint"><a href="certificados.html">{esc(labels["title"])}</a></p>'
        if certificates else ""
    )

    def _course_li(c: dict[str, Any]) -> str:
        t_lang = f' lang="{esc(c["lang"])}"' if c.get("lang") else ""
        joiner = ", em colaboração com " if code == "pt-BR" else ", in collaboration with "
        provs = joiner.join(
            f'<a href="{esc(p["url"])}">{esc(p["name"])}</a>' if p.get("url") else esc(p["name"])
            for p in c["providers"]
        )
        return (
            f'<li class="card"><h3{t_lang}>{esc(tr(c["title"], code))}</h3>'
            f'<p class="profile-affiliation">{provs}</p>'
            f'<p class="profile-muted">{c["hours"]} h · {esc(ui["course_completion_label"])}: <time datetime="{esc(c["completion_date"])}">{format_date(c["completion_date"], code)}</time></p>{evidence("cursos", c)}</li>'
        )

    cursos = prof["cursos"]
    top_courses = "".join(_course_li(c) for c in cursos[:2])
    rest_courses = (
        f'<details class="profile-expand-list"><summary>{esc(ui["show_all_courses"])}</summary>'
        f'<ul class="profile-rows profile-card-grid" role="list">{"".join(_course_li(c) for c in cursos[2:])}</ul></details>'
        if len(cursos) > 2
        else ""
    )

    training = prof.get("treinamento_galeria")
    training_card = (
        f'<div class="card"><h3>{esc(tr(training["titulo"], code))}</h3>'
        f'<p><a href="{esc(training["link"])}">{esc(tr(training["rotulo"], code))}</a></p></div>'
        if training else ""
    )
    if not prof.get("licencas"):
        lic_cards = f'<div class="card"><p class="profile-muted">{esc(ui["licenses_empty"])}</p></div>'
    else:
        lic_cards = "".join(
            f'<div class="card"><h3>{esc(tr(lc["title"], code))}</h3><p class="profile-affiliation">{esc(tr(lc["issuer"], code))}</p>'
            + (f'<p class="profile-muted">{esc(str(lc["hours"]))} h · '
               f'<time datetime="{esc(lc["completion_date"])}">{format_date(lc["completion_date"], code, spell_day=True)}</time></p>'
               if lc.get("hours") and lc.get("completion_date") else "")
            + f'{evidence("licencas", lc)}</div>'
            for lc in prof["licencas"]
        )

    dp = prof["development_principles"]
    cat_cards = "".join(
        '<article class="card"'
        + (f' id="{esc(tr(c["id"], code))}" tabindex="-1"' if c.get("id") else "")
        + f'><h3 data-icon="{esc(c["icon"])}">{esc(tr(c["title"], code))}</h3>'
        f'<p class="profile-more"><a href="{esc(tr(c["href"], code))}">{esc(tr(c["link_label"], code))}</a></p></article>'
        for c in proj["home_categories"]
    )
    pub_cards = "".join(
        f'<article class="card"><p class="profile-muted">{esc(tr(p["meta"], code))} · <time datetime="{esc(p["year"])}">{esc(p["year"])}</time> · {esc(tr(p["role"], code))}</p>'
        f'<h3 id="{esc(p["id"])}" tabindex="-1">{esc(tr(p["title"], code))}</h3>'
        f'<p><cite>{esc(p["venue_title"])}</cite>. {esc(tr(p["citation_suffix"], code))}</p>'
        f'<p>{esc(tr(p["summary"], code))}</p>'
        + (f'<p><a href="{esc(p["doi_url"])}">{esc(tr(p["doi_label"], code))}</a></p>' if p.get("doi_url") else "")
        + f'<p class="profile-more"><a href="projetos.html#{esc(sids["publications"])}">{esc(tr(p["index_link_label"], code))}<span aria-hidden="true"> →</span></a></p></article>'
        for p in proj["publicacoes"]
    )
    hon_cards = "".join(
        f'<article class="card"><h3>{esc(tr(r["title"], code))}</h3>'
        f'<p class="profile-muted"><time datetime="{esc(r["year"])}">{esc(r["year"])}</time> · {esc(tr(r["note"], code))}</p>'
        + (f'<p class="profile-more"><a href="{esc(tr(r["link_href"], code))}">{esc(tr(r["link_label"], code))}<span aria-hidden="true"> →</span></a></p>' if r.get("link_href") else "")
        + evidence("reconhecimentos", r)
        + "</article>"
        for r in prof["reconhecimentos"]
    )
    lang_cards = "".join(
        f'<li class="card"><h3>{esc(tr(lg["name"], code))}</h3>'
        + (f'<ul>{"".join(f"<li>{esc(tr(d, code))}</li>" for d in lg["details"])}</ul>' if lg.get("details") else "")
        + "</li>"
        for lg in prof["idiomas"]
    )
    cert_cards = "".join(
        render_lang_cert(cert, code, evidence("idiomas", cert))
        for lg in prof["idiomas"]
        for cert in lg.get("certificacoes", [])
    )
    rec_links = "".join(f'<li class="card"><a data-icon="{esc(it["icon"])}" href="{esc(it["href"])}">{esc(tr(it["label"], code))}</a></li>' for it in prof["interesses"])
    contacts = "".join(
        f'<li class="card"><h3 data-icon="{esc(c["icon"])}">{esc(tr(c["label"], code))}</h3><a class="profile-contact-address" href="{esc(c["href"])}">{esc(c["display"])}</a></li>'
        for c in prof["contatos"]
    )

    return f"""      <section class="profile-panel" id="{esc(sids["courses"])}" tabindex="-1">
        <h2 data-icon="list-checks">{esc(titles["courses"])}</h2>
        <ul class="profile-rows profile-card-grid" role="list">{top_courses}</ul>
        {rest_courses}
      </section>
      <section class="profile-panel" id="{esc(sids["licenses"])}" tabindex="-1">
        <h2 data-icon="award">{esc(titles["licenses"])}</h2>
        {lic_cards}{training_card}{catalog_link}
      </section>
      <section class="profile-panel" id="{esc(sids["projects"])}" tabindex="-1">
        <h2 data-icon="folder-code">{esc(titles["projects"])}</h2>
        <div class="profile-card-grid">
          <details class="card profile-disclosure profile-project-principles">
            <summary><h3>{esc(tr(dp["title"], code))}</h3></summary>
            <p id="{esc(tr(dp["anchor_id"], code))}">{esc(tr(dp["text"], code))}</p>
          </details>
          {cat_cards}
        </div>
        <p class="profile-more"><a href="projetos.html">{esc(ui["projects_all_link"])}<span aria-hidden="true"> →</span></a></p>
      </section>
      <section class="profile-panel" id="{esc(sids["publications"])}" tabindex="-1">
        <h2 data-icon="book-open">{esc(titles["publications"])}</h2>
        {pub_cards}
      </section>
      <section class="profile-panel" id="{esc(sids["honors"])}" tabindex="-1">
        <h2 data-icon="award">{esc(titles["honors"])}</h2>
        {hon_cards}
      </section>
      <section class="profile-panel" id="{esc(sids["languages"])}" tabindex="-1">
        <h2 data-icon="languages">{esc(titles["languages"])}</h2>
        <ul class="profile-rows profile-card-grid profile-language-grid" role="list">{lang_cards}</ul>
        <h3 class="profile-subsection" id="notas-de-provas" data-icon="award">{esc(titles["language_certs"])}</h3>
        <ul class="profile-rows profile-card-grid" role="list">{cert_cards}</ul>
      </section>
      <section class="profile-panel" id="{esc(sids["interests"])}" tabindex="-1">
        <h2 data-icon="megaphone">{esc(titles["interests"])}</h2>
        <ul class="profile-links profile-card-grid" role="list">{rec_links}</ul>
      </section>
      <section class="profile-panel" id="{esc(sids["contact"])}" tabindex="-1">
        <h2 data-icon="at-sign">{esc(titles["contact"])}</h2>
        <ul class="profile-links profile-card-grid" role="list">{contacts}</ul>
      </section>"""


def render_index_page(site: ValidatedSite, locale: LocaleConfig) -> str:
    """Renderiza documento HTML5 completo para index.html da Variante."""
    code = locale.code
    ui = site.ui_texts[code]
    prof = site.profile_raw
    active_locales = [loc for loc in site.locales if loc.active]
    sids = ui["section_ids"]
    slabels = ui["shortcuts_labels"]

    html_cls = f' class="{esc(ui["html_class"])}"' if ui.get("html_class") else ""
    head = render_head(
        title=f'{prof["name"]} — {ui["index_title_suffix"]}',
        description=tr(prof["meta_description"]["index"], code),
        page_name="index.html",
        xdefault_href=ui["index_xdefault"],
        css_version=ui["css_version_index"],
        locale=locale,
        active_locales=active_locales,
    )
    lang_sw = render_lang_switch(locale, active_locales, "index.html", ui)
    shortcuts = "\n      ".join(
        f'<a href="#{esc(sids[k])}">{esc(slabels[k])}</a>'
        for k in ("experience", "education", "skills", "courses", "licenses", "projects", "publications", "honors", "languages", "interests", "contact")
    )
    footer = render_footer(site, locale, ui, links_key="footer_index_links", include_tools=True)
    ats = render_dados_curriculo(site, locale, ui)

    return "\n".join(
        [
            "<!DOCTYPE html>",
            f'<html lang="{esc(code)}"{html_cls}>',
            head,
            '<body class="style-lab preview-page preview-home profile-preview profile-home">',
            f'  <a class="skip-link" href="#main">{esc(ui["skip_link"])}</a>',
            '  <header class="site-header profile-header">',
            '    <div class="wrap header-inner">',
            f'      <a class="brand" href="index.html">{esc(prof["name"])}</a>',
            f"      {lang_sw}",
            "    </div>",
            "  </header>",
            f'  <nav class="section-shortcuts section-shortcuts-wrap section-shortcuts-scroll" aria-label="{esc(ui["quick_access_aria"])}">',
            '    <div class="section-shortcuts-track">',
            f"      {shortcuts}",
            "    </div>",
            f'    <p class="section-shortcuts-hint">{esc(ui["shortcut_scroll_hint"])}</p>',
            "  </nav>",
            '  <main id="main" tabindex="-1">',
            _render_overview(site, locale, ui),
            '    <div class="profile-sections profile-frame">',
            _render_experience_and_education(site, locale, ui),
            _render_skills(site, locale, ui),
            _render_courses_licenses_bottom(site, locale, ui),
            "    </div>",
            "  </main>",
            footer,
            ats,
            "</body>",
            "</html>",
            "",
        ]
    )
