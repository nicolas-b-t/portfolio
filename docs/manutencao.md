# Manutenção do portfólio

Se é sua primeira manutenção, comece pelo [roteiro da primeira alteração](../README.md#primeira-alteração). Depois, localize o tipo de mudança neste guia e use a lista de testes antes de entregar.

Este é o guia operacional.
As regras gerais estão em [AGENTS.md](../AGENTS.md), a linguagem ubíqua está em [GLOSSARY.md](../GLOSSARY.md) e a área de entrada replicável está em [intake/README.md](../intake/README.md).
A arquitetura em adoção incremental (ondas 0–3, decisão `0023`) está documentada em [Arquitetura formal](documentacao-formal/arquitetura.md).
As tarefas em aberto estão em [Pendências](../static/pt-BR/documentacao/pendencias.html).
O registro histórico está em [Histórico](historico/historico.md).

## Conteúdo e idiomas

Use português do Brasil como base dos fatos comuns. Para as páginas principais, edite os dados em `content/` e regenere com `python -m src.cli build`. O HTML gerado em `static/` serve para conferir o resultado. Nas prévias e páginas de documentação, edite o HTML em `static/` diretamente.
Estado atual: somente `pt-BR` e `en` são publicados. As pastas `pt-PT`, `es-419` e `es-ES` redirecionam para `static/wip.html` até a conclusão da base e da tradução.
Quando a base pt-BR estiver concluída, atualize as traduções e reative os links de idioma.
Cada variante ativa mantém `index.html`, `galeria.html`, `rede.html`, `recomendacoes.html`, `projetos.html` e `certificados.html`.
As homes de `pt-BR` e `en` adotam a estrutura do perfil experimental, com barra de acesso rápido e detalhes que se abrem na própria página.
Use inglês norte-americano em `en/`, com `lang` e `hreflang` definidos como `en-US`.
Em `es-419`, preserve a redação para o público sul-americano quando a variante for reativada.

Confira as [fontes e atribuições](conteudo-e-fontes.md) antes de alterar competências, cargos, projetos ou formação.
Preserve as três categorias de competências e suas subcategorias.
Use uma tecnologia, competência ou qualificação por tag.
Mantenha observações de nível para suporte técnico, fusão de fibra e inglês.
Registre outras limitações nas descrições e na formação.
Em subcategoria com 9 ou mais tags, escolha quatro âncoras entre as tags existentes e mantenha as demais no `details`, em ordem alfabética.
As âncoras não se repetem na lista expandida. Reavalie a escolha ao acrescentar ou retirar tags.

A cópia oculta `dados-curriculo` deriva dos dados públicos da página.
Ela não é uma entrada independente para ampliar qualificações.
Confira a coerência entre a página, o bloco oculto e a [lista de consulta](listas-de-tags/README.md).
Os aliases auxiliam consultas específicas; não garantem reconhecimento por todos os ATS.

### Painel das homes em `pt-BR` e `en`

As páginas oficiais `pt-BR/index.html` e `en/index.html` abrem com o painel `section.hero.panel`.
Mantenha no painel as três portas e os seis atalhos de competência. Tanto em `pt-BR` quanto em `en`, o painel destaca dois cartões de projeto (Optigrow e SGCS).
Cada cartão de `pt-BR` repete uma frase do cartão correspondente em `projetos.html`; ao alterar a ficha, sincronize o painel.
Os seis atalhos apontam para os `h4.skill-subheading` de cada idioma. Em pt-BR, use `gestao-projetos`, `trafego-pago`, `sistemas-operacionais`, `programacao-dados`, `redes` e `suporte-ti`. Verifique que a navegação por fragmento abre a categoria recolhida e revela o destino.
Evite números fixos no painel. Use uma contagem apenas se ela for calculada a partir dos dados que o painel exibe.
Na impressão, os atalhos e os cartões ficam ocultos; a identidade e as seções completas continuam impressas.

Nas duas variantes ativas, os cartões em destaque e as categorias da seção Projetos apontam para as fichas correspondentes em `projetos.html`. Preserve as âncoras públicas anteriores, como `#habilidades` e `#projects`.
Mantenha a barra fixa com uma linha de atalhos. Em tela estreita, a faixa rola para os lados e mantém os rótulos completos. A marca de seção segue o fragmento da URL. Os cartões de experiência e curso compartilham a altura por linha e exibem inicialmente dois itens, com expansão no mesmo endereço.

### Perfil experimental

Cada variante ativa reúne todas as seções em `perfil-experimental/index.html`. O rodapé da home em pt-BR leva ao menu experimental. O rodapé em en leva à prévia no mesmo idioma. Os endereços das antigas páginas de detalhes encaminham para a seção correspondente na mesma variante.

Use os registros da home, dos projetos e de [Conteúdo e fontes](conteudo-e-fontes.md) para sincronizar as prévias nos dois idiomas. Mantenha `noindex` nas prévias e nos redirecionamentos. O seletor de idioma abre o perfil equivalente. A organização das seções segue a [estrutura de perfil documentada pelo LinkedIn](https://www.linkedin.com/help/linkedin/answer/a564064?lang=pt-BR).

As prévias registram as versões experimentais. Exiba as três categorias de competências recolhidas. Em cada experiência, exiba cargo, empresa, período e local antes do controle de atividades. Use os controles da própria página para exibir a lista restante de experiências e de cursos.

Nas prévias, o cabeçalho leva à página principal do mesmo idioma. As páginas principais adotam o leiaute da prévia e continuam geradas a partir de `content/`. A mudança de experiência deve aparecer nos dois idiomas, na ficha e na cópia estruturada das páginas principais e no destaque quando for a atuação atual. Mantenha os botões de currículo e rede, os cartões de visão geral e os projetos em destaque. Em tela pequena, os atalhos de visão geral vêm antes do aviso de uso de IA. Em desktop, o aviso fica ao lado da apresentação. Preserve o texto completo e os ícones nos dois idiomas.

Use a abertura para dar uma visão de conjunto antes da rolagem. Inclua identidade, atuação atual, caminhos para experiência, competências e formação, atalhos técnicos e projetos em destaque. Aponte os links para as seções da própria página quando os detalhes estiverem no perfil experimental.

## Redação

Aplique os princípios da ASD-STE100, edição 9, aos textos autorais do projeto.
As regras gerais estão em [AGENTS.md](../AGENTS.md).
O responsável preserva a referência inglesa na cópia pessoal por restrição de reprodução.
Ela não acompanha clones.
Consulte [a origem e as condições](referencias/manifestos/asd-ste100.json).

### Escrever e revisar

1. Identifique o leitor e a finalidade do texto.
2. Escolha um termo preciso para cada conceito.
3. Use o mesmo termo nas ocorrências seguintes.
4. Prefira voz ativa e verbos diretos.
5. Identifique quem realiza cada ação.
6. Use o passado para atividades concluídas.
7. Use o presente para atividades atuais.
8. Apresente uma ação por frase de instrução.
9. Coloque a condição necessária antes da ação.
10. Revise instruções com mais de 20 palavras.
11. Revise descrições com mais de 25 palavras.
12. Apresente um assunto por parágrafo.
13. Limite cada parágrafo a seis frases.
14. Separe instruções, informações e resultados.
15. Explique siglas quando o contexto não esclarecer seu significado.
16. Preserve datas, qualificações e limites das fontes.
17. Use pontos para separar frases na prosa.
18. Revise clareza e precisão manualmente.

Nas tags, use uma tecnologia, competência ou qualificação por item.
Separe conceitos independentes. Preserve nomes oficiais que formem uma unidade.
Use “habilidade, observação” somente para suporte técnico, fusão de fibra e inglês.
Preserve outras limitações nas descrições e nos dados da formação.
Preserve identificadores técnicos como SC/APC e N1/N2.
Nomes oficiais e identificadores exigem análise contextual na contagem de palavras.
Uma contagem automática por espaços serve apenas para triagem.

### Revisar a compreensão do leitor

1. Identifique quem realiza a ação e o objeto dessa ação.
2. Troque nomes internos de equipes por funções compreensíveis, quando confirmadas.
3. Explique o contexto de palavras genéricas como materiais, serviços e sistemas.
4. Preserve termos técnicos necessários à identificação da atividade.
5. Distinga repetição útil de informação que não acrescenta fatos.
6. Confirme detalhes antes de tornar uma atividade mais específica.
7. Não substitua uma ação declarada por inspeção ou auditoria sem evidência.

As revisões anteriores estão preservadas no [registro histórico](historico/historico.md).
As orientações não substituem testes de compreensão com os leitores.
Os limites numéricos de frases são uma política editorial do projeto.

### Inglês norte-americano

Use inglês norte-americano nos textos autorais da versão en, inclusive nas tags, nos controles de expansão e nos textos alternativos das imagens.
A pasta `en/` permanece igual. Use `en-US` para identificar as páginas e os links dessa versão.
Preserve os idiomas originais dos títulos oficiais de cursos e das citações.

| Forma britânica | Forma adotada |
| --- | --- |
| Fibre-optic | Fiber optic |
| Fibres | Fibers |
| Modelling | Modeling |
| Organisation | Organization |
| Organised | Organized |
| Optimisation | Optimization |
| Analysed | Analyzed |
| Prioritise | Prioritize |
| Licence | License |
| Programme | Program |

Preserve qualificações como learner e os níveis de suporte ao revisar as tags.
Não altere nomes oficiais, documentos recebidos ou resultados históricos para aplicar esta preferência editorial.
A grafia escolhida não garante reconhecimento por todos os sistemas ATS.

### Revisão editorial e acessibilidade

Antes de publicar um texto, confira:

- um termo para cada conceito;
- variações de ATS apenas quando houver justificativa registrada;
- frases de descrição com no máximo 25 palavras;
- grafia norte-americana em `en/`;
- nomes oficiais, datas e níveis preservados;
- texto alternativo e nome compreensível para links e controles;
- teclado, foco, contraste, 320 CSS px, zoom, temas e impressão.

Registre cada achado na lista de [Pendências](../static/pt-BR/documentacao/pendencias.html#tecnicas).
Não declare conformidade com a WCAG ou com o STE100.

### Limites

A adaptação preserva a gramática portuguesa.
Ela não constitui tradução oficial ou certificação STE.
O dicionário inglês não define palavras aprovadas em português.
Preserve documentos oficiais, licenças, fontes recebidas e citações literais.
Não corrija os erros de uma amostra de avaliação dentro da citação original.
Aplique a revisão aos comentários e às instruções que escrevemos sobre essas fontes.

## Páginas de projetos

A página `static/pt-BR/projetos.html` reúne os projetos, as publicações e a cópia estruturada.
A página principal mantém o botão “Projetos e pesquisas” (“Projects and research” em `en`), os links dos destaques, o acesso no rodapé e uma referência no resumo oculto.
A versão em inglês (`static/en/projetos.html`) tem a mesma estrutura de projetos e publicações. As variantes suspensas seguem em preparação.

Para editar, use a página de projetos e confira a cópia estruturada, as atribuições em [Conteúdo e fontes](conteudo-e-fontes.md#projetos) e as listas de consulta.
A impressão da página principal mostra o currículo. A página de projetos permite imprimir as fichas e as publicações.
Os PDFs V3 permanecem edições históricas.
Evidência e limites: [Histórico](historico/historico.md).

A página oficial apresenta objetivo, contribuição e resultado, seguidos de palavras-chave e dos links do projeto.
Use um bloco expansível para competências, tecnologias e detalhes de contexto. Preserve a lista completa e confira a impressão.
Em Publicações, informe tipo e ano, título, veículo ou instituição, resumo breve e DOI ou link de repositório.

## Recomendações

Use `recomendacoes.html` para divulgar projetos, iniciativas, livros e recursos selecionados pelo responsável.
A página `rede.html` mantém os agradecimentos às pessoas da rede.
Em Agradecimentos, dê a cada perfil real uma âncora estável. Publique Professores e orientadores somente quando houver nomes, vínculos e motivos de agradecimento confirmados.
Preserve o acesso às recomendações pelo menu, pela seção Contato e pelo rodapé da página principal.
O acesso junto aos contatos fica oculto na impressão do currículo.

Crie categorias somente quando houver indicações. Não publique seções vazias ou itens de exemplo.
Cada indicação usa um cartão com título, descrição curta e link descritivo para a fonte.
Nos livros, preserve o título oficial e identifique a autoria e a edição quando informadas.
Acrescente motivos pessoais para recomendar um item somente quando o responsável os fornecer.
Confira a fonte e registre o contexto em [Conteúdo e fontes](conteudo-e-fontes.md).
Traduza o conteúdo comum nos idiomas ativos e confira os links de troca de idioma.
Quando as demais variantes forem reativadas, retome a tradução a partir da base pt-BR.
Prefira o destino no idioma da página quando houver uma tradução disponível.

## Cursos e currículos

A página mantém duas cópias de tela e impressão dos cursos, além do resumo estruturado.
Quando um curso mudar, atualize suas ocorrências nos idiomas ativos.
Preserve títulos oficiais, instituições, datas, cargas horárias e atributos de idioma.
Confira cada curso uma única vez na impressão, com o controle recolhível aberto e fechado.
As cargas horárias e a origem das datas estão em [Cursos](conteudo-e-fontes.md#cursos-complementares).

Os [PDFs da edição 2026-12-02](curriculos/CV-NicolasBt-2026-12-02/README.md) estão disponíveis no menu de download das páginas principais pt-BR e en. Consulte o [índice de currículos](curriculos/README.md) para acessar as edições arquivadas. Cada edição é revisada e exportada separadamente.
Ao gerar uma nova edição, confira o conteúdo, a extração textual, as margens e a paginação do DOCX e do PDF.
Na edição 2026-11-04, o modelo com barra lateral usa o identificador `padrao-linkedin`. As cópias com o nome anterior em `static/assets/curriculos/` atendem aos links diretos já divulgados. Confira no manifesto se ambas apontam para o mesmo PDF.
Atualize o manifesto da edição e mantenha somente os arquivos necessários.
Os DOCX V3 estão na [pasta de currículos no Drive](https://drive.google.com/drive/folders/1v7H0YOlGlE_R9osngevcE5LquYOzcIDI). Os rascunhos DOCX do V4 ficam em `docs/curriculos/cvs-legados/v4/`, versionados com o PDF e o manifesto.

## Acervo e galeria de trabalho

Para adicionar ou revisar um comprovante, siga o [guia do acervo](certificados.md). O perfil aponta para o item no mesmo idioma, e as duas páginas usam as mesmas cópias públicas em WebP.

A galeria Realfort usa miniaturas e imagens ampliadas em JPEG e WebP. Ao ocultar um dado, aplique a mesma máscara às quatro variantes da foto, mantenha uma cópia original em área privada e confira o resultado em português e inglês. Veja a [revisão publicada da galeria](../static/pt-BR/documentacao/evolucao.html#galeria-realfort).

## HTML, CSS e publicação

### Série experimental de apresentação

O menu `pt-BR/experimentais.html` leva ao [Laboratório de identidades visuais](../static/pt-BR/estudos-visuais.html). Os estudos 01 a 06 usam as páginas `estudo-*.html` em português (decisão 0022). O estudo 07 abre diretamente `perfil-experimental/index.html` em português ou inglês. Mantenha `noindex`, os links de comparação, os downloads existentes e o retorno à versão atual.

Em `theme.css`, a amostra `.lab-editorial` compartilha as cores e a tipografia com os dois perfis `.profile-editorial`. Em `styles.css`, mantenha a composição da amostra restrita ao laboratório. Confira os links dos dois idiomas, a volta a `estudos-visuais.html#editorial` e a sequência Construtivismo → Editorial → Minimalismo.

Os efeitos do estudo 07 ficam em `.profile-editorial`, sob `@media screen and (prefers-reduced-motion: no-preference)`. Confira a abertura, os atalhos do painel e os controles de currículo, atividades, listas e competências. Com movimento reduzido, o foco continua visível e as setas acompanham o estado de `details` imediatamente. Teste a alternância com Enter e Espaço e o acesso aos dois PDFs com Tab.

Os seis estudos originais usam `styles.css`, com regras restritas a `.lab-page` e classes `lab-*`. Não aplique seus estilos às homes oficiais. Ao atualizar experiência, competências, projetos ou PDFs da base, confira as seis cópias experimentais. As competências preservam as três categorias e todas as subcategorias. Cada categoria usa um `details` nativo. A formação é um resumo com acesso à fonte completa. SFIA e NICE remetem à página oficial.

Confira teclado, temas, reflow, impressão com detalhes abertos e fechados e links relativos antes de publicar. A adoção de uma proposta como principal depende de novo pedido do responsável. A validação de 27/11/2026 está registrada na decisão 0022.

Os seis estudos originais, os dois perfis experimentais e as duas páginas de planejamento têm uma barra que acompanha a rolagem. Em tela estreita, os atalhos ficam em uma linha com rolagem horizontal e rótulos completos. Em cada perfil experimental, o atalho marcado segue o fragmento da URL, como `#experiencia`. Rolar a página à mão não troca a marca. Ao alterar a barra, teste Tab, Shift+Tab, as setas, links diretos e o botão Voltar. O título de destino deve aparecer abaixo da barra.

### Regras comuns

Todas as páginas usam `static/assets/css/styles.css`.
Calcule os caminhos relativos conforme a profundidade de cada página. A página 404 é a exceção: usa caminhos absolutos sob `/portfolio/` para funcionar em URLs aninhadas.
Preserve fontes do sistema, recursos locais e as imagens WebP/JPEG em `static/media/realfort/`.
Mantenha as páginas publicadas em HTML e CSS, sem JavaScript, backend, frameworks ou rastreadores. O Python gera as páginas principais, de projetos e de certificados em português e inglês antes da publicação.

Convenções de HTML:

- UTF-8 e `lang` correto em cada página.
- `hreflang` recíproco entre as variantes ativas.
- Elementos semânticos: `header`, `nav`, `main`, `section`, `footer`.
- Um `h1` por página e hierarquia sem saltos.
- Caminhos relativos, exceto na página 404.
- Sem `style` embutido, `<script>`, `<form>` ou `<iframe>`.
- Toda imagem tem `alt`; a galeria usa `figure` e `figcaption`.
- A cópia estruturada usa `hidden` e dados iguais aos da tela.

Convenções de CSS:

- Um arquivo comum, com classes descritivas em kebab-case.
- Propriedades customizadas para cores e medidas.
- Media queries por largura, tema e impressão.
- Foco visível, contraste e `prefers-reduced-motion`.
- Sem framework e sem pré-processador.

### Padrão de HTML e modelos

A norma de montagem da página principal está em [Padrão de HTML](padrao-html.md). Os modelos para copiar estão em [modelos](modelos/README.md).
Nas páginas geradas, altere primeiro `content/`. Use os modelos para entender o resultado. Em HTML manual, copie apenas a seção necessária, preencha `{{CAMPO}}` e apague os blocos `OPCIONAL` sem fonte. Confira que o mesmo fato aparece na tela, no bloco estruturado e na impressão quando ela tiver versão própria.
Campo sem fonte confirmada é omitido por inteiro, na tela e na cópia oculta. Não escreva "não informado".
Ordem das experiências: data de término decrescente, com a experiência atual primeiro. Competências: âncoras na ordem aprovada e demais tags alfabéticas dentro do `details`. Cursos: data de conclusão decrescente dentro da subcategoria.

Antes de mudar a estrutura do site, consulte [Decisões](decisoes.md).
Uma decisão estrutural nova exige uma decisão registrada.

### Ícones Lucide em pt-BR e en

A pasta `static/assets/icons/` armazena 28 SVGs da biblioteca Lucide Icons (usados como fonte para os `data:image/svg+xml` embutidos em `styles.css`).
A licença com a lista de ícones derivados do Feather está em `static/assets/icons/LICENSE.txt`.
O arquivo `LICENSE` é a cópia genérica recebida.
O CSS comum alimenta os ícones por `[data-icon]::before` com `background-color: currentColor` e `mask`.
`data-icon` é utilizado nas páginas ativas de `static/pt-BR/` e `static/en/`.
Não altere os blocos ocultos de extração nem as demais variantes sem decisão.

### Servidor local

Execute na raiz (no Windows, também funciona por clique duplo em `testar-local.bat` ou no atalho do Desktop):

```sh
python3 -m src.cli serve
```

Para testar o template com dados fictícios ou regenerar antes de abrir, use `--sample` ou `--rebuild`. O comando abre `http://127.0.0.1:8001/pt-BR/index.html` com suporte a `/portfolio/` e `404.html`.
Confira links, âncoras, troca de idioma, CSS, favicon e páginas afetadas.
Para mudanças visuais, confira teclado, foco, contraste, telas pequenas, zoom, temas e impressão.
Diferencie inspeção de código de ensaio em navegador.

### Publicação

O workflow `.github/workflows/pages.yml` executa o job bloqueante `verify` (`python3 -m unittest -v`, `python3 -m src.cli validate` e `python3 -m src.cli build --check`) antes de publicar somente `static/` após push em `main`.
No GitHub, a origem de publicação deve ser GitHub Actions.
As permissões mínimas são `contents: read`, `pages: write` e `id-token: write`.

## Serviço

O site é publicado em `https://nicolas-b-t.github.io/portfolio/`.
O HTTP redireciona para HTTPS com 301; o HSTS cobre cerca de um ano.
A página 404 fica em `static/404.html` e responde com status 404.
O cache é de 600 segundos; a publicação pode levar alguns minutos.
A troca de idioma não é automática; o visitante escolhe na raiz.

Depois do push, confira a raiz, o redirecionamento, a 404 e a troca de idioma.
Não há SLA nem monitoramento contínuo. Incidente: resposta em até um dia.

## Qualidade e testes

### Antes de publicar

- Execute `python3 -m unittest -v`, `python3 -m src.cli validate` e `python3 -m src.cli build --check`.
- Confira o requisito ou a decisão que autoriza a mudança.
- Verifique HTML, links internos e âncoras.
- Confira as variantes afetadas.
- Em mudança visual, verifique teclado, foco, contraste, 320 CSS px, zoom, temas e impressão.
- Confira nomes acessíveis, texto alternativo, ARIA mínimo e leitor de tela quando possível.
- Em mudança de conteúdo, confira a cópia estruturada e a impressão.
- Confira que nenhum marcador `{{` permanece em `static/`.
- Confira que a soma das tags visíveis com as listas expansíveis é igual à da cópia oculta. No perfil experimental e nas seis propostas, confira se a impressão inclui competências e atividades que estavam recolhidas na tela.
- Execute `git diff --check`.
- Atualize o [histórico de mudanças](../CHANGELOG.md), as [Pendências](../static/pt-BR/documentacao/pendencias.html), o [Roadmap](../static/pt-BR/documentacao/roadmap.html) e os requisitos afetados. Registre separadamente o que foi testado localmente e o que foi conferido na página publicada.

### Definition of Done

Uma mudança termina quando todos os itens aplicáveis estão atendidos.

| Área | Critério |
| --- | --- |
| Autorização | Pedido e aprovação registrados. |
| Escopo | Arquivos e páginas afetados identificados. |
| Conteúdo | Fatos com fonte; variantes sincronizadas ou lacuna registrada. |
| Estrutura | HTML semântico, títulos, links internos e âncoras conferidos. |
| Acessibilidade | Teclado, foco, contraste, 320 CSS px, zoom, temas e impressão conferidos quando aplicável. |
| Cópia oculta | Dados iguais aos da tela; ausente na impressão. |
| Publicação | Workflow e permissões conferidos; página publicada aberta. |
| Documentação | Requisitos, este guia e `CHANGELOG` atualizados. |
| Texto | `git diff --check` limpo. |
| Qualidade | Critérios qualitativos avaliados pelo responsável. |

### Defeitos

Registre identificador, data, título, ambiente, contexto, passos, resultado esperado, resultado obtido, severidade, prioridade, situação, causa, correção e verificação.

Severidade: S1 bloqueia o uso; S2 afeta conteúdo ou acesso relevante; S3 afeta documentação ou apresentação; S4 é cosmético.
Prioridade: P1 corrige antes de publicar; P2 corrige na mesma fase; P3 entra no backlog; P4 pode ser aceito.
Fluxo: aberto, em análise, corrigido, em confirmação, fechado.

## Segurança

Controles atuais:

- O responsável confirmou em 24/11/2026 a conclusão do 2FA e da proteção da `main` ([PR-04](../static/pt-BR/documentacao/pendencias.html#protecao-main)).
- Apenas o responsável é administrador; alterações na `main` exigem autorização.
- Workflow com permissões mínimas e ações fixadas por SHA.
- Nenhum segredo no repositório.
- `dados-pessoais/`, `intake/documentos/*`, `intake/preferencias-visuais.md`, `intake/relatorio-extracao-local.md` e a base local fora do Git.
- Licença dos ícones preservada.
- Backups: RAR da v1 e base técnica arquivada em `_arquivo/`. A [cópia externa](../static/pt-BR/documentacao/pendencias.html#copia-externa) está pendente.
- Página 404 publicada.
- Verificação automatizada no CI e estrutura de template reutilizável entregues ([PR-10](../static/pt-BR/documentacao/pendencias.html#verificacoes-automatizadas) e [PR-11](../static/pt-BR/documentacao/pendencias.html#template-reutilizavel)).
- Sem teste de intrusão, análise de dependências ou auditoria externa.

### Incidente

**Detecção:** commit não reconhecido, alteração visual, falha de TLS, link malicioso ou relato de terceiro.

**Contenção:** reverter o commit suspeito com `git revert`; despublicar o site se o conteúdo estiver exposto; encerrar sessões e trocar a senha; revogar tokens e chaves.

**Erradicação:** identificar a via de acesso, corrigir a causa e ativar o 2FA.

**Recuperação:** publicar a partir de um commit conhecido e conferir as páginas.

**Comunicação:** informar o responsável em até um dia.

**Registro:** anotar causa, ações, commits e verificação no `CHANGELOG`.

## Mudanças

1. Descreva o pedido, a finalidade e a fonte.
2. Analise o impacto nas variantes, páginas, links, acessibilidade, impressão e documentos.
3. Obtenha autorização do responsável antes de alterar conteúdo ou site.
4. Faça uma mudança pequena, com um propósito.
5. Verifique HTML, links internos e temas; acrescente as verificações da área afetada.
6. Use mensagem de commit clara, com o motivo.
7. Registre no `CHANGELOG.md` e atualize a situação em [Pendências](../static/pt-BR/documentacao/pendencias.html).
8. Depois do push, confira a página publicada.

Reversão: use `git revert` em até cinco commits.
Não reescreva o histórico da `main`.
Registre o motivo e o resultado.
Acima de cinco commits ou em caso de conflito, pare e peça decisão ao responsável.

## Organização

Use `Get-ChildItem -Recurse -Depth 3 -Force | Where-Object { $_.FullName -notmatch '\\\.git\\' }` para revisar a estrutura antes e depois de reorganizações.
Mantenha regras gerais em `AGENTS.md`, instruções práticas neste guia e fontes em `docs/referencias/`.
Preserve uma síntese vigente por assunto.
Não acrescente planos, caches, saídas brutas ou clones de terceiros à árvore ativa.
Antes de retirar uma fonte necessária, preserve origem, licença e forma de recuperação.
O [histórico](historico/historico.md) identifica o acervo anterior e sua recuperação.
O [índice](README.md) classifica os documentos.

Ao concluir, execute `git diff --check` e informe as verificações e suas limitações.
