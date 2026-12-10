"""Renderização determinística em memória e verificação de sincronia."""

from __future__ import annotations

from dataclasses import dataclass

from src.content import ValidatedSite
from src.render._index import render_index_page


@dataclass(frozen=True)
class SyncResult:
    """Resultado de comparação byte a byte apenas sobre chaves geradas."""

    changed: tuple[str, ...]
    missing: tuple[str, ...]

    @property
    def is_clean(self) -> bool:
        return not self.changed and not self.missing


def render_site(site: ValidatedSite, *, include_projects: bool = True) -> dict[str, str]:
    """Renderiza todas as Variantes ativas de ValidatedSite para dict[rel_path, html]."""
    output: dict[str, str] = {}
    for locale in site.locales:
        if not locale.active:
            continue
        output[f"{locale.dir}/index.html"] = render_index_page(site, locale)
    if include_projects:
        from src.render._certificates import render_certificates_page
        from src.render._projects import render_projects_page

        for locale in site.locales:
            if not locale.active:
                continue
            output[f"{locale.dir}/projetos.html"] = render_projects_page(site, locale)
            output[f"{locale.dir}/certificados.html"] = render_certificates_page(site, locale)
    return output


def check_sync(expected: dict[str, str], actual: dict[str, str]) -> SyncResult:
    """Compara cada arquivo esperado contra o existente no disco sem acusar manuais."""
    changed: list[str] = []
    missing: list[str] = []
    for rel_path in sorted(expected.keys()):
        if rel_path not in actual:
            missing.append(rel_path)
        elif actual[rel_path] != expected[rel_path]:
            changed.append(rel_path)
    return SyncResult(changed=tuple(changed), missing=tuple(missing))
