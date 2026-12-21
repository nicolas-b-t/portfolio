"""Testes unitários do núcleo de domínio e validação de conteúdo (src/content)."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import unittest

from src.content import (
    ContentErrors,
    DateRange,
    LocaleConfig,
    SfiaLevel,
    ValidatedSite,
    parse_site,
    validate_safe_url,
)
from src.files import read_content_bundle

CONTENT_DIR = Path(__file__).resolve().parents[2] / "content"


class ValueObjectsTests(unittest.TestCase):
    def test_date_range_rejects_invalid_calendar_and_reversed_end(self) -> None:
        with self.assertRaises(ValueError):
            DateRange(start="2026-02-30")
        with self.assertRaises(ValueError):
            DateRange(start="2026-13")
        with self.assertRaises(ValueError):
            DateRange(start="2026-06", end="2025-12")
        self.assertEqual(DateRange(start="2025-07", end="2027-07").end, "2027-07")

    def test_sfia_level_rejects_bool_and_out_of_range(self) -> None:
        with self.assertRaises(ValueError):
            SfiaLevel(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            SfiaLevel(0)
        with self.assertRaises(ValueError):
            SfiaLevel(8)
        self.assertEqual(SfiaLevel(4).value, 4)

    def test_locale_config_rejects_invalid_dir_and_non_bool(self) -> None:
        with self.assertRaises(ValueError):
            LocaleConfig(code="pt-BR", dir="pt/BR", label="PT", active=True, is_base=True)
        with self.assertRaises(ValueError):
            LocaleConfig(code="pt-BR", dir="pt-BR", label="PT", active=1, is_base=True)  # type: ignore[arg-type]

    def test_validate_safe_url_blocks_unsafe_schemes(self) -> None:
        self.assertFalse(validate_safe_url("javascript:alert(1)"))
        self.assertFalse(validate_safe_url("DATA:text/html,x"))
        self.assertFalse(validate_safe_url("http://insecure.example.com"))
        self.assertFalse(validate_safe_url("//evil.example.com"))
        self.assertTrue(validate_safe_url("https://example.com"))
        self.assertTrue(validate_safe_url("mailto:teste@example.com"))
        self.assertTrue(validate_safe_url("projetos.html#optigrow"))


class ParseSiteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.real_bundle = read_content_bundle(CONTENT_DIR)

    def test_real_content_parses_cleanly_with_regulatory_training(self) -> None:
        result = parse_site(self.real_bundle)
        self.assertIsInstance(result, ValidatedSite)
        assert isinstance(result, ValidatedSite)
        self.assertFalse(result.is_sample)
        licenses = {item.id for item in result.perfil.licencas}
        self.assertTrue({"nr-10-basico", "nr-35-inicial"} <= licenses)
        entries = [item for item in self.real_bundle.profile_raw["certificados"] if item["tipo"] == "licencas"]
        self.assertEqual({item["registro_id"] for item in entries}, licenses)
        for entry in entries:
            self.assertNotIn("pdf_url", entry)
            self.assertTrue(entry["alt"])
        self.assertGreaterEqual(len(result.perfil.experiencias), 5)
        self.assertGreaterEqual(len(result.perfil.sfia), 7)

    def test_pdf_certificate_rejects_untrusted_links(self) -> None:
        bundle = deepcopy(self.real_bundle)
        entry = bundle.profile_raw["certificados"][0]
        entry["pdf_url"] = "https://drive.google.com.example.org/file/d/test/view"
        result = parse_site(bundle)
        assert isinstance(result, ContentErrors)
        self.assertTrue(any(issue.path.endswith(".pdf_url") for issue in result.issues))

    def test_zero_base_locales_fails(self) -> None:
        bundle = deepcopy(self.real_bundle)
        for item in bundle.locales_raw:
            item["is_base"] = False
        result = parse_site(bundle)
        self.assertIsInstance(result, ContentErrors)
        assert isinstance(result, ContentErrors)
        self.assertTrue(any(e.path == "locales.json" for e in result.issues))

    def test_present_label_must_be_nonempty_text_for_each_active_variant(self) -> None:
        for invalid in (None, "  ", 42):
            with self.subTest(invalid=invalid):
                bundle = deepcopy(self.real_bundle)
                ui = bundle.ui_raw["en-US"]
                if invalid is None:
                    ui.pop("present_label")
                else:
                    ui["present_label"] = invalid
                result = parse_site(bundle)
                self.assertIsInstance(result, ContentErrors)
                assert isinstance(result, ContentErrors)
                self.assertIn(("ui/en-US.json.present_label", "en-US"), [
                    (issue.path, issue.record_id) for issue in result.issues
                ])

    def test_panel_shortcut_requires_a_destination_in_each_active_variant(self) -> None:
        bundle = deepcopy(self.real_bundle)
        section_key = bundle.profile_raw["panel_doors"][0]["section_key"]
        bundle.ui_raw["en-US"]["section_ids"].pop(section_key)

        result = parse_site(bundle)
        self.assertIsInstance(result, ContentErrors)
        assert isinstance(result, ContentErrors)
        self.assertEqual(
            [(issue.path, issue.record_id) for issue in result.issues],
            [("panel_doors[0].section_key", "en-US")],
        )

    def test_accumulates_multiple_errors_across_modules(self) -> None:
        bundle = deepcopy(self.real_bundle)
        bundle.profile_raw["contatos"][0]["href"] = "javascript:alert(1)"
        bundle.skills_raw["sfia"][0]["evidence_ids"] = ["id-inexistente"]
        bundle.projects_raw["projetos"][0]["status"] = "concluido"
        bundle.projects_raw["projetos"][0]["contribution"] = None

        result = parse_site(bundle)
        self.assertIsInstance(result, ContentErrors)
        assert isinstance(result, ContentErrors)
        paths = " | ".join(e.path for e in result.issues)
        self.assertIn("contatos[0].href", paths)
        self.assertIn("skills.sfia[0].evidence_ids", paths)
        self.assertIn("projetos[0].contribution", paths)
        self.assertGreaterEqual(len(result.issues), 3)

    def test_certificates_reject_broken_references_and_invalid_metadata(self) -> None:
        bundle = deepcopy(self.real_bundle)
        first = {
            "id": "exemplo",
            "tipo": "cursos",
            "registro_id": "inexistente",
            "alt": {"pt-BR": "Comprovante"},
            "largura": -1,
            "altura": 480,
            "verificacao_url": "https://usuario:senha@example.org/verificar",
        }
        bundle.profile_raw["certificados"] = [
            first,
            {**first, "id": "../privado"},
            {**first, "registro_id": "curso-1", "validade": "2020-01-01"},
        ]
        site = parse_site(bundle)
        self.assertIsInstance(site, ContentErrors)
        assert isinstance(site, ContentErrors)
        paths = {issue.path for issue in site.issues}
        self.assertTrue({
            "certificados[0].registro_id", "certificados[0].alt.en-US",
            "certificados[0].largura", "certificados[0].verificacao_url",
            "certificados[1].id", "certificados[2].id", "certificados[2]",
        }.issubset(paths))

    def test_certificate_labels_allow_partial_overrides_and_validate_types(self) -> None:
        bundle = deepcopy(self.real_bundle)
        bundle.ui_raw["pt-BR"]["certificates"] = {"title": "Documentos", "groups": {"cursos": "Formação adicional"}}
        site = parse_site(bundle)
        assert isinstance(site, ValidatedSite)
        labels = site.ui_texts["pt-BR"]["certificates"]
        self.assertEqual(labels["title"], "Documentos")
        self.assertEqual(labels["groups"]["cursos"], "Formação adicional")
        self.assertEqual(labels["groups"]["idiomas"], "Idiomas")
        bundle.ui_raw["pt-BR"]["certificates"]["groups"]["cursos"] = False
        result = parse_site(bundle)
        assert isinstance(result, ContentErrors)
        self.assertIn("ui/pt-BR.json.certificates.groups.cursos", {issue.path for issue in result.issues})

    def test_planned_project_allows_missing_contribution(self) -> None:
        bundle = deepcopy(self.real_bundle)
        bundle.projects_raw["projetos"][0]["status"] = "planejado"
        bundle.projects_raw["projetos"][0]["contribution"] = None
        result = parse_site(bundle)
        self.assertIsInstance(result, ValidatedSite)


if __name__ == "__main__":
    unittest.main()
