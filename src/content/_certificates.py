"""Referências do perfil e rótulos padrão do acervo de certificados."""

from typing import Any

from src.content._models import ContentError

CERTIFICATE_GROUPS = ("licencas", "cursos", "reconhecimentos", "idiomas")


def certificate_records(profile: dict[str, Any]) -> dict[str, dict[str, dict[str, Any]]]:
    return {
        "licencas": {item["id"]: item for item in profile.get("licencas", []) if "id" in item},
        "cursos": {item["id"]: item for item in profile.get("cursos", []) if "id" in item},
        "reconhecimentos": {item["id"]: item for item in profile.get("reconhecimentos", []) if "id" in item},
        "idiomas": {
            item["id"]: item
            for language in profile.get("idiomas", [])
            for item in language.get("certificacoes", [])
            if "id" in item
        },
    }


_DEFAULT_LABELS = {
    "pt-BR": {
        "title": "Acervo de certificados",
        "description": "Consulte os comprovantes disponíveis de cursos, normas regulamentadoras, "
        "reconhecimentos e idiomas.",
        "empty": "Ainda não há imagens de certificados neste acervo.",
        "evidence": "Ver certificado",
        "open_pdf": "Abrir certificado (PDF)",
        "open_image": "Abrir imagem ampliada",
        "verify": "Consultar verificação oficial",
        "valid_until": "Válido até",
        "groups": {
            "licencas": "NRs e licenças",
            "cursos": "Cursos",
            "reconhecimentos": "Reconhecimentos",
            "idiomas": "Idiomas",
        },
    },
    "en-US": {
        "title": "Certificate archive",
        "description": "Browse available evidence for courses, regulatory training, awards, and language qualifications.",
        "empty": "There are no certificate images in this archive yet.",
        "evidence": "View certificate",
        "open_pdf": "Open certificate (PDF)",
        "open_image": "Open larger image",
        "verify": "Open official verification",
        "valid_until": "Valid until",
        "groups": {
            "licencas": "Regulatory training and licenses",
            "cursos": "Courses",
            "reconhecimentos": "Awards and recognition",
            "idiomas": "Languages",
        },
    },
}


def certificate_labels(ui: dict[str, Any], code: str, errors: list[ContentError]) -> dict[str, Any]:
    defaults = _DEFAULT_LABELS["pt-BR" if code.startswith("pt") else "en-US"]
    overrides = ui.get("certificates", {})
    path = f"ui/{code}.json.certificates"
    if not isinstance(overrides, dict):
        errors.append(ContentError(path, code, "Esperado um objeto de rótulos do acervo."))
        return defaults

    labels = {**defaults, **overrides}
    if not isinstance(labels["groups"], dict):
        errors.append(ContentError(f"{path}.groups", code, "Esperado um objeto de nomes das categorias."))
        return defaults

    labels["groups"] = {**defaults["groups"], **labels["groups"]}
    fields = {key: labels[key] for key in defaults if key != "groups"}
    fields.update({f"groups.{key}": labels["groups"][key] for key in CERTIFICATE_GROUPS})
    for key, text in fields.items():
        if not isinstance(text, str) or not text.strip():
            errors.append(ContentError(f"{path}.{key}", code, "Esperado um rótulo não vazio."))
    return labels
