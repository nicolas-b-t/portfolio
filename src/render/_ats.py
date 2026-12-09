"""Renderização das seções estruturadas ocultas para leitores automáticos (ATS)."""

from __future__ import annotations

from typing import Any

from src.content import LocaleConfig, ValidatedSite
from src.render._layout import esc, format_date, render_skill_tag, tr


def render_dados_curriculo(site: ValidatedSite, locale: LocaleConfig, ui: dict[str, Any]) -> str:
    """Renderiza #dados-curriculo espelhando integralmente os dados públicos."""
    code = locale.code
    prof = site.profile_raw
    skills = site.skills_raw
    proj = site.projects_raw
    lbl = ui["ats_labels"]
    titles = ui["section_titles"]

    intro = "\n      ".join(f"<p>{esc(line)}</p>" for line in ui["ats_intro"])
    contacts = "\n        ".join(
        f'<li><a href="{esc(c["href"])}">{esc(tr(c["label"], code))} — {esc(c["display"])}</a>'
        + ("" if c["href"].startswith("mailto:") else f' — {esc(c["href"])}')
        + "</li>"
        for c in prof["contatos"]
    )

    skill_blocks = []
    for grp in skills["grupos"]:
        subs_html = []
        for sub in grp["subgrupos"]:
            merged = sub["anchors"][code] + sub["more"][code] + sub.get("ats_aliases", {}).get(code, [])
            lis = "\n          ".join(render_skill_tag(tag) for tag in merged)
            subs_html.append(f'        <h5 class="skill-subheading">{esc(tr(sub["title"], code))}</h5>\n        <ul class="skill-list">\n          {lis}\n        </ul>')
        skill_blocks.append(
            f'      <div class="skill-category">\n        <h4>{esc(tr(grp["title"], code))}</h4>\n'
            + "\n".join(subs_html)
            + "\n      </div>"
        )

    sfia_items = "\n          ".join(
        f'<li>{esc(s["code"])} — {esc(tr(s["name"], code))} ({esc(ui["sfia_level_prefix"])} {s["level"]} · {esc(ui["sfia_responsibilities"][str(s["level"])])}): {esc(tr(s["evidence"], code))}</li>'
        for s in skills["sfia"]
    )
    nice_items = "\n          ".join(
        f'<li>{esc(n["code"])} — {esc(tr(n["title"], code))}: {esc(tr(n["evidence"], code))}</li>'
        for n in skills["nice"]["tasks"]
    )
    exp_items = "\n        ".join(
        f'<li><h4>{esc(tr(e["role"], code))} — {esc(tr(e["org"], code))}</h4>'
        f'<p>{format_date(e["period"]["start"], code, spell_day=True)} – {format_date(e["period"]["end"], code) if e["period"].get("end") else esc(ui["present_label"])} · {esc(tr(e["location"], code))}</p>'
        + "".join(f"<p>{esc(tr(a, code))}</p>" for a in e["activities"])
        + (
            f'<h5>{esc(ui["role_skills_label"])}</h5><ul>'
            + "".join(f"<li>{esc(tr(skill, code))}</li>" for skill in e["role_skills"])
            + "</ul>"
            if e.get("role_skills")
            else ""
        )
        + "</li>"
        for e in prof["experiencias"]
    )

    form_blocks = []
    for f in prof["formacoes"]:
        groups_html = "".join(
            f'<h5>{esc(tr(g["group"], code))}</h5><ul>'
            + "".join(f"<li>{esc(tr(it, code))}</li>" for it in g["items"])
            + "</ul>"
            for g in f["contents"]
        )
        form_blocks.append(
            f'<article><h4>{esc(tr(f["institution"], code))}</h4>'
            f'<p>{esc(tr(f["degree"], code))} ({format_date(f["period"]["start"], code)} – {format_date(f["period"]["end"], code)})</p>'
            f'{groups_html}</article>'
        )

    cur_items = "\n        ".join(
        f'<li>{esc(tr(c["title"], code))} — {" / ".join(esc(p["name"]) for p in c["providers"])} ({c["hours"]} h · {format_date(c["completion_date"], code)})</li>'
        for c in prof["cursos"]
    )
    lic_html = (
        f'<p>{esc(ui["licenses_empty"])}</p>'
        if not prof.get("licencas")
        else "<ul>" + "".join(f'<li>{esc(tr(lc["title"], code))} — {esc(tr(lc["issuer"], code))}</li>' for lc in prof["licencas"]) + "</ul>"
    )
    proj_items = "\n        ".join(
        f'<li><h4>{esc(tr(p["title"], code))}</h4>'
        f'<p>{esc(ui["project_labels"]["objective"])}: {esc(tr(p["objective"], code))}</p>'
        f'<p>{esc(ui["project_labels"]["contribution"])}: {esc(tr(p["contribution"], code))}</p>'
        f'<p>{esc(ui["project_labels"]["outcome"])}: {esc(tr(p["outcome"], code))}</p></li>'
        for p in proj["projetos"]
    )
    pub_items = "\n        ".join(
        f'<li><h4>{esc(tr(pub["title"], code))}</h4><p>{esc(pub["venue_title"])} · {esc(tr(pub["citation_suffix"], code))}</p><p>{esc(tr(pub["summary"], code))}</p></li>'
        for pub in proj["publicacoes"]
    )
    lang_items = "\n        ".join(
        f'<li>{esc(tr(lg["name"], code))}'
        + (f' ({", ".join(esc(tr(d, code)) for d in lg["details"])})' if lg.get("details") else "")
        + "".join(
            f' · {esc(cert["title"])}{esc(tr(cert["title_suffix"], code))} ({esc(cert["score_breakdown"])})'
            for cert in lg.get("certificacoes", [])
        )
        + "</li>"
        for lg in prof["idiomas"]
    )

    return f"""  <section id="dados-curriculo" hidden="">
    <h2>{esc(prof["name"])}</h2>
    <div class="instrucoes-lista-tags">
      {intro}
    </div>
    <p>{esc(tr(prof["ats_summary"], code))}</p>
    <section>
      <h3>{esc(lbl["contact"])}</h3>
      <ul class="contact-list">
        {contacts}
      </ul>
    </section>
    <section>
      <h3>{esc(lbl["summary"])}</h3>
      <p>{esc(tr(prof["ats_summary"], code))}</p>
    </section>
    <section>
      <h3>{esc(lbl["principles"])}</h3>
      <p>{esc(tr(prof["development_principles"]["text"], code))}</p>
    </section>
    <section>
      <h3>{esc(lbl["skills"])}</h3>
{chr(10).join(skill_blocks)}
      <div class="skill-category">
        <h4>{esc(titles["sfia_title"])}</h4>
        <ul class="skill-list">
          {sfia_items}
        </ul>
      </div>
      <div class="skill-category">
        <h4>{esc(titles["nice_title"])}</h4>
        <ul class="skill-list">
          {nice_items}
        </ul>
      </div>
    </section>
    <section>
      <h3>{esc(lbl["experience"])}</h3>
      <ol>
        {exp_items}
      </ol>
    </section>
    <section>
      <h3>{esc(lbl["education"])}</h3>
      {"".join(form_blocks)}
    </section>
    <section>
      <h3>{esc(lbl["courses"])}</h3>
      <ul>
        {cur_items}
      </ul>
    </section>
    <section>
      <h3>{esc(lbl["licenses"])}</h3>
      {lic_html}
    </section>
    <section>
      <h3>{esc(lbl["projects"])}</h3>
      <ul>
        {proj_items}
      </ul>
    </section>
    <section>
      <h3>{esc(lbl["publications"])}</h3>
      <ul>
        {pub_items}
      </ul>
    </section>
    <section>
      <h3>{esc(lbl["languages"])}</h3>
      <ul>
        {lang_items}
      </ul>
    </section>
  </section>"""


