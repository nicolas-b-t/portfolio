"""Tipos de domínio, objetos de valor fail-fast e contratos do núcleo."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import re
from typing import Any

LocalizedText = str | dict[str, str]
CERTIFICATE_MEDIA_DIR = "media/certificados"

_BCP47_RE = re.compile(r"^[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*$")
_DIR_RE = re.compile(r"^[A-Za-z0-9-]+$")
_DATE_RE = re.compile(r"^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?$")
_PROJECT_STATES = frozenset(("concluido", "em_andamento", "planejado"))
_PUB_STATES = frozenset(("publicada", "em_andamento", "planejada"))


def validate_safe_url(url: str) -> bool:
    """Aceita apenas https://, mailto: ou caminho relativo seguro sem '//'."""
    if not isinstance(url, str):
        return False
    clean = url.strip()
    if not clean:
        return False
    low = clean.lower()
    if low.startswith(("javascript:", "data:", "vbscript:", "http://", "//")):
        return False
    if low.startswith(("https://", "mailto:")):
        return len(clean) > (8 if low.startswith("https://") else 7)
    return ":" not in clean.split("/", 1)[0]


def _parse_iso_bounds(value: str) -> tuple[date, date]:
    match = _DATE_RE.match(value.strip())
    if not match:
        raise ValueError(f"Data ISO inválida (esperado YYYY, YYYY-MM ou YYYY-MM-DD): {value!r}")
    year = int(match.group(1))
    month_s, day_s = match.group(2), match.group(3)
    if month_s is None:
        return date(year, 1, 1), date(year, 12, 31)
    month = int(month_s)
    if day_s is None:
        first = date(year, month, 1)
        next_month = date(year + (month // 12), (month % 12) + 1, 1)
        return first, date.fromordinal(next_month.toordinal() - 1)
    exact = date(year, month, int(day_s))
    return exact, exact


@dataclass(frozen=True)
class DateRange:
    """Período de atuação ou formação com datas reais de calendário."""

    start: str
    end: str | None = None

    def __post_init__(self) -> None:
        start_min, _ = _parse_iso_bounds(self.start)
        if self.end is not None:
            _, end_max = _parse_iso_bounds(self.end)
            if end_max < start_min:
                raise ValueError(f"Data final ({self.end}) anterior à inicial ({self.start}).")


@dataclass(frozen=True)
class SfiaLevel:
    """Nível SFIA estritamente inteiro entre 1 e 7 (rejeita bool)."""

    value: int

    def __post_init__(self) -> None:
        if type(self.value) is not int or not (1 <= self.value <= 7):
            raise ValueError(f"Nível SFIA deve ser int entre 1 e 7, recebido: {self.value!r}")


@dataclass(frozen=True)
class LocaleConfig:
    """Configuração declarativa de uma Variante publicada do site."""

    code: str
    dir: str
    label: str
    active: bool
    is_base: bool

    def __post_init__(self) -> None:
        if not isinstance(self.code, str) or not _BCP47_RE.match(self.code):
            raise ValueError(f"Código BCP-47 inválido em LocaleConfig: {self.code!r}")
        if not isinstance(self.dir, str) or not _DIR_RE.match(self.dir):
            raise ValueError(f"Diretório inválido em LocaleConfig: {self.dir!r}")
        if not isinstance(self.label, str) or not self.label.strip():
            raise ValueError("Rótulo vazio em LocaleConfig.")
        if type(self.active) is not bool or type(self.is_base) is not bool:
            raise ValueError("Campos 'active' e 'is_base' devem ser booleanos estritos.")


@dataclass(frozen=True)
class SkillTag:
    """Competência individual dentro de um subgrupo."""

    text: str
    lang: str | None = None
    note: str | None = None


@dataclass(frozen=True)
class ContentError:
    """Erro estruturado de validação de dados de conteúdo."""

    path: str
    record_id: str
    message: str


@dataclass(frozen=True)
class ContentErrors:
    """Falha de validação garantindo ao menos um ContentError."""

    issues: tuple[ContentError, ...]

    def __post_init__(self) -> None:
        if not self.issues:
            raise ValueError("ContentErrors exige ao menos 1 ContentError.")


@dataclass(frozen=True)
class Experiencia:
    id: str
    role: LocalizedText
    org: LocalizedText
    org_url: str | None
    period: DateRange
    location: LocalizedText
    activities: tuple[LocalizedText, ...]


@dataclass(frozen=True)
class Formacao:
    id: str
    institution: LocalizedText
    institution_url: str | None
    degree: LocalizedText
    period: DateRange
    planned: bool


@dataclass(frozen=True)
class Curso:
    id: str
    title: LocalizedText
    hours: int
    completion_date: DateRange


@dataclass(frozen=True)
class Licenca:
    id: str
    title: LocalizedText
    issuer: LocalizedText


@dataclass(frozen=True)
class SubgrupoCompetencia:
    id: LocalizedText
    title: LocalizedText
    anchors: dict[str, tuple[SkillTag, ...]]
    more: dict[str, tuple[SkillTag, ...]]


@dataclass(frozen=True)
class GrupoCompetencia:
    id: str
    title: LocalizedText
    subgrupos: tuple[SubgrupoCompetencia, ...]


@dataclass(frozen=True)
class CompetenciaSFIA:
    code: str
    name: LocalizedText
    level: SfiaLevel
    evidence: LocalizedText
    evidence_ids: tuple[str, ...]


@dataclass(frozen=True)
class TarefaNICE:
    code: str
    title: LocalizedText
    evidence: LocalizedText
    evidence_ids: tuple[str, ...]


@dataclass(frozen=True)
class ProficienciaIdioma:
    id: str
    name: LocalizedText


@dataclass(frozen=True)
class Reconhecimento:
    id: str
    title: LocalizedText
    year: DateRange


@dataclass(frozen=True)
class Contato:
    id: str
    label: LocalizedText
    href: str
    display: str


@dataclass(frozen=True)
class Certificate:
    id: str
    kind: str
    record_id: str
    title: LocalizedText
    lang: str | None
    issuer: LocalizedText | None
    issued: str | None
    expires: str | None
    alt: dict[str, str]
    width: int
    height: int
    verification_url: str | None
    pdf_url: str | None = None

    @property
    def thumbnail(self) -> str:
        return f"{CERTIFICATE_MEDIA_DIR}/{self.id}/mini.webp"

    @property
    def full_image(self) -> str:
        return f"{CERTIFICATE_MEDIA_DIR}/{self.id}/ampliada.webp"


@dataclass(frozen=True)
class Projeto:
    id: str
    status: str
    title: LocalizedText
    href: str
    objective: LocalizedText
    contribution: LocalizedText | None
    outcome: LocalizedText

    def __post_init__(self) -> None:
        if self.status not in _PROJECT_STATES:
            raise ValueError(f"Estado de Projeto inválido ({self.id}): {self.status!r}")


@dataclass(frozen=True)
class Publicacao:
    id: str
    status: str
    projeto_id: str | None
    title: LocalizedText
    doi_url: str | None

    def __post_init__(self) -> None:
        if self.status not in _PUB_STATES:
            raise ValueError(f"Estado de Publicacao inválido ({self.id}): {self.status!r}")


@dataclass(frozen=True)
class PerfilProfissional:
    name: str
    is_sample: bool
    experiencias: tuple[Experiencia, ...]
    formacoes: tuple[Formacao, ...]
    cursos: tuple[Curso, ...]
    licencas: tuple[Licenca, ...]
    grupos_competencia: tuple[GrupoCompetencia, ...]
    sfia: tuple[CompetenciaSFIA, ...]
    nice: tuple[TarefaNICE, ...]
    idiomas: tuple[ProficienciaIdioma, ...]
    reconhecimentos: tuple[Reconhecimento, ...]
    contatos: tuple[Contato, ...]
    projetos: tuple[Projeto, ...]
    publicacoes: tuple[Publicacao, ...]


@dataclass(frozen=True)
class ContentBundle:
    """Pacote bruto lido de disco ou montado em memória para parse_site."""

    locales_raw: list[dict[str, Any]]
    ui_raw: dict[str, dict[str, Any]]
    profile_raw: dict[str, Any]
    skills_raw: dict[str, Any]
    projects_raw: dict[str, Any]


@dataclass(frozen=True)
class ValidatedSite:
    """Estado validado completo aceito por render_site."""

    is_sample: bool
    locales: tuple[LocaleConfig, ...]
    ui_texts: dict[str, dict[str, Any]]
    profile_raw: dict[str, Any]
    skills_raw: dict[str, Any]
    projects_raw: dict[str, Any]
    perfil: PerfilProfissional
    certificates: tuple[Certificate, ...] = ()
