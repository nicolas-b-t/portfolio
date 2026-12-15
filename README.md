# Portfólio de Nicolas Beraldes Tarifa

Currículo, projetos e registros profissionais em duas variantes ativas: português (Brasil) e inglês. As demais variantes estão em preparação.
O site publicado usa HTML e CSS, sem JavaScript ou backend; a geração local e a auditoria estática das páginas principais usam Python 3 sem dependências externas (decisão 0023).

[Site publicado](https://nicolas-b-t.github.io/portfolio/) · [Currículos](docs/curriculos/README.md) · [Documentação](docs/README.md)

## Primeira alteração

1. Abra um terminal na pasta do projeto, onde está o arquivo `README.md`. Confira se o Git e o Python estão disponíveis com `git --version` e `python --version`. Em sistemas que usam o comando `python3`, use esse nome nos exemplos.
2. Abra a prévia local seguindo a seção [Executar](#executar).
3. Escolha o arquivo de origem conforme a mudança:

   | Quero mudar... | Onde editar |
   | --- | --- |
   | Dados do currículo ou dos projetos nas páginas principais | `content/profile/`. Use `content/ui/` para rótulos por idioma e `content/locales.json` para a configuração de idiomas. |
   | Perfil experimental, página de documentação ou outra página manual | O arquivo HTML correspondente em `static/`. |
   | Cores e fontes | `static/assets/css/theme.css`. |
   | Espaçamento, estrutura e estilos de interação | `static/assets/css/styles.css`. |

4. Se alterar os dados das páginas geradas, rode `python -m src.cli build` para atualizar as seis páginas geradas em `static/`. Rode somente quando quiser gravar as páginas. Para conferir a sincronia sem gravar, use `build --check`.
5. Execute a mesma sequência de verificação usada na publicação:

   ~~~sh
   python -m unittest -v
   python -m src.cli validate
   python -m src.cli build --check
   git diff --check
   ~~~

6. Confira as páginas afetadas na prévia e registre o resultado no [histórico de mudanças](CHANGELOG.md). O CI, ou integração contínua, roda as verificações no GitHub antes de publicar. Um *commit* é o registro de um conjunto de alterações no Git. Veja [Publicar e manter](#publicar-e-manter) para entender o passo seguinte.

## Executar

No Windows, dê clique duplo em `testar-local.bat` (na raiz ou pelo atalho `Testar-Portfolio-Local.bat` no Desktop) ou execute no terminal:

```sh
.\testar-local.bat
.\testar-local.bat --sample
.\testar-local.bat --rebuild
```

Na raiz, execute com Python 3. Use `python3` se esse for o nome do comando no seu sistema:

```sh
python -m src.cli serve
python -m src.cli serve --sample
python -m src.cli serve --port 8080 --no-open
```

Por padrão, a prévia valida o site e confere as seis páginas geradas antes de abrir `http://127.0.0.1:8001/pt-BR/index.html`. O endereço começa com `127.0.0.1` porque o servidor só aceita conexões do próprio computador. Veja a URL que o terminal informar se a porta 8001 estiver ocupada. `--sample` mostra dados fictícios sem gravar em `static/`.
As páginas ativas ficam em `/pt-BR/` e `/en/`.
Cada variante ativa oferece o perfil e seus downloads de currículo, projetos e pesquisas, galeria de trabalho, agradecimentos, recomendações e o acervo de certificados. A página principal oferece os PDFs geral e em padrão LinkedIn da [edição 2026-12-02](docs/curriculos/CV-NicolasBt-2026-12-02/README.md) no idioma escolhido. As fichas com comprovante levam ao acervo.
O rodapé dá acesso ao perfil experimental nas duas variantes ativas. Cada perfil reúne suas seções em `perfil-experimental/index.html`.
As pastas `/pt-PT/`, `/es-419/` e `/es-ES/` redirecionam para `/wip.html` até a conclusão da base e da tradução.
Use `--port` para informar outra porta inicial se necessário. Encerre o servidor com `Ctrl+C`.

## Painel privado do emprego

Neste computador, abra **Abrir-Painel-Emprego.bat** na Área de Trabalho. O atalho abre a ficha privada para consulta offline em `.privado/emprego.html`, no projeto `painel-pessoal-privado`. Se mover esse projeto, atualize no lançador o caminho indicado por `PAGINA`.

Para fazer backup da ficha, guarde uma cópia privada da pasta `.privado/` inteira, incluindo os arquivos de consulta. Para restaurá-la, coloque a pasta de volta na raiz do projeto `painel-pessoal-privado`. A pasta é ignorada pelo Git nesse projeto.

Este repositório também tem um protótipo separado em `painel-emprego-local/index.html`, com exemplos fictícios e PDFs de consulta em `painel-emprego-local/referencias/`. Para editar os exemplos, abra o HTML em um editor de texto, registre a fonte, a data da conferência e as pendências, e atualize o resumo no início da página. Para guardar o protótipo, copie sua pasta inteira. Ao restaurá-la, coloque-a na raiz do portfólio para que o HTML encontre o tema e os ícones compartilhados. A pasta fica fora de `static/` e é ignorada pelo Git.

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

As regras estão em [AGENTS.md](AGENTS.md). Os procedimentos estão em [Manutenção](docs/manutencao.md).

## Publicar e manter

O [workflow](.github/workflows/pages.yml) é a sequência que o GitHub Actions executa quando alguém envia um commit para a branch `main`. Se os testes passarem, o GitHub Pages publica apenas a pasta `static/`.
No GitHub, configure **Settings → Pages → Source → GitHub Actions**.
O site usa HTTPS com HSTS e o HTTP redireciona com 301.
A página 404 personalizada fica em `static/404.html`.
Ela usa caminhos absolutos sob `/portfolio/` para funcionar em URLs aninhadas. Ao publicar em outro caminho, ajuste esses caminhos.
A disponibilidade depende do GitHub Pages e não há SLA.
Depois do push, confira a página publicada, a troca de idioma e uma URL inexistente.

Use pt-BR como base factual e sincronize o conteúdo comum nas variantes ativas.
Todas as páginas compartilham `static/assets/css/styles.css` (estrutura em `@layer`) e `static/assets/css/theme.css` (`@layer theme` para personalização visual), com `planejamento.css` como folha complementar nas páginas de Pendências e Roadmap em `static/pt-BR/documentacao/`.
Os guias técnicos e as edições de currículo em `docs/` acompanham o repositório. As páginas de documentação que podem ser abertas no site estão na [gestão do portfólio](static/pt-BR/portfolio-experimental.html#documentacao) e os PDFs distribuídos pelo site ficam em `static/assets/curriculos/`.
A base técnica foi arquivada fora do projeto; o catálogo fica em `docs/referencias/repertorio-tecnico-site/`. Os dados privados ficam em `dados-pessoais/`, `intake/documentos/*`, `intake/preferencias-visuais.md` e `intake/relatorio-extracao-local.md`, ignorados pelo Git.

O acervo anterior foi preservado fora da árvore ativa.
Consulte o [registro histórico](docs/historico/historico.md) para recuperar fontes e históricos.
