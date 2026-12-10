# Requisitos do site

Escolha o requisito pela tarefa que está mudando. Requisitos funcionais descrevem o que o visitante consegue fazer. Os não funcionais descrevem qualidades como acessibilidade, tempo de carregamento e manutenção. Use o ID para ligar a alteração ao teste correspondente.

Catálogo aceito em 02/11/2026, na fase 02 do [plano](historico/plano-12-fases.md).
O catálogo das fontes normativas históricas fica em `docs/referencias/repertorio-tecnico-site/`; o conteúdo foi arquivado em `_arquivo/site-curriculo-portfolio/2026-11-03/repertorio-tecnico-site/`. As demais fontes são os documentos do projeto e as decisões registradas.
Os requisitos marcados como vigentes descrevem o comportamento atual. O catálogo aceito é a linha de base.
Linha de base aceita em 02/11/2026 no commit `75d5651`.

## 1. Finalidade e escopo

O catálogo registra o que o site precisa entregar e como cada item será verificado.
Ele cobre o site estático em HTML e CSS, a documentação versionada e a publicação no GitHub Pages.
O escopo inicial prioriza `pt-BR`. As outras quatro variantes continuam publicadas e recebem sincronização.
Aceite: 02/11/2026. Não há novos requisitos no momento.

## 2. Partes interessadas e objetivos

Decisão D-23, de 02/11/2026.

| Parte | Papel |
| --- | --- |
| Recrutadores e gestores de contratação | Público principal. |
| Responsável pelo projeto | Aprova escopo, mudanças e aceite. |
| Agente de implementação | Executa, verifica e registra evidência. |
| Visitantes em geral | Leem, imprimem e usam tecnologia assistiva. |
| GitHub | Hospeda o repositório e publica o site. |

Objetivo: apoiar a candidatura a emprego.
Ações esperadas: abrir o currículo, ver os projetos e entrar em contato.

## 3. Fronteira do sistema

Fronteira definida conforme o CPRE §4.1, página 31.

**Dentro da fronteira:** os arquivos HTML e CSS (incluindo `styles.css` e `theme.css`) em `static/`, imagens locais, ícones, dados estruturados em `content/`, área replicável `intake/`, gerador e verificador em Python stdlib (`src/`, `tests/`, `testar-local.bat`), o workflow de publicação e a documentação do projeto.

**Fora da fronteira:** o navegador do visitante, o GitHub Pages, o DNS e o TLS, o Google Drive, o LinkedIn e os sites externos vinculados.

**Fora do escopo inicial:** backend, formulário, blog, analytics, domínio próprio, novas variantes e novas funcionalidades. Decisões D-07 e D-09.

## 4. Glossário

Termos do projeto. As definições gerais seguem o glossário de engenharia de requisitos, versão 2.2.0.

| Termo | Definição |
| --- | --- |
| Variante | Uma das cinco versões linguísticas do projeto: `pt-BR`, `pt-PT`, `en`, `es-419` e `es-ES`. Em 03/11/2026, `pt-BR` e `en` estão ativas; as demais redirecionam para `wip.html`. |
| Página | Um arquivo HTML dentro de uma variante. |
| Cópia estruturada | Seção oculta com os dados do currículo ou dos projetos para leitura automática. |
| Tag | Um item de competência, tecnologia ou qualificação. |
| Subcategoria | Agrupamento dentro de uma categoria de competências. |
| Projeto | Trabalho acadêmico ou profissional com link público. |
| Recomendação | Texto de terceiro publicado com autorização. |
| Publicação | Cópia de `static/` para o GitHub Pages pelo workflow. |
| Linha de base | Estado aprovado do plano e dos documentos. |
| Critério de aceite | Condição observável que permite aceitar o requisito. |
| Operador | O responsável, que decide resoluções e aprovações. |

## 5. Convenções

Cada requisito tem identificador, texto, prioridade, fonte, critério de aceite e situação.
As prioridades são essencial, esperado e opcional.
As situações são: vigente, vigente com lacuna, lacuna, aprovado e não implementado, futuro e parcial.
Critérios qualitativos são avaliados pelo operador, com registro da decisão. Decisão D-31.

As características de qualidade seguem o CPRE §3.8, páginas 29 e 30:

