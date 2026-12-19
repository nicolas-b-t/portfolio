"""Validação completa de ContentBundle acumulando todas as falhas em ContentErrors."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlsplit

from src.content._certificates import certificate_labels, certificate_records
from src.content._models import (
    Certificate,
    CompetenciaSFIA,
    Contato,
    ContentBundle,
    ContentError,
    ContentErrors,
    Curso,
    DateRange,
    Experiencia,
    Formacao,
    GrupoCompetencia,
    Licenca,
    LocaleConfig,
    PerfilProfissional,
    ProficienciaIdioma,
    Projeto,
    Publicacao,
    Reconhecimento,
    SfiaLevel,
    SkillTag,
    SubgrupoCompetencia,
    TarefaNICE,
    ValidatedSite,
    validate_safe_url,
)


def _check_localized(
    value: Any, active_codes: list[str], path: str, record_id: str, errors: list[ContentError]
) -> bool:
    if isinstance(value, str):
        if not value.strip():
            errors.append(ContentError(path, record_id, "Texto vazio não permitido."))
            return False
        return True
    if isinstance(value, dict):
        ok = True
        for code in active_codes:
            text = value.get(code)
            if not isinstance(text, str) or not text.strip():
                errors.append(ContentError(f"{path}.{code}", record_id, f"Tradução ausente ou vazia para {code}."))
                ok = False
        return ok
    errors.append(ContentError(path, record_id, "Esperado LocalizedText (str ou dict)."))
    return False


def _check_url(
    url: Any, path: str, record_id: str, errors: list[ContentError], *, required: bool = False
) -> str | None:
    if url is None and not required:
        return None
    if not isinstance(url, str) or not validate_safe_url(url):
        errors.append(ContentError(path, record_id, f"URL inválida ou esquema não permitido: {url!r}"))
        return None
    return url


def _parse_certificates(
    profile: dict[str, Any], active_codes: list[str], errors: list[ContentError]
) -> tuple[Certificate, ...]:
    catalog = profile.get("certificados", [])
    if not isinstance(catalog, list):
        errors.append(ContentError("certificados", "<root>", "Esperada uma lista de certificados."))
        return ()
    if not catalog:
        return ()
    records = certificate_records(profile)
    certificates: list[Certificate] = []
    source_dates = {"licencas": "completion_date", "cursos": "completion_date", "reconhecimentos": "year", "idiomas": "date"}
    seen: set[str] = set()
    for index, entry in enumerate(catalog):
        path = f"certificados[{index}]"
        if not isinstance(entry, dict):
            errors.append(ContentError(path, "<root>", "Esperado um registro de certificado."))
            continue
        identifier = entry.get("id")
        if not isinstance(identifier, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", identifier):
            errors.append(ContentError(f"{path}.id", "<root>", "Use letras minúsculas, números e hífens no ID."))
            continue
        previous_errors = len(errors)
        if identifier in seen:
            errors.append(ContentError(f"{path}.id", identifier, "ID de certificado duplicado."))
        seen.add(identifier)

        kind, ref = entry.get("tipo"), entry.get("registro_id")
        record = records.get(kind, {}).get(ref) if isinstance(kind, str) and isinstance(ref, str) else None
        if record is None:
            errors.append(ContentError(f"{path}.registro_id", identifier, "Registro associado não encontrado no tipo informado."))
        else:
            start = entry.get("emissao", record.get(source_dates.get(kind, "")))
            end = entry.get("validade", record.get("expires"))
            if any(value is not None and not isinstance(value, str) for value in (start, end)):
                errors.append(ContentError(path, identifier, "Informe as datas como texto no formato ISO."))
            elif start is not None or end is not None:
                _build_date_range({"start": start if start is not None else end, "end": end}, path, identifier, errors)
            _check_localized(record.get("title"), active_codes, f"{path}.registro_id.title", identifier, errors)

        pdf = entry.get("pdf_url")
        alt = {}
        if pdf is not None:
            local_pdf = f"../media/certificados/{identifier}/certificado.pdf"
            if pdf != local_pdf and not (
                isinstance(pdf, str) and re.fullmatch(r"https://drive\.google\.com/file/d/[a-zA-Z0-9_-]+/view", pdf)
            ):
                errors.append(ContentError(f"{path}.pdf_url", identifier, "Informe o PDF do acervo ou o link de leitura no Google Drive."))
        else:
            alt = entry.get("alt")
            if isinstance(alt, dict):
                _check_localized(alt, active_codes, f"{path}.alt", identifier, errors)
            else:
                errors.append(ContentError(f"{path}.alt", identifier, "Informe texto alternativo nos idiomas ativos."))
            for dimension in ("largura", "altura"):
                value = entry.get(dimension)
                if type(value) is not int or value <= 0:
                    errors.append(ContentError(f"{path}.{dimension}", identifier, "Informe a dimensão positiva da miniatura em pixels."))
        if "emissor" in entry:
            _check_localized(entry["emissor"], active_codes, f"{path}.emissor", identifier, errors)
        verification = entry.get("verificacao_url")
        if verification is not None:
            try:
                parsed = urlsplit(verification) if isinstance(verification, str) else None
                valid = parsed and parsed.scheme == "https" and parsed.hostname and parsed.username is None
            except ValueError:
                valid = False
            if not valid:
                errors.append(ContentError(f"{path}.verificacao_url", identifier, "Informe uma URL HTTPS pública sem credenciais."))

        if record is None or len(errors) != previous_errors:
            continue
        issuer = entry.get("emissor") or record.get("issuer") or record.get("issuer_name")
        if kind == "cursos" and not issuer:
            issuer = ", ".join(provider["name"] for provider in record["providers"])
        certificates.append(Certificate(
            id=identifier,
            kind=kind,
            record_id=ref,
            title=record["title"],
            lang=record.get("lang"),
            issuer=issuer,
            issued=start.strip() if start is not None else None,
            expires=end.strip() if end is not None else None,
            alt=alt,
            width=entry.get("largura", 0),
            height=entry.get("altura", 0),
            pdf_url=pdf,
            verification_url=verification,
        ))
    return tuple(certificates)


def _parse_locales(raw: Any, errors: list[ContentError]) -> list[LocaleConfig]:
    if not isinstance(raw, list) or not raw:
        errors.append(ContentError("locales.json", "<root>", "Manifesto locales.json deve ser lista não vazia."))
        return []
    configs: list[LocaleConfig] = []
    seen_codes: set[str] = set()
    seen_dirs: set[str] = set()
    for idx, item in enumerate(raw):
        try:
            cfg = LocaleConfig(
                code=item.get("code"),
                dir=item.get("dir"),
                label=item.get("label"),
                active=item.get("active"),
                is_base=item.get("is_base"),
            )
        except Exception as exc:
            errors.append(ContentError(f"locales[{idx}]", str(item.get("code", idx)), str(exc)))
            continue
        if cfg.code in seen_codes:
            errors.append(ContentError(f"locales[{idx}].code", cfg.code, f"Código duplicado: {cfg.code}"))
        if cfg.dir in seen_dirs:
            errors.append(ContentError(f"locales[{idx}].dir", cfg.dir, f"Diretório duplicado: {cfg.dir}"))
        seen_codes.add(cfg.code)
        seen_dirs.add(cfg.dir)
        configs.append(cfg)

    actives = [c for c in configs if c.active]
    bases = [c for c in configs if c.is_base]
    if configs and not actives:
        errors.append(ContentError("locales.json", "<root>", "Pelo menos 1 Variante deve estar com active=true."))
    if configs and (len(bases) != 1 or not bases[0].active):
        errors.append(ContentError("locales.json", "<root>", "Exige exatamente 1 Variante com is_base=true e active=true."))
    return configs


def _parse_tags(items: Any, path: str, record_id: str, errors: list[ContentError]) -> tuple[SkillTag, ...]:
    if not isinstance(items, list):
        errors.append(ContentError(path, record_id, "Lista de tags inválida."))
        return ()
    out: list[SkillTag] = []
    for idx, item in enumerate(items):
        txt = item.get("text") if isinstance(item, dict) else None
        if not isinstance(txt, str) or not txt.strip():
            errors.append(ContentError(f"{path}[{idx}]", record_id, "Tag sem texto válido."))
            continue
        out.append(SkillTag(text=txt, lang=item.get("lang"), note=item.get("note")))
    return tuple(out)


def _build_date_range(period: Any, path: str, record_id: str, errors: list[ContentError]) -> DateRange:
    if not isinstance(period, dict) or not isinstance(period.get("start"), str):
        errors.append(ContentError(path, record_id, "Período inválido."))
        return DateRange("2000", "2000")
    try:
        return DateRange(start=period["start"], end=period.get("end"))
    except ValueError as exc:
        errors.append(ContentError(path, record_id, str(exc)))
        return DateRange("2000", "2000")


def _check_home_fields(
    ui: dict[str, Any], panel_doors: Any, code: str, errors: list[ContentError]
) -> None:
    present = ui.get("present_label")
    if not isinstance(present, str) or not present.strip():
        errors.append(ContentError(f"ui/{code}.json.present_label", code, "Esperado texto não vazio."))

    section_ids = ui.get("section_ids")
    if not isinstance(section_ids, dict):
        errors.append(ContentError(f"ui/{code}.json.section_ids", code, "Esperado mapa de seções."))
        return
    if not isinstance(panel_doors, list):
        errors.append(ContentError("panel_doors", code, "Esperada lista de atalhos da página inicial."))
        return
    for index, door in enumerate(panel_doors):
        key = door.get("section_key") if isinstance(door, dict) else None
        section_id = section_ids.get(key) if isinstance(key, str) else None
        if not isinstance(section_id, str) or not section_id.strip():
            errors.append(ContentError(
                f"panel_doors[{index}].section_key",
                code,
                f"Seção {key!r} sem destino válido em ui/{code}.json.section_ids.",
            ))


def parse_site(bundle: ContentBundle) -> ValidatedSite | ContentErrors:
    """Valida todos os arquivos de conteúdo acumulados em ValidatedSite ou ContentErrors."""
    errors: list[ContentError] = []
    locales = _parse_locales(bundle.locales_raw, errors)
    active_codes = [c.code for c in locales if c.active]

    prof = bundle.profile_raw
    ui_texts = dict(bundle.ui_raw)
    for code in active_codes:
        ui = bundle.ui_raw.get(code)
        if not isinstance(ui, dict):
            errors.append(ContentError(f"ui/{code}.json", code, f"Arquivo de UI ausente para Variante ativa {code}."))
        else:
            _check_home_fields(ui, prof.get("panel_doors"), code, errors)
            ui_texts[code] = {**ui, "certificates": certificate_labels(ui, code, errors)}

    skills = bundle.skills_raw
    proj_raw = bundle.projects_raw

    is_sample = prof.get("is_sample")
    if type(is_sample) is not bool:
        errors.append(ContentError("profile.is_sample", "<root>", "Campo is_sample deve ser booleano estrito."))
        is_sample = False
    name = prof.get("name", "")
    if not isinstance(name, str) or not name.strip():
        errors.append(ContentError("profile.name", "<root>", "Nome do perfil ausente."))

    experiencias: list[Experiencia] = []
    for idx, item in enumerate(prof.get("experiencias", [])):
        rid = str(item.get("id", f"exp-{idx}"))
        _check_localized(item.get("role"), active_codes, f"experiencias[{idx}].role", rid, errors)
        _check_localized(item.get("org"), active_codes, f"experiencias[{idx}].org", rid, errors)
        _check_localized(item.get("location"), active_codes, f"experiencias[{idx}].location", rid, errors)
        org_url = _check_url(item.get("org_url"), f"experiencias[{idx}].org_url", rid, errors)
        if "more_link" in item:
            _check_url(item["more_link"].get("href"), f"experiencias[{idx}].more_link.href", rid, errors, required=True)
        for ai, act in enumerate(item.get("activities", [])):
            _check_localized(act, active_codes, f"experiencias[{idx}].activities[{ai}]", rid, errors)
        for si, skill in enumerate(item.get("role_skills", [])):
            _check_localized(skill, active_codes, f"experiencias[{idx}].role_skills[{si}]", rid, errors)
        dr = _build_date_range(item.get("period"), f"experiencias[{idx}].period", rid, errors)
        experiencias.append(Experiencia(rid, item.get("role", ""), item.get("org", ""), org_url, dr, item.get("location", ""), tuple(item.get("activities", ()))))

    formacoes: list[Formacao] = []
    for idx, item in enumerate(prof.get("formacoes", [])):
        rid = str(item.get("id", f"form-{idx}"))
        _check_localized(item.get("institution"), active_codes, f"formacoes[{idx}].institution", rid, errors)
        _check_localized(item.get("degree"), active_codes, f"formacoes[{idx}].degree", rid, errors)
        inst_url = _check_url(item.get("institution_url"), f"formacoes[{idx}].institution_url", rid, errors)
        _check_url(item.get("ppc_url"), f"formacoes[{idx}].ppc_url", rid, errors)
        dr = _build_date_range(item.get("period"), f"formacoes[{idx}].period", rid, errors)
        formacoes.append(Formacao(rid, item.get("institution", ""), inst_url, item.get("degree", ""), dr, bool(item.get("planned", False))))

    cursos: list[Curso] = []
    for idx, item in enumerate(prof.get("cursos", [])):
        rid = str(item.get("id", f"curso-{idx}"))
        _check_localized(item.get("title"), active_codes, f"cursos[{idx}].title", rid, errors)
        for pi, pv in enumerate(item.get("providers", [])):
            _check_url(pv.get("url"), f"cursos[{idx}].providers[{pi}].url", rid, errors)
        hours = item.get("hours")
        if type(hours) is not int or hours <= 0:
            errors.append(ContentError(f"cursos[{idx}].hours", rid, f"Carga horária inválida: {hours!r}"))
            hours = 1
        dr = _build_date_range({"start": item.get("completion_date"), "end": None}, f"cursos[{idx}].completion_date", rid, errors)
        cursos.append(Curso(rid, item.get("title", ""), hours, dr))

    licencas: list[Licenca] = []
    for idx, item in enumerate(prof.get("licencas", [])):
        rid = str(item.get("id", f"lic-{idx}"))
        _check_localized(item.get("title"), active_codes, f"licencas[{idx}].title", rid, errors)
        _check_localized(item.get("issuer"), active_codes, f"licencas[{idx}].issuer", rid, errors)
        licencas.append(Licenca(rid, item.get("title", ""), item.get("issuer", "")))

    projetos: list[Projeto] = []
    for idx, item in enumerate(proj_raw.get("projetos", [])):
        rid = str(item.get("id", f"proj-{idx}"))
        status = item.get("status", "")
        _check_localized(item.get("title"), active_codes, f"projetos[{idx}].title", rid, errors)
        _check_localized(item.get("objective"), active_codes, f"projetos[{idx}].objective", rid, errors)
        _check_localized(item.get("outcome"), active_codes, f"projetos[{idx}].outcome", rid, errors)
        href = _check_url(item.get("href"), f"projetos[{idx}].href", rid, errors, required=True) or "index.html"
        for li, lk in enumerate(item.get("links", [])):
            lref = lk.get("href")
            if isinstance(lref, dict):
                for lc, lv in lref.items():
                    _check_url(lv, f"projetos[{idx}].links[{li}].href.{lc}", rid, errors, required=True)
            else:
                _check_url(lref, f"projetos[{idx}].links[{li}].href", rid, errors, required=True)
        contrib = item.get("contribution")
        if status != "planejado":
            _check_localized(contrib, active_codes, f"projetos[{idx}].contribution", rid, errors)
        try:
            projetos.append(Projeto(rid, status, item.get("title", ""), href, item.get("objective", ""), contrib, item.get("outcome", "")))
        except ValueError as exc:
            errors.append(ContentError(f"projetos[{idx}].status", rid, str(exc)))

    proj_ids = {p.id for p in projetos}
    publicacoes: list[Publicacao] = []
    for idx, item in enumerate(proj_raw.get("publicacoes", [])):
        rid = str(item.get("id", f"pub-{idx}"))
        _check_localized(item.get("title"), active_codes, f"publicacoes[{idx}].title", rid, errors)
        doi = _check_url(item.get("doi_url"), f"publicacoes[{idx}].doi_url", rid, errors)
        pid = item.get("projeto_id")
        if pid is not None and pid not in proj_ids:
            errors.append(ContentError(f"publicacoes[{idx}].projeto_id", rid, f"Projeto referenciado inexistente: {pid}"))
        try:
            publicacoes.append(Publicacao(rid, item.get("status", ""), pid, item.get("title", ""), doi))
        except ValueError as exc:
            errors.append(ContentError(f"publicacoes[{idx}].status", rid, str(exc)))

    grupos: list[GrupoCompetencia] = []
    for gi, grp in enumerate(skills.get("grupos", [])):
        gid = str(grp.get("id", f"grp-{gi}"))
        _check_localized(grp.get("title"), active_codes, f"skills.grupos[{gi}].title", gid, errors)
        subs: list[SubgrupoCompetencia] = []
        for si, sub in enumerate(grp.get("subgrupos", [])):
            sid_val = sub.get("id", f"sub-{gi}-{si}")
            _check_localized(sub.get("title"), active_codes, f"skills.grupos[{gi}].subgrupos[{si}].title", str(sid_val), errors)
            anchors_d: dict[str, tuple[SkillTag, ...]] = {}
            more_d: dict[str, tuple[SkillTag, ...]] = {}
            for code in active_codes:
                a_tags = _parse_tags(sub.get("anchors", {}).get(code, []), f"skills.{gid}.{si}.anchors.{code}", str(sid_val), errors)
                m_tags = _parse_tags(sub.get("more", {}).get(code, []), f"skills.{gid}.{si}.more.{code}", str(sid_val), errors)
                a_texts = {t.text.casefold() for t in a_tags}
                dups = [t.text for t in m_tags if t.text.casefold() in a_texts]
                if dups:
                    errors.append(ContentError(f"skills.{gid}.{si}.more.{code}", str(sid_val), f"Âncoras repetidas em <details>: {', '.join(dups)}"))
                anchors_d[code] = a_tags
                more_d[code] = m_tags
            subs.append(SubgrupoCompetencia(sid_val, sub.get("title", ""), anchors_d, more_d))
        grupos.append(GrupoCompetencia(gid, grp.get("title", ""), tuple(subs)))

    evidence_pool = (
        {e.id for e in experiencias}
        | proj_ids
        | {f.id for f in formacoes}
        | {p.id for p in publicacoes}
        | {c.id for c in cursos}
    )

    sfia_list: list[CompetenciaSFIA] = []
    for idx, item in enumerate(skills.get("sfia", [])):
        code = str(item.get("code", f"sfia-{idx}"))
        _check_localized(item.get("name"), active_codes, f"skills.sfia[{idx}].name", code, errors)
        _check_localized(item.get("evidence"), active_codes, f"skills.sfia[{idx}].evidence", code, errors)
        ev_ids = tuple(item.get("evidence_ids", ()))
        if not ev_ids:
            errors.append(ContentError(f"skills.sfia[{idx}].evidence_ids", code, "Competência SFIA exige ao menos 1 Evidência."))
        for eid in ev_ids:
            if eid not in evidence_pool:
                errors.append(ContentError(f"skills.sfia[{idx}].evidence_ids", code, f"Evidência inexistente: {eid}"))
        try:
            lvl = SfiaLevel(item.get("level"))
            sfia_list.append(CompetenciaSFIA(code, item.get("name", ""), lvl, item.get("evidence", ""), ev_ids))
        except ValueError as exc:
            errors.append(ContentError(f"skills.sfia[{idx}].level", code, str(exc)))

    nice_raw = skills.get("nice", {})
    _check_url(nice_raw.get("source_url"), "skills.nice.source_url", "nice", errors)
    nice_list: list[TarefaNICE] = []
    for idx, item in enumerate(nice_raw.get("tasks", [])):
        code = str(item.get("code", f"nice-{idx}"))
        _check_localized(item.get("title"), active_codes, f"skills.nice.tasks[{idx}].title", code, errors)
        _check_localized(item.get("evidence"), active_codes, f"skills.nice.tasks[{idx}].evidence", code, errors)
        ev_ids = tuple(item.get("evidence_ids", ()))
        if not ev_ids:
            errors.append(ContentError(f"skills.nice.tasks[{idx}].evidence_ids", code, "Tarefa NICE exige ao menos 1 Evidência."))
        for eid in ev_ids:
            if eid not in evidence_pool:
                errors.append(ContentError(f"skills.nice.tasks[{idx}].evidence_ids", code, f"Evidência inexistente: {eid}"))
        nice_list.append(TarefaNICE(code, item.get("title", ""), item.get("evidence", ""), ev_ids))

    idiomas = tuple(ProficienciaIdioma(str(it.get("id", i)), it.get("name", "")) for i, it in enumerate(prof.get("idiomas", [])))
    reconhecimentos = tuple(
        Reconhecimento(str(it.get("id", i)), it.get("title", ""), _build_date_range({"start": str(it.get("year", "2026"))}, f"reconhecimentos[{i}].year", str(it.get("id", i)), errors))
        for i, it in enumerate(prof.get("reconhecimentos", []))
    )
    contatos: list[Contato] = []
    for idx, item in enumerate(prof.get("contatos", [])):
        cid = str(item.get("id", f"contato-{idx}"))
        _check_localized(item.get("label"), active_codes, f"contatos[{idx}].label", cid, errors)
        href = _check_url(item.get("href"), f"contatos[{idx}].href", cid, errors, required=True) or ""
        contatos.append(Contato(cid, item.get("label", ""), href, str(item.get("display", ""))))

    certificates = _parse_certificates(prof, active_codes, errors)
    if errors:
        return ContentErrors(tuple(errors))

    perfil = PerfilProfissional(
        name=name,
        is_sample=is_sample,
        experiencias=tuple(experiencias),
        formacoes=tuple(formacoes),
        cursos=tuple(cursos),
        licencas=tuple(licencas),
        grupos_competencia=tuple(grupos),
        sfia=tuple(sfia_list),
        nice=tuple(nice_list),
        idiomas=idiomas,
        reconhecimentos=reconhecimentos,
        contatos=tuple(contatos),
        projetos=tuple(projetos),
        publicacoes=tuple(publicacoes),
    )
    return ValidatedSite(
        is_sample=is_sample,
        locales=tuple(locales),
        ui_texts=ui_texts,
        profile_raw=prof,
        skills_raw=skills,
        projects_raw=proj_raw,
        perfil=perfil,
        certificates=certificates,
    )
