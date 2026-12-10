# Processos do projeto

Este guia mostra como propor, verificar e registrar uma mudança. Nos diagramas, siga as setas da esquerda para a direita. Códigos como G0 e G1 indicam pontos em que se decide se o trabalho pode avançar.

> DOC-PRC-01 · versão 1.1 · situação: vigente · base: b30404a · revisão: 2026-12-08 · responsável: operador

## 1. Objetivo e escopo

Este documento descreve os processos de mudança, publicação, edição de currículo e incidente.
Os diagramas usam Mermaid, uma forma de escrever diagramas com texto, e tomam emprestada parte da notação de processos BPMN. O projeto não declara conformidade com BPMN 2.0.
As regras vêm de `manutencao.md`, `requisitos.md` e `decisoes.md`. Nenhum processo novo é criado.

## 2. Papéis

| Papel | Responsabilidade |
| --- | --- |
| Responsável | Aprova escopo, conteúdo, publicação e decisões. |
| Agente | Analisa, implementa, verifica e registra. |
| GitHub | Executa o workflow e hospeda o site. |

| Processo | Dono | Executa | Aprova | Registro |
| --- | --- | --- | --- | --- |
| PRC-01 Mudança e publicação | Responsável | Agente | Responsável | `CHANGELOG`, requisitos §11 |
| PRC-02 Edição de currículo | Responsável | Agente e responsável | Responsável | Manifesto, `CHANGELOG` |
| PRC-03 Incidente | Responsável | Responsável e agente | Responsável | `CHANGELOG` |

## 3. Cadeia de valor

```mermaid
flowchart LR
  D["Demanda"] --> A["Análise"] --> C["Decisão"] --> M["Mudança"]
  M --> V["Verificação"] --> P["Publicação"] --> O["Operação"] --> R["Registro"]
```

## 4. PRC-01 Mudança e publicação

```mermaid
flowchart LR
  subgraph RESP["Responsável"]
    R1["Registrar pedido<br/>G0"]
    R2["Aprovar escopo<br/>G1"]
    R3["Autorizar publicação<br/>G3"]
  end
  subgraph AGE["Agente"]
    A1["Analisar impacto"]
    A2["Implementar mudança<br/>G2"]
    A3["Verificar DoD"]
    A4["Conferir página<br/>G4"]
  end
  subgraph GH["GitHub"]
    H1["Executar workflow"]
    H2["Publicar no Pages"]
  end
  R1 --> A1 --> R2 --> A2 --> A3 --> R3 --> H1 --> H2 --> A4
```