def render_dados_projetos(site: ValidatedSite, locale: LocaleConfig, ui: dict[str, Any]) -> str:
    """Renderiza #dados-projetos espelhando projetos e publicações."""
    code = locale.code
    prof = site.profile_raw
    proj = site.projects_raw
    lbl = ui["ats_labels"]
    plbl = ui["project_labels"]

    cards = []
    for p in proj["projetos"]:
        grp_blocks = []
        for grp in p["groups"]:
            lis = "\n            ".join(render_skill_tag(tag) for tag in grp["items"][code])
            grp_blocks.append(f'          <h5 class="skill-subheading">{esc(tr(grp["title"], code))}</h5>\n          <ul class="skill-list">\n            {lis}\n          </ul>')
        contrib_html = f'\n            <dt>{esc(plbl["contribution"])}</dt>\n            <dd>{esc(tr(p["contribution"], code))}</dd>' if p.get("contribution") else ""
        cards.append(
            f"""        <article class="card">
          <p class="meta">{esc(tr(p["meta"], code))}</p>
          <h4><a href="{esc(p["href"])}">{esc(tr(p["title"], code))}</a></h4>
          <dl class="project-summary">
            <dt>{esc(plbl["objective"])}</dt>
            <dd>{esc(tr(p["objective"], code))}</dd>{contrib_html}
            <dt>{esc(plbl["outcome"])}</dt>
            <dd>{esc(tr(p["outcome"], code))}</dd>
          </dl>
{chr(10).join(grp_blocks)}
        </article>"""
        )

    pubs = "\n        ".join(
        f'<article class="card"><h4>{esc(tr(pub["title"], code))}</h4>'
        f'<p>{esc(pub["venue_title"])} · {esc(tr(pub["citation_suffix"], code))}</p>'
        f'<p>{esc(tr(pub["summary"], code))}</p>'
        + (f'<p><a href="{esc(pub["doi_url"])}">{esc(tr(pub["doi_label"], code))}</a></p>' if pub.get("doi_url") else "")
        + "</article>"
        for pub in proj["publicacoes"]
    )
    return f"""  <section id="dados-projetos" hidden="">
    <h2>{esc(lbl["projects_heading_prefix"])}{esc(prof["name"])}</h2>
    <section>
      <h3>{esc(lbl["projects"])}</h3>
      <div class="grid">
{chr(10).join(cards)}
      </div>
    </section>
    <section>
      <h3>{esc(lbl["publications"])}</h3>
      <div class="grid">
        {pubs}
      </div>
    </section>
  </section>"""