- para um requisito: adequado, necessário, sem ambiguidade, completo, compreensível e verificável;
- para o conjunto: consistente, sem redundância, completo, modificável, rastreável e conforme.

## 6. Requisitos funcionais

| ID | Requisito | Prioridade | Fonte | Critério de aceite | Situação |
| --- | --- | --- | --- | --- | --- |
| FR-01 | O visitante encontra as variantes ativas (`pt-BR` e `en-US`), com `lang` correto e links `hreflang` recíprocos. As demais variantes redirecionam para `wip.html`. | Essencial | RFC 5646; AGENTS.md; auditoria de 02/11/2026; decisão de 03/11/2026. | As páginas ativas declaram o idioma; os links ativos abrem a variante certa; `pt-PT`, `es-419` e `es-ES` redirecionam para `wip.html`; não há link interno quebrado. | Vigente; variantes suspensas em 03/11/2026. |
| FR-02 | Cada variante ativa oferece currículo, galeria, rede, recomendações, projetos e acervo de certificados. | Essencial | AGENTS.md; auditoria de 02/11/2026; decisão de 03/11/2026. | As seis páginas existem em `pt-BR` e `en`, com links nas duas variantes. As demais variantes redirecionam para `wip.html`. | Vigente para `pt-BR` e `en`; traduções suspensas. |
| FR-03 | O conteúdo de `pt-BR` é a base factual das variantes ativas. | Essencial | AGENTS.md; `docs/manutencao.md`; D-23. | Fato alterado em `pt-BR` aparece igual em `en` quando aplicável, ou a divergência está registrada. | Vigente com lacuna; traduções suspensas. |
| FR-04 | A página de projetos lista os trabalhos com link de site e de repositório quando existirem. | Essencial | `static/pt-BR/projetos.html`; auditoria de 02/11/2026. | Cada projeto tem descrição, link e atribuição individual ou de equipe. | Vigente. |
| FR-05 | O visitante acessa e-mail, LinkedIn, GitHub e Currículo Lattes pelos links de contato. | Essencial | `static/pt-BR/index.html`; auditoria de 02/11/2026; inclusão do Lattes em 06/11/2026. | Os quatro links abrem o destino correto; o e-mail abre o cliente de e-mail. | Vigente. |
| FR-06 | A galeria mostra imagens locais com texto alternativo e legenda. | Esperado | AGENTS.md; auditoria de 02/11/2026. | As imagens são locais, têm `alt` e legenda. A miniatura abre a cópia ampliada. As máscaras de privacidade coincidem nas variantes JPEG e WebP. | Vigente. |
| FR-07 | A página de recomendações publica textos autorizados, sem alterar o sentido. | Esperado | D-13; `docs/conteudo-e-fontes.md`. | Cada recomendação tem autor e autorização registrada; o texto preserva o original. | Vigente. |
| FR-08 | Cada página principal oferece os PDFs geral e em padrão LinkedIn no seu idioma. | Esperado | [Edição 2026-12-02](curriculos/CV-NicolasBt-2026-12-02/README.md). | Os quatro links de download correspondem ao manifesto. Os endereços diretos das edições anteriores continuam disponíveis. | Vigente. |
| FR-09 | A cópia estruturada oculta mantém os mesmos dados da tela. | Esperado | `docs/manutencao.md`; auditoria de 02/11/2026. | Os dados conferem; a cópia não aparece na tela nem na impressão. | Vigente. |
| FR-10 | As competências mantêm três categorias, com subcategorias, uma tag por item e níveis preservados. | Essencial | AGENTS.md; `dados-pessoais/fontes/competencias-declaradas.json`. | Três categorias; subcategorias coerentes; níveis de suporte, fibra e inglês preservados. Subcategoria com 9 ou mais tags exibe quatro âncoras e um `details` fechado; a soma das tags visíveis e expansíveis iguala a cópia oculta. | Vigente; âncoras e `details` desde 11/11/2026 (decisão 0009); gestão de projetos, finanças e ferramentas Microsoft separados em 17/11/2026 (decisões 0012 e 0013). |
| FR-11 | A raiz apresenta as variantes ativas e leva à escolhida. | Esperado | `static/index.html`; auditoria de 02/11/2026; decisão de 03/11/2026. | A raiz lista `pt-BR` e `en`; cada link abre a variante correspondente; as demais são indicadas como em preparação. | Vigente; duas variantes ativas. |
| FR-12 | A impressão mostra o conteúdo e oculta menus e cópia estruturada. | Esperado | `static/assets/css/styles.css`; auditoria de 02/11/2026. | A impressão mostra as seções; a cópia oculta não aparece; não há corte de conteúdo. | Vigente. |
| FR-13 | O site tem página 404 no mesmo estilo, com retorno ao início. | Opcional | D-17; documentação do GitHub Pages (EXT-02). | A página abre no lugar do erro padrão em URLs de qualquer profundidade; mantém `lang`, estilo e link de retorno. | Vigente; caminhos corrigidos em 03/11/2026. |
| FR-14 | A estrutura aceita novas variantes sem duplicar CSS ou workflow. | Opcional | D-07; AGENTS.md. | Uma variante nova usa o mesmo CSS e o mesmo workflow; `pt-BR` está concluído antes. | Futuro. |
| FR-15 | O currículo em pt-BR apresenta um perfil SFIA compacto, com 5 a 7 habilidades, nível e evidência, sem certificação. | Esperado | SFIA 9; D-34; `docs/competencias.md`. | O bloco lista as habilidades publicadas; cada nível tem evidência; não há logo, selo ou descrição oficial copiada; a cópia oculta confere; a seção é um `details` nativo, inicia fechada e pode ser aberta; a impressão usa uma cópia estática com título e cartões. | Vigente; publicado em 02/11/2026, níveis revisados em 03/11/2026. |
| FR-16 | A página de projetos e pesquisas identifica as publicações acadêmicas e seus vínculos. | Esperado | [Requisitos no site](../static/pt-BR/documentacao/requisitos.html#FR-16). | A ficha informa tipo, ano, título, crédito, veículo e DOI ou link, com relação ao projeto quando aplicável. | Vigente. |
| FR-17 | O visitante abre o comprovante de uma ficha do perfil no idioma selecionado. | Esperado | [Guia do acervo](certificados.md). | A ficha vinculada leva ao item correto. O item apresenta miniatura com texto alternativo, cópia ampliada e link de verificação quando cadastrado. As duas variantes usam os mesmos arquivos WebP. | Vigente em `pt-BR` e `en`. |

## 7. Requisitos não funcionais

| ID | Requisito | Prioridade | Fonte | Critério de aceite | Situação |
| --- | --- | --- | --- | --- | --- |
| NFR-01 | O site busca o nível AA da WCAG 2.2, sem declarar conformidade. | Essencial | WCAG 2.2; D-23. | Teclado, foco visível, nomes acessíveis, contraste, 320 CSS px, zoom, temas e impressão verificados por tipo de página. | Parcial; auditoria pendente. |
| NFR-02 | O site não usa JavaScript, formulário, iframe ou rastreador. | Essencial | AGENTS.md; D-09. | Zero `<script>`, `<form>`, `<iframe>`, `style=` e código de analytics. | Vigente. |
| NFR-03 | O site usa recursos locais e fontes do sistema. | Essencial | AGENTS.md; auditoria de 02/11/2026. | Nenhum recurso de fonte, imagem ou script é carregado de servidor externo. | Vigente. |
| NFR-04 | O desempenho é avaliado por teste empírico, com economia de recursos. | Essencial | D-08; R07. | O teste fica registrado; não há meta numérica inventada. | Vigente. |
| NFR-05 | A página funciona de 320 pixels CSS até uma tela ampla, sem rolagem horizontal na página inteira. | Essencial | WCAG 2.2 e auditoria de 02/11/2026. | A 320 pixels CSS, confira que o conteúdo continua legível. Se a faixa de atalhos rolar lateralmente, confira que todos os links continuam alcançáveis e que a página não se move para os lados. | Vigente. |
| NFR-06 | O site respeita tema claro, tema escuro, impressão e `prefers-reduced-motion`. | Esperado | `static/assets/css/styles.css`; AGENTS.md. | As quatro condições funcionam nas páginas conferidas. | Vigente. |
| NFR-07 | O HTML é semântico, com hierarquia de títulos e um `h1` por página. | Essencial | HTML Living Standard; AGENTS.md. | Cada página tem um `h1`; a hierarquia não salta níveis sem motivo; o HTML passa em uma validação declarada e registrada. | Parcial; validação pendente. |
| NFR-08 | A publicação usa permissões mínimas, ações fixadas e nenhum segredo no repositório. | Essencial | NIST SSDF 800-218; auditoria de 02/11/2026. | Workflow com `contents: read`; ações por SHA; nenhum segredo; 2FA concluído; alterações na `main` autorizadas. | Vigente. O responsável confirmou o encerramento de [PR-04](../static/pt-BR/documentacao/pendencias.html#protecao-main) em 24/11/2026. |
| NFR-09 | O site não usa cookies nem analytics e mantém os dados publicados como estão. | Essencial | D-12; auditoria de 02/11/2026. | Nenhum cookie ou analytics; dados publicados conforme a decisão; dados sensíveis só em cópia local. | Vigente. |
| NFR-10 | O projeto mantém CSS compartilhado (`styles.css` e `theme.css`), documentação indexada, `CHANGELOG`, geração determinística sem pacotes externos e validação automatizada no CI. | Esperado | AGENTS.md; D-11; Decisão 0023. | CSS comum sem cópias por idioma; documentos ligados no índice; `CHANGELOG` atualizado; `unittest`, `src.cli validate` e `src.cli build --check` passando no CI. | Vigente (atualizado pela decisão 0023 e encerramento de [PR-10](../static/pt-BR/documentacao/pendencias.html#verificacoes-automatizadas)). |
| NFR-11 | O site funciona nos navegadores atuais e em celular. | Esperado | D-23; R06; Q3. | Ensaio em LibreWolf e em navegador atual; limitação registrada quando não houver cobertura. | Parcial; ensaio no LibreWolf e registro anterior no Chromium. |

## 8. Rastreabilidade

A tabela acima é a matriz de rastreabilidade, conforme o CPRE §6.6, página 43.
Cada linha liga requisito, fonte, critério de aceite e situação.
O identificador não muda quando o texto é ajustado. Uma mudança de sentido cria um identificador novo ou registra a versão.

## 9. Fora do escopo

- Blog, formulário de contato, analytics e domínio próprio.
- Backend, banco de dados, JavaScript em produção e framework web (a geração e auditoria locais/CI usam apenas Python 3 stdlib em `src/`, decisão `0023`).
- Tradução de novas páginas antes de concluir `pt-BR`.
- Declaração de conformidade com norma ou certificação.
- Uso de ISO 31000 ou LGPD como fundamento, pois a base local não os contém.
- Publicação de níveis SFIA ou work roles NICE sem evidência e aprovação; ambos são referências externas, não certificação.

## 10. Verificação e limites

A verificação de 02/11/2026 está resumida em [Padrões técnicos](historico/padroes-tecnicos.md), §14.
Ela cobriu 23 arquivos HTML, 45 imagens com `alt`, links internos, âncoras e o workflow de publicação.

Limites:

- Não houve ensaio com leitor de tela nem validação externa de acessibilidade.
- A conferência de links não prova que o destino externo continua disponível.
- O catálogo foi aceito em 02/11/2026 e é a linha de base. A implementação de itens parciais continua pendente.
- A página 404 e o `CHANGELOG` foram criados em 02/11/2026.

## 11. Pendências

Revisão de 27/11/2026: a série de seis propostas visuais está implementada para avaliação, conforme a decisão 0022. A inspeção cobriu Chromium, temas, quatro larguras, teclado, HTML, links, contraste automático e impressão. A escolha de uma direção pertence ao responsável. Ensaios com leitor de tela e outros navegadores continuam pendentes; não há declaração de conformidade.

Revisão de 08/12/2026: concluídas as ondas 0–3 da [decisão 0023](decisoes.md#0023--functional-core-imperative-shell-sem-dependências-área-intake-replicável-e-tema-visual-substituível-themecss) com núcleo em Python sem dependências (`src/`), área `intake/`, dados em `content/` e `content/sample/`, tema isolado em `theme.css`, lançador desktop (`testar-local.bat`), automação bloqueante no CI (`PR-10`) e template reutilizável (`PR-11`), com deploy verificado no GitHub Actions (`#48116222024`).

As tarefas técnicas vigentes, as comprovações de habilidades e os itens resolvidos estão na [página de pendências](../static/pt-BR/documentacao/pendencias.html).
O [roadmap](../static/pt-BR/documentacao/roadmap.html) reúne os marcos do projeto e a sequência proposta para o trabalho restante.
