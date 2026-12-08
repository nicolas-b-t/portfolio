"""Testes de interface para a auditoria estática em src/audit.py."""

from __future__ import annotations

import unittest

from src.audit import audit_static_html

VALID_HOME_PT = """<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8"><title>Teste</title></head>
<body>
  <header></header><nav></nav>
  <main><h1>Nome</h1><section>SFIA NICE</section><section id="dados-curriculo" hidden></section></main>
  <footer></footer>
</body>
</html>"""

VALID_HOME_EN = """<!DOCTYPE html>
<html lang="en-US">
<head><meta charset="utf-8"><title>Test</title></head>
<body>
  <header></header><nav></nav>
  <main><h1>Name</h1><section>SFIA NICE</section><section id="dados-curriculo" hidden></section></main>
  <footer></footer>
</body>
</html>"""

VALID_404 = """<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8"><meta name="robots" content="noindex"><title>404</title></head>
<body><main><h1>404</h1></main></body>
</html>"""

VALID_THEME = """@layer theme {
  :root {
    --bg: #fffdf5;
    --panel: #ffffff;
    --ink: #0a0a0a;
    --muted: #4a4a4a;
    --accent: #2f4bff;
    --button-text: #ffffff;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #101014;
      --panel: #18181f;
      --ink: #f4f4ef;
      --muted: #b6b6b0;
      --accent: #8ea2ff;
      --button-text: #101014;
    }
  }
}"""


def _base_site() -> dict[str, str]:
    return {
        "pt-BR/index.html": VALID_HOME_PT,
        "en/index.html": VALID_HOME_EN,
        "404.html": VALID_404,
    }


class AuditStaticHtmlTests(unittest.TestCase):
    def test_valid_minimal_site_and_theme_pass(self) -> None:
        site = _base_site()
        site["pt-BR/index.html"] = site["pt-BR/index.html"].replace(
            "SFIA NICE", 'SFIA NICE <a href="https://example.com/ref.html">ref</a>'
        )
        self.assertEqual(audit_static_html(site, VALID_THEME), ())

    def test_empty_site_fails(self) -> None:
        issues = audit_static_html({})
        self.assertEqual([i.code for i in issues], ["EMPTY_SITE"])

    def test_missing_entrypoint_fails(self) -> None:
        site = {"pt-BR/index.html": VALID_HOME_PT}
        codes = {i.code for i in audit_static_html(site)}
        self.assertIn("MISSING_ENTRYPOINT", codes)

    def test_forbidden_tags_and_unsafe_urls_fail(self) -> None:
        site = _base_site()
        site["pt-BR/extra.html"] = (
            "<html><body><h1>Ok</h1>"
            "<script>alert(1)</script>"
            '<a href="javascript:alert(1)">x</a>'
            '<link rel="stylesheet" href="https://cdn.example.com/a.css">'
            "</body></html>"
        )
        codes = {i.code for i in audit_static_html(site)}
        self.assertTrue({"FORBIDDEN_TAG", "UNSAFE_URL", "EXTERNAL_RESOURCE"}.issubset(codes))

    def test_heading_hierarchy_and_h1_count_checked(self) -> None:
        site = _base_site()
        site["pt-BR/bad.html"] = "<html><body><h1>A</h1><h1>B</h1><h4>Pulo</h4></body></html>"
        codes = {i.code for i in audit_static_html(site)}
        self.assertTrue({"H1_COUNT", "HEADING_SKIP"}.issubset(codes))

    def test_missing_ats_or_framework_fails(self) -> None:
        site = _base_site()
        site["pt-BR/index.html"] = (
            "<html><body><header></header><nav></nav>"
            "<main><h1>Só nome</h1></main><footer></footer></body></html>"
        )
        codes = {i.code for i in audit_static_html(site)}
        self.assertTrue({"MISSING_ATS_COPY", "MISSING_FRAMEWORK"}.issubset(codes))

    def test_redirect_and_docs_require_noindex_and_valid_target(self) -> None:
        site = _base_site()
        site["pt-BR/documentacao/guia.html"] = "<html><body><h1>Guia</h1></body></html>"
        site["pt-PT/index.html"] = '<html><head><meta http-equiv="refresh" content="0; url=../inexistente.html"></head></html>'
        codes = {i.code for i in audit_static_html(site)}
        self.assertTrue({"MISSING_NOINDEX", "BROKEN_REDIRECT"}.issubset(codes))

    def test_broken_internal_link_fails(self) -> None:
        site = _base_site()
        site["pt-BR/pagina.html"] = '<html><body><h1>P</h1><a href="nao-existe.html">x</a></body></html>'
        codes = {i.code for i in audit_static_html(site)}
        self.assertIn("BROKEN_LINK", codes)

    def test_low_contrast_theme_fails(self) -> None:
        bad_theme = VALID_THEME.replace("--ink: #0a0a0a;", "--ink: #e0e0e0;")
        codes = {i.code for i in audit_static_html(_base_site(), bad_theme)}
        self.assertIn("LOW_CONTRAST", codes)


if __name__ == "__main__":
    unittest.main()