1. Registre o pedido e a fonte, revise o impacto e confirme o escopo com o responsável.
2. Para páginas geradas, edite `content/` e rode `python3 -m src.cli build`. Para uma página manual, altere o HTML em `static/`.
3. Rode os comandos da [primeira alteração](../../README.md#primeira-alteração) e teste na prévia.
4. Registre a mudança no histórico e nos requisitos afetados. Use uma mensagem de commit que descreva o resultado.
5. Após o push em `main`, acompanhe os jobs `verify`, `build` e `deploy` no GitHub Actions. Confira a página publicada no GitHub Pages e os links afetados.

## 5. PRC-02 Edição de currículo

```mermaid
flowchart LR
  E1["Confirmar base pt-BR"] --> E2["Gerar DOCX e PDF"]
  E2 --> E3["Conferir conteúdo, margens e paginação"]
  E3 --> E4["Atualizar manifesto"]
  E4 --> E5["Aprovar edição"]
  E5 --> E6["Registrar no CHANGELOG"]
```

A edição é identificada. Não é exportação automática de cada mudança do site.
O manifesto registra bytes, SHA-256 e páginas do PDF.
Os rascunhos DOCX ainda não estão no PDF nem no manifesto.

## 6. PRC-03 Incidente

```mermaid
flowchart LR
  I1["Detectar"] --> I2["Conter"]
  I2 --> I3["Erradicar"]
  I3 --> I4["Recuperar"]
  I4 --> I5["Comunicar em até 1 dia"]
  I5 --> I6["Registrar no CHANGELOG"]
```

Contenção: reverter o commit, despublicar o site, encerrar sessões e revogar tokens.
Recuperação: publicar a partir de um commit conhecido e conferir as páginas.

## 7. Portas

| Porta | Critério | Evidência | Dono |
| --- | --- | --- | --- |
| G0 | Pedido registrado com ID e finalidade. | Requisito, pendência ou defeito. | Responsável |
| G1 | Escopo e decisão aprovados. | Requisito ou ADR. | Responsável |
| G2 | Mudança verificada. | DoD, `unittest`, `src.cli validate`, `src.cli build --check` e `git diff --check`. | Agente |
| G3 | Publicação autorizada. | Checklist e `CHANGELOG`. | Responsável |
| G4 | Publicação conferida. | Raiz, HTTPS, 404 e troca de idioma. | Agente |

## 8. Decisões

**Publicar?**

| Regra | Requisito ou decisão | Fonte do conteúdo | Variantes | Links | DoD | Registro | Resultado |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | Sim | Sim | Sim | Sim | Sim | Sim | Publicar |
| R2 | Não | — | — | — | — | — | Reter e obter decisão |
| R3 | Sim | Sim | Sim | Sim | Sim | Não | Reter até registrar |

**Ativar variante?**

| Regra | Base `pt-BR` concluída | Tradução revisada | `hreflang` recíproco | Links | Acessibilidade | Resultado |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | Sim | Sim | Sim | Sim | Sim | Ativar |
| R2 | Não | — | — | — | — | Manter em `wip.html` |
| R3 | Sim | Não | — | — | — | Manter em `wip.html` |

## 9. Registros

| Registro | Onde fica | Quando é atualizado |
| --- | --- | --- |
| Histórico de mudanças | `CHANGELOG.md` | A cada mudança publicada. |
| Situação e pendências | [Pendências](../../static/pt-BR/documentacao/pendencias.html) | A cada mudança e revisão. |
| Decisão estrutural | `docs/decisoes.md` | Quando a estrutura muda. |
| Evidência de verificação | Commit e relatório da sessão | Antes da publicação. |
| Edição de currículo | Manifesto da edição em `docs/curriculos/` | A cada edição. |
| Incidente | `CHANGELOG.md` | Ao encerrar o incidente. |

## 10. Lacunas e premissas

- A verificação automatizada está ativa no CI pelo job `verify` ([PR-10](../../static/pt-BR/documentacao/pendencias.html#verificacoes-automatizadas), `.github/workflows/pages.yml`), e a entrega do template reutilizável foi concluída em [PR-11](../../static/pt-BR/documentacao/pendencias.html#template-reutilizavel).
- O responsável confirmou o 2FA e a proteção da `main` em 24/11/2026 ([PR-04](../../static/pt-BR/documentacao/pendencias.html#protecao-main)).
- A cópia externa da base arquivada está pendente ([P-03](../../static/pt-BR/documentacao/pendencias.html#copia-externa)).
- Os ensaios de zoom, tema escuro, impressão e leitor de tela estão na [P-04](../../static/pt-BR/documentacao/pendencias.html#ensaios-acessibilidade).
- A validação externa no HTML Living Standard e os ensaios em navegador e celular físico estão parciais ([P-05](../../static/pt-BR/documentacao/pendencias.html#validacao-html), [P-06](../../static/pt-BR/documentacao/pendencias.html#ensaio-navegador-celular)).
- Não há SLA nem monitoramento contínuo; a resposta a incidente é de até um dia.

## 11. Rastreabilidade das afirmações

| Afirmação | Fonte |
| --- | --- |
| Passos de mudança e autorização | `docs/manutencao.md#mudanças` |
| Definition of Done | `docs/manutencao.md#definition-of-done` |
| Publicação e permissões | `docs/manutencao.md#publicação`; `.github/workflows/pages.yml:8` |
| Reversão em até cinco commits | `docs/manutencao.md#mudanças` |
| Incidente e comunicação em um dia | `docs/manutencao.md#incidente` |
| Severidade e prioridade de defeito | `docs/manutencao.md#defeitos` |
| Duas variantes ativas | `docs/requisitos.md#6-requisitos-funcionais`; `docs/decisoes.md#0008--publicação-temporária-de-duas-variantes` |
| 2FA e proteção da `main` | [NFR-08](../requisitos.md#7-requisitos-não-funcionais) e [PR-04](../../static/pt-BR/documentacao/pendencias.html#protecao-main) |
| CI bloqueante ativo (`job verify`) | [PR-10](../../static/pt-BR/documentacao/pendencias.html#verificacoes-automatizadas); `.github/workflows/pages.yml` |
| Sem SLA nem monitoramento contínuo | `docs/manutencao.md#serviço` |
| Página 404 e `CHANGELOG` desde 02/11/2026 | `docs/requisitos.md#10-verificação-e-limites` |
| Edição publicada e manifesto | [Edição 2026-12-02](../curriculos/CV-NicolasBt-2026-12-02/README.md) e [manifesto](../curriculos/CV-NicolasBt-2026-12-02/manifesto.json) |
| Última entrada do histórico | `CHANGELOG.md` |

## 12. Referências

- `docs/manutencao.md`: operação, DoD, mudança e incidente.
- `docs/requisitos.md`: requisitos e pendências.
- `docs/decisoes.md`: decisões de arquitetura.
- `.github/workflows/pages.yml`: publicação.
- Notação adaptada de BPMN (`REF-0024`) e decisão (`REF-0013`), sem cópia e sem conformidade.
