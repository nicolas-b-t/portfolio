"""Testes unitários do renderizador puro e verificação de sincronia (src/render)."""

from __future__ import annotations

from copy import deepcopy
from html import escape
from pathlib import Path
import unittest

from src.content import ValidatedSite, parse_site
from src.files import read_content_bundle
from src.render import check_sync, render_site

CONTENT_DIR = Path(__file__).resolve().parents[2] / "content"


class RenderTests(unittest.TestCase):
    def setUp(self) -> None:
        bundle = read_content_bundle(CONTENT_DIR)
        parsed = parse_site(bundle)
        assert isinstance(parsed, ValidatedSite)
        self.site = parsed

    def test_render_index_renders_active_locales_and_escapes_html(self) -> None:
        modified_profile = deepcopy(self.site.profile_raw)
        modified_profile["name"] = 'Ana <script>alert("x")</script>'
        modified_site = ValidatedSite(
            is_sample=self.site.is_sample,
            locales=self.site.locales,
            ui_texts=self.site.ui_texts,
            profile_raw=modified_profile,
            skills_raw=self.site.skills_raw,
            projects_raw=self.site.projects_raw,
            perfil=self.site.perfil,
        )
        rendered = render_site(modified_site, include_projects=False)
        self.assertEqual(set(rendered.keys()), {"pt-BR/index.html", "en/index.html"})
        pt_html = rendered["pt-BR/index.html"]
        self.assertIn('id="licencas-e-certificacoes"', pt_html)
        self.assertIn('id="dados-curriculo"', pt_html)
        self.assertNotIn("<script>", pt_html)
        self.assertIn("Ana &lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;", pt_html)

    def test_home_promotes_profile_and_shows_desktop_in_both_locales(self) -> None:
        rendered = render_site(self.site, include_projects=False)
        for path, day, role in (
            ("pt-BR/index.html", "7 de dezembro de 2026", "Consultor Técnico Trainee"),
            ("en/index.html", "December 7, 2026", "Trainee Technical Consultant"),
        ):
            with self.subTest(path=path):
                page = rendered[path]
                self.assertIn('class="section-shortcuts-track"', page)
                self.assertLess(page.index('class="panel-nav"'), page.index('class="card profile-ai-notice"'))
                self.assertIn(f'<time datetime="2026-12-07">{day}</time>', page)
                self.assertLess(page.index('id="desktop"'), page.index('id="aquecedores-mairipora"'))

                visible, _, structured = page.partition('id="dados-curriculo"')
                self.assertIn(f"<h3>{role}</h3>", visible)
                self.assertIn(f"{role} — Desktop", structured)
                self.assertIn(day, structured)
                self.assertIn("Aquecedores e Piscinas Mairiporã", structured)

    def test_each_role_shows_its_six_skills_in_card_and_structured_resume(self) -> None:
        rendered = render_site(self.site, include_projects=False)
        for path, code in (("pt-BR/index.html", "pt-BR"), ("en/index.html", "en-US")):
            visible, _, structured = rendered[path].partition('id="dados-curriculo"')
            for exp in self.site.profile_raw["experiencias"]:
                with self.subTest(path=path, role=exp["id"]):
                    skills = [item[code] for item in exp["role_skills"]]
                    self.assertEqual(len(skills), 6)
                    self.assertEqual(len(set(skills)), 6)
                    items = "".join(f"<li>{escape(skill)}</li>" for skill in skills)
                    card = visible.split(f'id="{exp["id"]}"', 1)[1].split("</details>", 1)[0]
                    heading = f'<h4>{escape(exp["role"][code])} — {escape(exp["org"])}</h4>'
                    entry = structured.split(heading, 1)[1].split("</ul>", 1)[0]
                    self.assertIn(items, card)
                    self.assertIn(items, entry)

    def test_archive_links_four_types_without_loading_images_on_home(self) -> None:
        bundle = read_content_bundle(CONTENT_DIR)
        bundle.profile_raw["licencas"] = [{"id": "nr-exemplo", "title": "NR de exemplo", "issuer": "Emissor fictício"}]
        records = {
            "licencas": "nr-exemplo",
            "cursos": "curso-1",
            "reconhecimentos": "simbaju-2026",
            "idiomas": "toeic-2025",
        }
        bundle.profile_raw["certificados"] = [
            {
                "id": f"prova-{kind}",
                "tipo": kind,
                "registro_id": reference,
                "alt": {"pt-BR": "Cópia fictícia revisada", "en-US": "Reviewed sample copy"},
                "largura": 480,
                "altura": 320,
            }
            for kind, reference in records.items()
        ]
        site = parse_site(bundle)
        assert isinstance(site, ValidatedSite)
        output = render_site(site)
        for locale in ("pt-BR", "en"):
            profile = output[f"{locale}/index.html"]
            archive = output[f"{locale}/certificados.html"]
            for kind in records:
                self.assertIn(f'certificados.html#cert-prova-{kind}', profile)
                self.assertIn(f'id="cert-prova-{kind}"', archive)
                self.assertIn(f'src="../media/certificados/prova-{kind}/mini.webp"', archive)
                self.assertIn(f'href="../media/certificados/prova-{kind}/ampliada.webp"', archive)
            self.assertNotIn("media/certificados/", profile)
            self.assertIn('loading="lazy"', archive)

    def test_check_sync_ignores_manual_files_and_flags_drift(self) -> None:
        rendered = render_site(self.site, include_projects=False)
        actual = dict(rendered)
        actual["404.html"] = "<h1>404</h1>"
        actual["pt-BR/documentacao/guia-sistema.html"] = "<h1>Manual</h1>"
        self.assertTrue(check_sync(rendered, actual).is_clean)

        drifted = dict(actual)
        drifted["pt-BR/index.html"] += "\n<!-- alterado -->"
        del drifted["en/index.html"]
        sync = check_sync(rendered, drifted)
        self.assertFalse(sync.is_clean)
        self.assertEqual(sync.changed, ("pt-BR/index.html",))
        self.assertEqual(sync.missing, ("en/index.html",))


if __name__ == "__main__":
    unittest.main()
