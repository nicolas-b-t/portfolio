# Arquitetura do portfólio

Para localizar a origem de uma mudança, siga o caminho **dados em `content/` → Python em `src/` → páginas em `static/`**. As páginas principais, de projetos e de certificados em português e inglês têm uma origem comum. As outras páginas, incluindo a documentação HTML, são mantidas diretamente em `static/`.

> DOC-ARQ-01 · versão 2.0 · situação: vigente (ondas 0–3 concluídas) · base: c1b81d1 · revisão: 2026-12-10 · responsável: operador

## 1. Objetivo e escopo

Este documento descreve a arquitetura vigente do site estático e o modelo operacional de geração/verificação estática aprovado na [decisão 0023](../decisoes.md#0023--functional-core-imperative-shell-sem-dependências-área-intake-replicável-e-tema-visual-substituível-themecss), utilizando a linguagem ubíqua definida em [`GLOSSARY.md`](../../GLOSSARY.md).
A estrutura adapta arc42, C4, Arquitetura Limpa/Hexagonal e DDD em perfil enxuto, sem declarar certificação ou conformidade com essas referências. Os diagramas usam Mermaid.

**Dentro:** HTML e CSS estáticos em `static/`, imagens, ícones, workflow de publicação, documentação, área de entrada `intake/` e o sistema de verificação e geração estática (`content/`, `src/`, `tests/`).
**Fora:** navegador, GitHub Pages, DNS, TLS, Google Drive, LinkedIn e sites vinculados.

## 2. Partes interessadas e qualidade

| Parte | Interesse |
| --- | --- |
| Recrutador ou gestor | Lê o currículo, os projetos e o contato. |
| Visitante com tecnologia assistiva | Navega por teclado e leitor de tela. |
| Visitante geral | Lê, imprime e usa a troca de idioma. |
| Operador | Aprova escopo, conteúdo, decisões e publicação. |
| Agente | Analisa, implementa, verifica e registra mudanças. |
| GitHub | Hospeda o repositório, executa o CI e publica o site. |

| Requisito | Cenário de qualidade | Verificação | Situação |
| --- | --- | --- | --- |
| NFR-01 | Leitura por teclado, foco visível, contraste e zoom. | Ensaio manual + auditoria estática de contraste (`src/audit.py`). | Parcial (`P-04`, contraste no CI via `PR-10`). |
| NFR-02 | Nenhum `<script>`, `<form>` ou `<iframe>` em `static/`. | Inspeção automatizada no CI (`validate`). | Vigente. |
| NFR-03 | Nenhum recurso externo de fonte, imagem ou script. | Inspeção de `src` e `href`. | Vigente. |
| NFR-05 | Conteúdo legível a 320 CSS px sem transbordamento. | Ensaio em largura reduzida. | Parcial (`P-06`). |
| NFR-06 | Temas claro e escuro, impressão e movimento reduzido. | Ensaio nas quatro condições. | Vigente. |
| NFR-07 | HTML semântico, um `h1` por página e hierarquia válida. | Auditoria estrutural no CI (`PR-10`) + validação externa (`P-05`). | Parcial (`P-05`). |
| NFR-08 | Publicação com permissões mínimas e ações fixadas por SHA. | Conferência do workflow `pages.yml`. | Vigente. |
| NFR-09 | Núcleo gerador/verificador em Python 3 stdlib (zero pacotes externos) e saída determinística. | Testes unitários em memória (`unittest`) + `build --check`. | Vigente (`0023`). |
| NFR-10 | Paridade automática entre tela, `#dados-curriculo`, impressão e todas as **Variantes** ativas em `content/locales.json`. | `parse_site` + `build --check` (`check_sync`) em CI (`PR-10`). | Vigente (`0023`, `PR-10`). |

## 3. Visão de contexto

```mermaid
flowchart LR
  REC["Recrutador ou gestor"] --> SITE["Site estático<br/>GitHub Pages (zero JS)"]
  VIS["Visitante geral"] --> SITE
  A11Y["Visitante com tecnologia assistiva"] --> SITE
  ATS["Leitor automático ou ATS"] --> SITE
  SITE --> EXT["Links externos<br/>LinkedIn, GitHub, Drive, DOI"]
  OPE["Operador e agente"] --> REPO["Repositório Git<br/>(intake/, content/, src/, static/, docs/)"]
  REPO --> CICD["GitHub Actions<br/>(verify + build + deploy em pages.yml)"]
  CICD --> SITE
```

O visitante não se autentica e não envia formulários. O operador e o agente mantêm os fatos estruturados, as páginas editoriais e os arquivos estáticos versionados. Leitores automáticos e ferramentas ATS consomem a cópia estruturada oculta (`#dados-curriculo` e `#dados-projetos`).

## 4. Visão de contêineres

```mermaid
flowchart TB
  NAV["Navegador"] --> WEB["Artefato publicado (static/)<br/>59 HTML (6 gerados, 27 manuais, 26 redirecionamentos), 3 CSS, 28 ícones, 30 PDFs"]
  WEB --> PAGES["GitHub Pages<br/>HTTPS e CDN"]
  REPO["Repositório Git"] --> ACT["GitHub Actions<br/>pages.yml (jobs verify, build e deploy)"]
  ACT --> PAGES

  subgraph DEV ["Ambiente de autoria e geração (fora de static/)"]
    INTAKE["Área de entrada do usuário (intake/)<br/>documentos/ (fora do Git) + INSTRUCOES-AGENTE.md"]
    CONTENT["Fonte única renderizável (0023)<br/>content/profile/*.json (LocalizedText) + locales.json + ui/*.json + sample/"]
    CORE["Gerador e Verificador (0023)<br/>src/ (Functional Core + Imperative Shell, Python 3 stdlib) + tests/unit/"]
    PROV["Governança e procedência<br/>docs/conteudo-e-fontes.md + docs/"]
  end

  REPO --- DEV
  INTAKE -. agente extrai (Anti-Corruption Layer) .-> CONTENT
  INTAKE -. preferências visuais em theme.css .-> WEB
  CONTENT --> CORE
  CORE -. gera 6 HTML + valida 59 HTML .-> WEB
  PROV -. registra fontes e evidências .-> CONTENT
  PRIV["Dados privados<br/>dados-pessoais/ e intake/documentos/"] -. fora do Git .-> REPO
```

O workflow `.github/workflows/pages.yml` copia somente `static/`. As pastas `intake/` (incluindo `intake/documentos/`, ignorado pelo Git), `docs/` e `dados-pessoais/`, assim como `content/`, `src/` e `tests/`, nunca são publicadas no GitHub Pages.

## 5. Visão de componentes — Functional Core, Imperative Shell

```mermaid
flowchart LR
  subgraph SHELL ["Imperative Shell (única camada com I/O de disco)"]
    direction TB
    CLI["src/cli.py<br/>validate · build · build --check · serve<br/>--content-dir · --out-dir · --sample"]
    FILES["src/files.py<br/>read_content_bundle · read_html_tree<br/>write_site(..., is_sample, protected_dir)<br/>escrita atômica em 2 fases (pré-valida + temp + os.replace)"]
    CLI --> FILES
  end

  subgraph CORE ["Functional Core (Python 3 stdlib, 0 imports de I/O)"]
    direction TB
    AUDIT["src/audit.py (Onda 1, autônomo)<br/>audit_static_html(html_files, theme_css) -> tuple[AuditIssue, ...]"]
    CONT["src/content/ (Onda 2, _models + _parse)<br/>parse_site(ContentBundle) -> ValidatedSite | ContentErrors<br/>PerfilProfissional · LocalizedText · VOs · URLs · LocaleConfig"]
    REND["src/render/ (Onda 2, _layout/_index/_projects/_ats/_certificates)<br/>render_site(ValidatedSite) -> dict[str, str]<br/>check_sync(expected, actual) -> SyncResult"]
    REND --> CONT
  end

  CLI --> AUDIT
  CLI --> CONT
  CLI --> REND
```

### Módulos profundos, teto de tamanho, escalabilidade de Variantes e camadas CSS

- **5 módulos profundos (alta *locality*, zero pass-throughs e teto `< 1.000` linhas/arquivo):** todas as dependências do projeto são **in-process** (núcleo puro) ou **local-substitutable** (sistema de arquivos testável em pasta temporária). Dispensam-se `Protocol` e dublês `InMemory*`, organizando `src/` em **5 módulos com interfaces pequenas e comportamento concentrado**, respeitando a meta de **< 400 linhas** por arquivo Python (teto rígido **< 1.000 linhas**):
  1. **`src/audit.py` (autônomo, Onda 1):** expõe `audit_static_html(html_files: dict[str, str], theme_css: str | None = None) -> tuple[AuditIssue, ...]` (tupla vazia = aprovado) com **zero import** de `src/content/` e sem tipo de erro compartilhado. Audita os 59 HTML em `static/` (`1 h1`, landmarks semânticos, integridade da cópia ATS `#dados-curriculo` / `#dados-projetos` e blocos SFIA 9 / NICE, links internos, `noindex`, ausência de `<script>/<form>/<iframe>`), valida contraste WCAG AA (`>= 4.5:1`) dos tokens de cor de `theme.css` (claro e escuro) e falha explicitamente se `html_files` estiver vazio ou sem os pontos de entrada obrigatórios (`pt-BR/index.html`, `en/index.html`, `404.html`).
  2. **`src/content/` (Onda 2 — pacote com `__init__.py`, `_models.py` e `_parse.py`):** aprofunda tipos de domínio + parsing + VOs *fail-fast* (`__post_init__`) + validação de URLs + paridade entre **Variantes** + `is_sample` atrás da interface única `parse_site(bundle: ContentBundle) -> ValidatedSite | ContentErrors` (onde `ContentErrors` garante `len(issues) >= 1`, eliminando estados ilegais). Consome `content/profile/*.json` usando **`LocalizedText = str | dict[str, str]`** (`str` = termo invariante como `"Python"`, `"TCP/IP"` ou `"Fatec"`, sem duplicação; `dict[str, str]` = traduzido, exigindo chave não vazia para toda **Variante** ativa em `content/locales.json`) junto de `content/ui/<locale>.json` (apenas rótulos fixos de interface, ~40 chaves planas), eliminando qualquer motor de *join* por IDs sintéticos. Todas as URLs são validadas contra lista fechada (`https://`, `mailto:` ou caminho relativo sem `//`, bloqueando `javascript:`, `data:`, `vbscript:` e `http://` não autorizado).
  3. **`src/render/` (Onda 2 — pacote com `__init__.py`, `_layout.py`, `_index.py`, `_projects.py`, `_ats.py` e `_certificates.py`):** expõe `render_site(site: ValidatedSite) -> dict[str, str]` (recebendo **1 único parâmetro já validado**, com `html.escape(..., quote=True)` sempre em atributos com aspas duplas e proibição de `str.format()` sobre strings vindas de `content/`) e `check_sync(expected: dict[str, str], actual: dict[str, str]) -> SyncResult` (`changed`, `missing`, `is_clean`), restrito às chaves gerenciadas (`expected.keys()`). O acervo é gerado pelo renderizador de certificados para os dois idiomas. A divisão em módulos separa a estrutura compartilhada, as páginas geradas e a cópia estruturada. As prévias experimentais permanecem em HTML manual.
  4. **`src/files.py` (Onda 1/2, nomeado para evitar *import shadowing* do módulo `io` da stdlib):** expõe `read_content_bundle(content_dir) -> ContentBundle`, `read_html_tree(root_dir) -> dict[str, str]` e `write_site(files, out_dir, *, is_sample, protected_dir) -> None`. Toda leitura e escrita fixa `encoding="utf-8", newline="\n"` (portabilidade Windows × Linux CI). A gravação ocorre de forma **atômica em 2 fases**: (1) pré-valida `Path.resolve().is_relative_to(allowed_root.resolve())`, ausência de symlinks (`is_symlink()`) e trava `is_sample` para **todos** os arquivos antes de gravar o primeiro byte; (2) escreve cada arquivo em temporário irmão e promove via `os.replace()`.
  5. **`src/cli.py` e `src/preview.py`:** leitura dos argumentos de linha de comando (`validate`, `build`, `build --check`, `serve`, `--content-dir`, `--out-dir`, `--sample`), composição dos módulos e códigos que indicam sucesso ou falha no terminal e nas verificações automáticas; exige `--out-dir` explícito (recusando `static/`) sempre que `--content-dir` diferir de `content/`, enquanto `build` aborta diante de `ContentErrors` ou `tuple[AuditIssue, ...]` não vazia. Em testes locais, `src/preview.py` (chamado via `python3 -m src.cli serve` ou `testar-local.bat`) sobe servidor HTTP loopback (`127.0.0.1`) sem cache com suporte a `/portfolio/`, `404.html` e modo overlay para `--sample`.
- **Estratégia de testes (*the interface is the test surface*):** em `tests/unit/`, os testes cruzam apenas a interface pública de cada módulo profundo (`audit_static_html`, `parse_site`, `render_site`, `check_sync` e contratos de `src/files.py` em pasta temporária) passando `dict`/`ContentBundle` nativos e validando resultados observáveis (`< 10 ms`), sem testar helpers internos — sobrevivendo a refatorações de implementação entre os submódulos internos `_*.py`.
- **Escalabilidade de Variantes sem *hardcode* (`content/locales.json`):** `content/locales.json` define registros `LocaleConfig` (**Variante**: `code` BCP-47 genérico, `dir` em segmento único `^[A-Za-z0-9-]+$`, `active` e `is_base` exigindo `type(v) is bool`, com exatamente 1 `is_base=True` obrigatoriamente ativo, pelo menos 1 `active=True` e `code`/`dir` únicos). Para reativar `pt-PT`, `es-419` ou `es-ES` ou adicionar uma nova **Variante** (ex.: `fr-FR`), basta incluir o arquivo `content/ui/<locale>.json`, preencher as chaves do novo código nos campos `LocalizedText` e marcar `"active": true` em `content/locales.json`, com **zero alteração no código Python**.
- **Tecnologia mínima:** apenas biblioteca padrão do Python 3 (`dataclasses`, `datetime`, `html`, `json`, `os`, `pathlib`, `re`, `unittest`), com zero pacotes externos.
- **Área de entrada replicável (`intake/`):** atua como **camada anticorrupção (*Anti-Corruption Layer*)** de autoria para `P-08`. O usuário deposita documentos brutos em `intake/documentos/` e preferências visuais em `intake/preferencias-visuais.md` (ambos fora do Git via `.gitignore`), e qualquer agente de IA segue [`intake/INSTRUCOES-AGENTE.md`](../../intake/INSTRUCOES-AGENTE.md) para extrair fatos comprovados para `content/` e personalizar o **Tema Visual** apenas em `static/assets/css/theme.css`. O núcleo gerador em `src/` continua **100% determinístico e sem dependência de LLM**.
- **Separação Estrutura × Tema Visual (`styles.css` + `theme.css`):** `static/assets/css/styles.css` é organizado em `@layer base, components, pages, theme;` mantendo `@media print` e `prefers-reduced-motion` fora de `@layer` (*unlayered*). Toda estrutura semântica, acessibilidade (`:focus-visible`, `320 CSS px`, alvos `>= 24 px`), cópia ATS (`.sr-only`, `#dados-curriculo`, `#dados-projetos`) e blocos SFIA/NICE permanece em `styles.css`, enquanto `static/assets/css/theme.css` (~70 linhas em `@layer theme`) concentra exclusivamente os tokens do **Tema Visual** claro/escuro. Assim, o usuário troca o estilo gráfico livremente sem quebrar ATS, SFIA 9, NICE ou impressão; e regras fora de `@layer` vencem naturalmente as camadas sem inversão de `!important`.

| Módulo / Arquivo | Interface (superfície para chamadores e testes) | O que esconde (Implementation) e NÃO faz | Estratégia de teste |
| --- | --- | --- | --- |
| `intake/` | [`intake/README.md`](../../intake/README.md) · [`intake/INSTRUCOES-AGENTE.md`](../../intake/INSTRUCOES-AGENTE.md) · [`preferencias-visuais.example.md`](../../intake/preferencias-visuais.example.md). | Isolamento de `documentos/*` fora do Git, proteção de privacidade, exigência de **Evidências** e mapeamento agente -> `content/` + `theme.css`; **não** executa código nem entra em `static/`. | `git check-ignore` + auditoria no `audit_static_html` e `parse_site`. |
| `src/audit.py` | `audit_static_html(html_files, theme_css=None) -> tuple[AuditIssue, ...]` (autônomo, Onda 1). | Regras de `1 h1`, estrutura ATS/SFIA/NICE, contraste `>= 4.5:1` de `theme.css`, zero JS/form/iframe, links, `noindex` e entradas obrigatórias; **não** importa `src/content/` nem toca disco. | `unittest` com `dict[str, str]` (inclusive `{}`) e tokens de `theme.css`. |
| `src/content/` | `parse_site(bundle: ContentBundle) -> ValidatedSite \| ContentErrors`. | `_models.py` e `_parse.py` (`PerfilProfissional`, 15 entidades/VOs, `LocalizedText`, `LocaleConfig`, `datetime.date`, `type is int`, URLs, `is_sample`); **não** gera HTML nem toca disco. | `unittest` via `parse_site(ContentBundle)` cobrindo invariantes e `ContentErrors`. |
| `src/render/` | `render_site(site: ValidatedSite) -> dict[str, str]` · `check_sync(expected, actual) -> SyncResult`. | `_layout.py`, `_index.py`, `_projects.py`, `_ats.py` e `_certificates.py` (`html.escape(..., quote=True)`, `#dados-curriculo`, impressão) e diff restrito às chaves gerenciadas; **não** usa `str.format()` em dados nem toca disco. | Asserções observáveis no HTML e no `SyncResult` em memória. |
| `src/files.py` | `read_content_bundle(dir)` · `read_html_tree(root)` · `write_site(files, out_dir, *, is_sample, protected_dir)`. | UTF-8 + LF, escrita atômica em 2 fases (pré-validação total + `os.replace()`), `resolve().is_relative_to()`, sem symlinks e trava física de `is_sample`; **não** sombreia `io`. | Testes em pasta temporária cobrindo symlinks, `..`, `is_sample` e atomicidade. |
| `src/cli.py` / `src/preview.py` | `validate` · `build` · `build --check` · `serve` (com `testar-local.bat` no Windows). | Parsing CLI, obrigatoriedade de `--out-dir` para conteúdo customizado, servidor loopback sem cache (`127.0.0.1`, `/portfolio/`, `404.html`) e códigos de saída CI. | Testes unitários e fumaça CLI/HTTP integrando `ContentBundle` e servidor efêmero. |
| `styles.css` (`@layer`) | `@layer base, components, pages, theme;` + `@media print` fora de camada. | Estrutura semântica, layout responsivo, ícones por máscara CSS, `.sr-only`/`#dados-curriculo` e impressão sem inversão de `!important`. | Auditoria CSS + conferência em larguras, temas e impressão. |
| `static/assets/css/theme.css` | Tokens `:root` do **Tema Visual** (claro e escuro) em `@layer theme`. | Paleta (`--bg`, `--ink`, `--muted`, `--accent`, `--button-text`, `--panel`), fontes do sistema, bordas, sombras, raios e espaçamento; **não** altera estrutura HTML/ATS. | Checagem automática de contraste `>= 4.5:1` em `src/audit.py`. |

## 6. Operação, guarda determinística (`build --check`) e adoção incremental

```mermaid
flowchart LR
  EDIT["Edição em content/profile/*.json,<br/>locales.json ou ui/*.json"] --> TEST["python3 -m unittest<br/>(testes em memória)"]
  TEST --> BUILD["python3 -m src.cli build<br/>(atualiza alvos em static/)"]
  BUILD --> DIFF["Revisão por git diff<br/>e git diff --check"]
  DIFF -->|git push| REPO["Repositório na main"]
  REPO --> VERIFY["GitHub Actions: job verify (P-07)<br/>unittest + validate + build --check"]
  VERIFY -->|needs: verify| PAGES["pages.yml publica static/<br/>no GitHub Pages (HTTPS)"]
```

- **Proteção contra drift (`build --check`) e gate bloqueante de deploy:** os HTMLs gerados permanecem versionados em `static/` para inspeção no `git diff`. Para impedir edições manuais acidentais nos arquivos gerados ou alterações em `content/` sem rebuild, `src/cli.py` lê os arquivos atuais em `static/` via `src/files.py:read_html_tree`, gera a saída esperada via `render_site(site)` e compara byte a byte no núcleo usando `check_sync(expected, actual)` (`SyncResult` restrito às chaves gerenciadas). Em `.github/workflows/pages.yml`, o job `verify` (`unittest` + `validate` + `build --check`) roda como dependência obrigatória (`needs: verify`) antes de `upload-pages-artifact`, bloqueando o deploy se houver qualquer erro ou divergência.
- **Página 404:** `static/404.html` mantém caminhos absolutos sob `/portfolio/` para URLs aninhadas. Cache do GitHub Pages: 600 segundos.

- **Acervo de certificados.** `parse_site` associa cada registro de `certificados` a uma ficha existente e valida os campos. As seis páginas geradas incluem `certificados.html` nas duas variantes ativas. `check_certificate_assets` confere a presença e a estrutura dos WebP esperados e sinaliza arquivos extras na pasta de mídia do acervo. A revisão dos dados visíveis e a legibilidade das imagens fazem parte da conferência editorial. Consulte o [guia do acervo](../certificados.md).

### Ondas de adoção incremental

| Onda | Escopo | Entregável | Pendência atendida |
| --- | --- | --- | --- |
| **Onda 0** | Documentação oficial + `intake/` | `GLOSSARY.md`, `ADR-0023`, `DOC-ARQ-01 v2.0`, `AGENTS.md` e área `intake/` protegida no `.gitignore` | Alinhamento e entrada de usuário |
| **Onda 1** | CSS + `theme.css` + Gate `verify` em `pages.yml` | Extração de `static/assets/css/theme.css` + `@layer base, components, pages, theme;` + `@media print` fora de camada + `src/audit.py` (ATS e contraste) como job `verify` (`needs: verify`) em `pages.yml` | `P-07` e personalização de tema |
| **Onda 2** | Fatia vertical piloto | `content/` (`profile/*.json`, `locales.json`, `ui/*.json`), `src/content/` (`parse_site`) + `src/render/` (`render_site`, `check_sync`) + `tests/unit/` + `build --check` gerando `index.html` | Prova do núcleo |
| **Onda 3** | Expansão, template e fluxo `intake/` | `projetos.html` + `content/sample/` (`--content-dir`/`--out-dir`) + ensaio ponta a ponta `intake/` -> `content/` -> `theme.css` -> `static/` e paridade para novas **Variantes** | `P-08` e replicabilidade |

## 7. Matriz do site — Escopo 80/20 (59 HTML verificados em 2026-12-10)

Total verificado em `static/`: **59 arquivos HTML**, **3 folhas CSS** (`styles.css`, `theme.css` na Onda 1 e `planejamento.css`), **28 ícones Lucide SVG** em `static/assets/icons/` e **30 PDFs** em `static/assets/curriculos/`.

Para manter tecnologia mínima e evitar ~70% de código de template sem ganho real, o repositório divide `static/` em **três categorias**:

| Categoria | Arquivos HTML (59) | Tratamento na arquitetura v2.0 | Justificativa (80/20) |
| --- | --- | --- | --- |
| **Geradas pelo núcleo** | **6 HTML** permanentes (`index.html`, `projetos.html` e `certificados.html` em cada variante ativa) | Gerados a partir de `content/profile/*.json` + `content/locales.json` + `content/ui/*.json` e protegidos por `build --check`. | Concentram a duplicação factual perene (tela, `#dados-curriculo`, `#dados-projetos`, espelhos de impressão e paridade entre **Variantes** ativas). |
| **Estáticas manuais (editoriais, docs e experimentos)** | **27 HTML** (raiz `index`, `404`, `wip`; `galeria`, `rede`, `recomendacoes` em `pt-BR`/`en`; `perfil-experimental/index.html` em `pt-BR`/`en`; `experimentais`, `estudos-visuais`, `portfolio-experimental`, `carreira-experimental`; 6 `estudo-*.html`; 6 `pt-BR/documentacao/*.html`) | Mantidos como HTML estático direto e auditados pelo CI (`audit_static_html`: `1 h1`, links, ausência de `{{` e scripts). | Páginas únicas ou experimentos temporários não promovidos (`ADR-0020`, `ADR-0022`); experimentos só entram no gerador se substituírem uma página oficial. |
| **Redirecionamentos estáticos** | **26 HTML** (12 em `pt-PT`/`es-419`/`es-ES`, 8 em `perfil-experimental/*`, 3 aposentados em `pt-BR/`, 2 em `en/`, 1 em `documentacao/index.html`) | Mantidos estáticos e validados quanto a destino existente e `noindex`. | Stubs de ~18 linhas com `meta refresh` que quase nunca mudam até eventual reativação da **Variante** em `content/locales.json`. |

> **Nota sobre `docs/listas-de-tags/`:** a pasta possui **19 arquivos** em **14 escritas/idiomas** (incluindo `glossario.json` de 182 KB, `manifesto.json` de 50 KB e `tags-simplyhired.md` de 62 KB) e permanece **fora do escopo do gerador de HTML** como artefato documental independente, preservando uma única raiz gravável (`static/`, ou `--out-dir`).

## 8. Modelo de domínio e contextos delimitados

O repositório organiza-se conceitualmente em quatro **Contextos Delimitados** com fronteira explícita de fontes, dos quais apenas os dois primeiros possuem código em `src/`, seguindo a linguagem ubíqua em [`GLOSSARY.md`](../../GLOSSARY.md):
1. **Núcleo de Carreira (`Career Core`):** `content/profile/*.json` (`LocalizedText`, única fonte renderizável de currículo e projetos). Regras puras em `src/content/` lideradas pela raiz de agregado `PerfilProfissional`.
2. **Publicação Web (`Web Publishing`):** `content/locales.json` (`LocaleConfig`), `content/ui/*.json` (rótulos fixos de interface), pacote `src/render/` (`render_site(ValidatedSite)`), `#dados-curriculo`, impressão e CSS em `static/`.
3. **Edições de Currículo (`Resume Editions`):** pacotes DOCX/PDF e manifestos com hashes SHA em `docs/curriculos/` (fora de `src/`).
4. **Governança e QA (`Governance & QA`):** `docs/conteudo-e-fontes.md` (registro auditável de procedência/evidências, sem renderização), ADRs, requisitos, backlog (`pendencias.html`), `CHANGELOG.md` e verificações em CI.

```mermaid
erDiagram
  PERFIL_PROFISSIONAL ||--o{ EXPERIENCIA : contem
  PERFIL_PROFISSIONAL ||--o{ FORMACAO : cursa
  PERFIL_PROFISSIONAL ||--o{ PROJETO : desenvolve
  PERFIL_PROFISSIONAL ||--o{ PUBLICACAO : publica
  PROJETO ||--o{ PUBLICACAO : origina
  PERFIL_PROFISSIONAL ||--o{ CURSO : concluiu
  PERFIL_PROFISSIONAL ||--o{ LICENCA : possui
  PERFIL_PROFISSIONAL ||--o{ GRUPO_COMPETENCIA : organiza
  GRUPO_COMPETENCIA ||--o{ TAG_COMPETENCIA : agrupa
  PERFIL_PROFISSIONAL ||--o{ COMPETENCIA_SFIA : declara
  PERFIL_PROFISSIONAL ||--o{ TAREFA_NICE : mapeia
  PERFIL_PROFISSIONAL ||--o{ PROFICIENCIA_IDIOMA : fala
  PROFICIENCIA_IDIOMA ||--o{ CERTIFICACAO_IDIOMA : comprova
  PERFIL_PROFISSIONAL ||--o{ RECONHECIMENTO : recebeu
  PERFIL_PROFISSIONAL ||--o{ CONTATO : expoe
  LOCALE_CONFIG {
    string code
    string dir
    bool active
    bool is_base
  }
```

> *Nota de modelagem:* o diagrama espelha integralmente os conceitos reais publicados em `index.html` e `projetos.html`, seguindo [`GLOSSARY.md`](../../GLOSSARY.md). `PerfilProfissional` (*Career Core*) e `LocaleConfig` (*Web Publishing*, lido de `content/locales.json`) permanecem independentes; `parse_site(ContentBundle)` devolve `ValidatedSite | ContentErrors` (agregando em `ValidatedSite` o `PerfilProfissional`, `LocaleConfig` ativos, `ui_texts` indexados e `is_sample`), única entrada aceita por `render_site(ValidatedSite)` para suportar novas **Variantes** sem alterar código Python.

| Elemento | Classificação | Papel e invariante principal |
| --- | --- | --- |
| `PerfilProfissional` | **Aggregate Root** | Garante invariantes cruzadas: **Evidências** de `CompetenciaSFIA` e `TarefaNICE` referenciam qualquer registro verificável válido (`Experiencia`, `Projeto`, `Formacao`, `Publicacao` ou `Curso`); 4 âncoras em grupos com `>= 9` tags não se repetem dentro do `<details>`; URLs de perfil e contato restritas a `https://`, `mailto:` ou caminho relativo sem `//`. |
| `Experiencia` | Entidade | Identificada por `id`; cargo, organização, local, período (`DateRange`), atividades (sem campo de vínculo separado) e URLs validadas contra lista fechada de esquemas. |
| `Formacao` | Entidade | Identificada por `id`; instituição, grau/curso e período (`DateRange`, suportando previsão futura como `2027-07`). |
| `Projeto` | Entidade | Identificado por `id`; estado em `concluido` \| `em_andamento` \| `planejado`, URLs validadas contra lista fechada e distinção entre contribuição individual e resultado da equipe exigida apenas quando `estado != "planejado"`. Inclui o projeto específico `portfolio-pessoal`. |
| `Publicacao` | Entidade | Identificada por `id`; estado em `publicada` \| `em_andamento` \| `planejada`, título, local/evento e vínculo opcional `projeto_id` (ex.: `SGCS`), permitindo espelhamento consistente entre `index.html` e `projetos.html`. |
| `Curso` | Entidade | Identificado por `id`; capacitação livre concluída exibida em `#cursos`. |
| `Licenca` | Entidade | Identificada por `id`; habilitação formal ou regulatória (ex.: NR, OSHA) exclusiva de `#licencas-e-certificacoes`. Coleção pode ser vazia `[]`, mantendo a seção renderizada com estado vazio neutro (preserva âncoras e navegação sem ramificação condicional). |
| `GrupoCompetencia` / `SkillTag` | Entidade / VO | Agrupamento temático com uma **Tag de Competência** por item, `lang` opcional e qualificador limitado (`introdutório`, `aprendiz`, `N1`, `N1/N2`). |
| `CompetenciaSFIA` / `SfiaLevel` | Entidade / VO | Habilidade SFIA 9 com `SfiaLevel` (`type(level) is int` no intervalo `1..7`), grau de responsabilidade e **Evidência** verificável. |
| `TarefaNICE` | Entidade | Tarefa do NICE Framework (código `Txxxx`, título e descrição) vinculada a **Evidência** verificável. |
| `ProficienciaIdioma` / `CertificacaoIdioma` | Entidades | Idioma falado pelo profissional e seu nível (`#idiomas`), com exames padronizados vinculados (ex.: EF SET). |
| `Reconhecimento` / `Contato` | Entidades | Prêmios/menções honrosas (`#reconhecimentos`) e canais de contato (`#contato`) com URLs restritas a `https://`, `mailto:` ou relativo sem `//`. |
| `DateRange` | Objeto de Valor | Imutável; aceita `YYYY`, `YYYY-MM`, `YYYY-MM-DD`, término `None` (atual) e datas futuras previstas (`2027-07`, `2027-12-14`), validando datas reais de calendário via `datetime.date` e comparando precisões parciais de forma explícita. |
| `LocaleConfig` | Registro declarativo (**Variante**) | Carregado de `content/locales.json`: `code` (BCP-47 genérico), `dir` (segmento único `^[A-Za-z0-9-]+$`), `active` e `is_base` (`type(v) is bool`), exigindo exatamente 1 `is_base=True` (ativo), ao menos 1 `active=True`, e unicidade de `code` e `dir`. |

## 9. Mapa de decisões (`0001`–`0023`)

| ID | Decisão | Efeito na arquitetura |
| --- | --- | --- |
| `0001` | Site estático sem JavaScript *(cláusula "sem build" revisada pela `0023`)* | Zero JS, formulário ou iframe em `static/`; etapa de geração restrita a Python stdlib local/CI. |
| `0002` | CSS único compartilhado *(complementada pela `0023`)* | `static/assets/css/styles.css` concentra estrutura/ATS/impressão em `@layer base, components, pages, theme;` e `static/assets/css/theme.css` isola os tokens do **Tema Visual** (com `planejamento.css` auxiliar). |
| `0003` / `0008` | Cinco variantes com base em `pt-BR`; publicação de `pt-BR` e `en` | `content/locales.json` (`LocaleConfig`) marca `pt-BR` e `en` com `active=true` e mantém `pt-PT`, `es-419` e `es-ES` com `active=false` em `wip.html`, permitindo reativação sem alterar `src/`. |
| `0004` | Cópia estruturada oculta | `#dados-curriculo` e `#dados-projetos` passam a ser derivados automaticamente das mesmas entidades. |
| `0005` | Ícones por máscara CSS | 28 SVGs Lucide locais embutidos por `mask` e `currentColor`. |
| `0007` | Publicação restrita a `static/` | Fontes `intake/`, `content/`, `src/`, `tests/`, `docs/` e `dados-pessoais/` ficam fora do deploy. |
| `0009` / `0017` / `0019` | Painel inicial, âncoras de tags, `details` nativos e blocos SFIA/NICE | Regras codificadas em `PerfilProfissional` e em `render_site`. |
| `0020` / `0021` / `0022` | Menu experimental, documentação `noindex` e 6 estudos visuais | Permanecem HTML estático validado pelo CI até eventual promoção ou arquivamento. |
| `0023` | **Functional Core, Imperative Shell + `intake/` + `theme.css` + `@layer`** | `intake/` como porta de entrada replicável, `content/profile/*.json` (`LocalizedText`), 5 módulos profundos (`audit.py`, `content/`, `render/`, `files.py`, `cli.py`), `theme.css` com contraste `>= 4.5:1` e geração inicial de quatro páginas oficiais em `static/`. |

## 10. Pontos acompanhados nas ondas incrementais

1. **Transição incremental entre Ondas 1, 2 e 3:** na Onda 2, apenas `index.html` é gerado enquanto `projetos.html` segue manual; `audit_static_html` em `src/audit.py` (Onda 1) e `parse_site` em `src/content/` (Onda 2) permanecem desacoplados para evitar falsos positivos nessa fase mista, e `perfil-experimental` permanece HTML manual fora do gerador.
2. **Página pública de documentação (`static/pt-BR/documentacao/arquitetura.html`):** atualizar os textos descritivos quando a adoção das ondas 1–3 for concluída.
3. **Pendências abertas do site:** `P-01` a `P-12` registradas em [`static/pt-BR/documentacao/pendencias.html`](../../static/pt-BR/documentacao/pendencias.html#tecnicas).

## 11. Rastreabilidade das afirmações

| Afirmação | Fonte verificada |
| --- | --- |
| 59 HTML em `static/` (3 raiz, 31 `pt-BR`, 13 `en`, 12 rotas de variantes suspensas) | Contagem direta em `static/` (2026-12-10) |
| Home oficial `pt-BR` com header, painel, `#experiencia`, `#competencias`, SFIA, NICE, `#cursos` e `#dados-curriculo` | [Página principal em português](../../static/pt-BR/index.html) e seus identificadores de seção |
| Tokens `:root`, tema escuro, ícones Lucide, impressão, `.lab-page`, `.profile-preview` e `.section-shortcuts` | [Estilos compartilhados](../../static/assets/css/styles.css) e [tokens do tema](../../static/assets/css/theme.css) |
| Workflow copia apenas `static/` com permissões mínimas e ações fixadas por SHA | `.github/workflows/pages.yml:18-47` |
| Página 404 com caminhos absolutos sob `/portfolio/` | `static/404.html:9-10` |
| Variantes suspensas usam `meta refresh` para `../wip.html` | `static/es-419/index.html:8` |
| Decisões vigentes `0001` a `0023` | `docs/decisoes.md` |
| Edição vigente publicada dos currículos (2026-12-02) | [Edição e manifesto](../curriculos/CV-NicolasBt-2026-12-02/README.md) |

## 12. Referências

- [`GLOSSARY.md`](../../GLOSSARY.md): glossário da linguagem ubíqua (*Carreira e Publicação do Perfil*).
- [`intake/README.md`](../../intake/README.md) e [`intake/INSTRUCOES-AGENTE.md`](../../intake/INSTRUCOES-AGENTE.md): área de entrada replicável para documentos do usuário e contrato de extração/tema visual por agente.
- [`AGENTS.md`](../../AGENTS.md): regras gerais vigentes do repositório.
- [`docs/requisitos.md`](../requisitos.md): requisitos e critérios de aceite.
- [`docs/decisoes.md`](../decisoes.md): decisões vigentes (`0001` a `0023`).
- [`docs/manutencao.md`](../manutencao.md) e [`docs/padrao-html.md`](../padrao-html.md): operação, redação e invariantes das páginas.
- Referências metodológicas (adaptadas sem declaração de conformidade): arc42 (`REF-0078`), C4 (`REF-0070`), Arquitetura Limpa / Hexagonal e DDD.
