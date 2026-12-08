# Portfólio de Nicolas Beraldes Tarifa

Currículo, projetos e registros profissionais em duas variantes ativas: português (Brasil) e inglês. As demais variantes estão em preparação.
O site publicado usa HTML e CSS, sem JavaScript ou backend; a geração local e a auditoria estática das páginas principais usam Python 3 sem dependências externas (decisão 0023).

[Site publicado](https://nicolas-b-t.github.io/portfolio/) · [Currículos](docs/curriculos/README.md) · [Documentação](docs/README.md)

## Executar

No Windows, dê clique duplo em `testar-local.bat` (na raiz ou pelo atalho `Testar-Portfolio-Local.bat` no Desktop) ou execute no terminal:

```sh
.\testar-local.bat
.\testar-local.bat --sample
.\testar-local.bat --rebuild
```

Com Python 3 em qualquer sistema operacional, execute na raiz:

```sh
python3 -m src.cli serve
python3 -m src.cli serve --sample
python3 -m src.cli serve --port 8080 --no-open
```

Por padrão, o comando executa `validate` e `build --check`, sobe o servidor local sem cache em `http://127.0.0.1:8001/` (com suporte a `/portfolio/` e `404.html`) e abre `http://127.0.0.1:8001/pt-BR/index.html`.
As páginas ativas ficam em `/pt-BR/` e `/en/`.
Cada variante ativa tem currículo e portfólio (`index.html`), projetos e pesquisas (`projetos.html`), galeria, agradecimentos e uma página de recomendações (`recomendacoes.html`).
O rodapé dá acesso ao perfil experimental nas duas variantes ativas. Cada perfil reúne suas seções em `perfil-experimental/index.html`.
As pastas `/pt-PT/`, `/es-419/` e `/es-ES/` redirecionam para `/wip.html` até a conclusão da base e da tradução.
Use `--port` para informar outra porta inicial se necessário. Encerre o servidor com `Ctrl+C`.

## Estrutura

```text
.
├── AGENTS.md             # Regras para trabalhar no projeto
├── GLOSSARY.md           # Vocabulário canônico do domínio
├── README.md             # Execução, estrutura e publicação
├── testar-local.bat      # Lançador desktop Windows para prévia local
├── .github/workflows/    # Verificação estática e publicação no GitHub Pages
├── content/              # Dados estruturados em JSON (pt-BR, en-US e sample/)
├── intake/               # Área de entrada documentada para novos perfis
├── src/                  # Validação, auditoria, geração determinística e prévia local
├── static/               # Site publicado, CSS (theme.css + styles.css) e imagens
├── tests/                # Testes unitários e de contrato
├── docs/                 # Guias, decisões arquiteturais (ADR), PDFs e histórico
└── dados-pessoais/       # Currículos originais e rascunhos, fora do Git
```

Use `Get-ChildItem -Recurse -Depth 3 -Force | Where-Object { $_.FullName -notmatch '\\\.git\\' }` para inspecionar a árvore completa.
As regras estão em [AGENTS.md](AGENTS.md). Os procedimentos estão em [Manutenção](docs/manutencao.md).

## Publicar e manter

O [workflow](.github/workflows/pages.yml) publica somente `static/` após push em `main`.
No GitHub, configure **Settings → Pages → Source → GitHub Actions**.
O site usa HTTPS com HSTS e o HTTP redireciona com 301.
A página 404 personalizada fica em `static/404.html`.
Ela usa caminhos absolutos sob `/portfolio/` para funcionar em URLs aninhadas. Ao publicar em outro caminho, ajuste esses caminhos.
A disponibilidade depende do GitHub Pages e não há SLA.
Depois do push, confira a página publicada, a troca de idioma e uma URL inexistente.

Use pt-BR como base factual e sincronize o conteúdo comum nas variantes ativas.
Todas as páginas compartilham `static/assets/css/styles.css` (estrutura em `@layer`) e `static/assets/css/theme.css` (`@layer theme` para personalização visual), com `planejamento.css` como folha complementar nas páginas de Pendências e Roadmap em `static/pt-BR/documentacao/`.
A documentação e os currículos em `docs/` acompanham o repositório, fora do site publicado.
A base técnica foi arquivada fora do projeto; o catálogo fica em `docs/referencias/repertorio-tecnico-site/`. Os dados privados ficam em `dados-pessoais/`, `intake/documentos/*`, `intake/preferencias-visuais.md` e `intake/relatorio-extracao-local.md`, ignorados pelo Git.

O acervo anterior foi preservado fora da árvore ativa.
Consulte o [registro histórico](docs/historico/historico.md) para recuperar fontes e históricos.
