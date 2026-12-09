# Área de entrada do usuário (`intake/`)

Para testar o processo pela primeira vez, use os dados fictícios. Use os documentos pessoais somente depois de conferir onde eles ficam e quais arquivos podem fazer parte do site.

Use esta pasta quando quiser gerar o seu próprio currículo e portfólio sem editar JSON ou CSS manualmente.

## Como funciona (3 passos)

1. **Coloque seus materiais em [`intake/documentos/`](documentos/.gitkeep):**
   - Currículos atuais (PDF, DOCX ou TXT), exportação do LinkedIn, certificados de cursos, licenças (NR/OSHA), diplomas, descrições de projetos, artigos e lista de links.
   - Os arquivos dentro de `intake/documentos/` (exceto `.gitkeep`) são ignorados pelo Git e **nunca** entram no repositório nem são publicados no site.

2. **Escolha seu estilo gráfico (opcional):**
   - Copie [`preferencias-visuais.example.md`](preferencias-visuais.example.md) para `intake/preferencias-visuais.md` (também ignorado pelo Git).
   - Escolha um preset visual ou descreva cores, fontes do sistema, bordas e sombras. A personalização atua apenas sobre a camada de tema visual (`static/assets/css/theme.css`), preservando a estrutura HTML, a compatibilidade com leitores automáticos (ATS) e os blocos globais (SFIA 9 e NICE).

3. **Peça ao seu agente de IA para preencher e publicar localmente:**
   - Envie o comando:
     > *"Leia `intake/INSTRUCOES-AGENTE.md`, extraia meus dados de `intake/documentos/`, aplique minhas preferências de `intake/preferencias-visuais.md` e execute todas as validações."*
   - Revise o relatório local gerado pelo agente em `intake/relatorio-extracao-local.md` e o resultado de `git diff` antes de publicar.
   - Para conferir no navegador ou testar dados de exemplo sem tocar em `static/`, execute `python3 -m src.cli serve` (ou `python3 -m src.cli serve --sample`).

## O que vai para o Git vs o que fica só na sua máquina

| Caminho | Fica no Git? | Vai para o site publicado (`static/`)? | Finalidade |
| --- | --- | --- | --- |
| `intake/documentos/*` | **Não** (ignorado) | **Não** | Seus documentos originais e privados |
| `intake/preferencias-visuais.md` | **Não** (ignorado) | **Não** | Suas instruções locais de estilo visual |
| `intake/relatorio-extracao-local.md` | **Não** (ignorado) | **Não** | Lacunas e perguntas levantadas na extração |
| `content/profile/*.json`, `locales.json`, `ui/*.json` | **Sim** (ou seus dados no seu fork) | **Não** | Fonte única estruturada para geração |
| `static/assets/css/theme.css` | **Sim** | **Sim** | Estilo gráfico isolado da estrutura ATS |
| `static/{pt-BR,en}/index.html`, `projetos.html` | **Sim** | **Sim** | Páginas estáticas geradas (zero JS) |
