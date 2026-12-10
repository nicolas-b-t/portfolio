# Revisões de arquitetura e complexidade de 10/12/2026

## Avaliação da arquitetura

A revisão partiu do checkout `7e22b4d` e examinou a [decisão 0023](../decisoes.md#0023--functional-core-imperative-shell-sem-dependências-área-intake-replicável-e-tema-visual-substituível-themecss), os arquivos mais alterados e o fluxo real de publicação. O GitHub Pages recebe a árvore `static/` após o CI. No checkout avaliado, 59 arquivos HTML passavam na auditoria e seis eram gerados a partir de `content/`, com Início, Projetos e Certificados para cada Variante ativa. A decisão de arquitetura ainda descrevia as quatro páginas da primeira entrega. [Workflow](../../.github/workflows/pages.yml) · [Instruções de geração](../../README.md)

| Área | Evidência da revisão | Proposta inicial |
| --- | --- | --- |
| Perfil Profissional | O conteúdo fictício com `present_label` ausente ou um atalho com destino inexistente passava por `parse_site` e causava `KeyError` na renderização. A página visível e a cópia ATS consultavam dicionários brutos mesmo após a criação do modelo validado. | Dar ao módulo de conteúdo a validação dos campos consumidos pela renderização e concentrar a origem dos fatos usados nas duas saídas. |
| Publicação por Variante | Em memória, marcar `en-US` como suspensa deixou a antiga home inglesa disponível. A auditoria e a checagem de sincronia passaram. | Compartilhar as regras de publicação entre geração e auditoria. |
| Tema Visual | As paletas específicas da home e dos estilos selecionáveis estavam na folha estrutural. A auditoria de tema verificava os tokens de `:root` em `theme.css`. | Concentrar as paletas oficiais no Tema Visual e avaliar seu contraste. |

## Revisão de complexidade e decisão

- **Perfil Profissional.** O recorte aprovado acrescenta dois diagnósticos em `parse_site`, com o campo e a Variante afetada. A ficha de Experiência e a cópia ATS podem migrar juntas para o modelo existente em uma etapa posterior, eliminando as leituras brutas correspondentes no mesmo diff. [Validação de conteúdo](../../src/content/_parse.py)
- **Publicação por Variante.** O build oficial usa o manifesto e a lista que o gerador já mantém. Cada endereço gerenciado de uma Variante suspensa presente em `static/` deve redirecionar para `wip.html` com `noindex`. A edição de redirecionamentos continua manual e visível no Git. O inventário geral de páginas, a remoção automática de arquivos e as mudanças na prévia fictícia ficaram fora do recorte. [Geração](../../src/render/__init__.py) · [Auditoria](../../src/audit.py)
- **Tema Visual.** A reorganização fica para quando houver uma alteração de paleta prevista. A revisão visual deve preservar os seletores e verificar as cores computadas nos estados claro e escuro. A cascata continua a cargo do navegador. [Tema atual](../../static/assets/css/theme.css)

## Verificações da entrega

- Os 39 testes automatizados passaram. As regressões cobrem os diagnósticos da home e a suspensão de `en-US` em uma cópia temporária. O build recusou conteúdo antigo, destino incorreto, destino externo e ausência de uma diretiva válida de `noindex`.
- A auditoria local aprovou 59 arquivos HTML. As seis páginas geradas coincidiram byte a byte com os arquivos versionados, e `git diff --check` passou.
- A rodada de testes manuais fica com o responsável pelo projeto.
