# Preferências visuais (modelo copiável)

Preencha só as escolhas que você já consegue descrever, como uma cor, contraste ou fonte. Comece por uma mudança pequena e confira o resultado na prévia.

> Copie este arquivo para **`intake/preferencias-visuais.md`** (ignorado pelo Git) e preencha apenas o que quiser alterar. O agente aplicará as mudanças exclusivamente em `static/assets/css/theme.css` (`@layer theme`).

## 1. Preset gráfico sugerido

Escolha um (ou selecione **Personalizado**):

- `[x]` **Neo-brutalista padrão** — fundo creme claro (`#fffdf5`), linhas grossas (`3px`), sombra deslocada sólida, cantos retos (`0`), acento azul vibrante.
- `[ ]` **Minimalista editorial** — fundo branco quente (`#fafaf8`), linhas finas (`1px`), sem sombras deslocadas, cantos suaves (`4px`), foco em espaço em branco.
- `[ ]` **Terminal técnico** — alto contraste monoespaçado, bordas retas finas (`1px`), acento verde ou âmbar acessível tanto no tema claro quanto no escuro.
- `[ ]` **Corporativo limpo** — neutro azul-ardósia (`#ffffff` / `#0f172a`), cantos discretos (`6px`), sombra suave e densidade compacta.
- `[ ]` **Personalizado** — descreva abaixo.

## 2. Tokens visuais desejados (opcional)

Preencha apenas se quiser ajustar valores específicos (o agente verificará contraste mínimo **>= 4.5:1** nos dois temas):

| Token | Papel | Exemplo claro | Exemplo escuro | Seu valor |
| --- | --- | --- | --- | --- |
| `--bg` | Fundo principal | `#fffdf5` | `#101014` | |
| `--panel` | Superfície de cards e painéis | `#ffffff` | `#18181f` | |
| `--ink` | Texto principal e bordas fortes | `#0a0a0a` | `#f4f4ef` | |
| `--muted` | Texto secundário | `#4a4a4a` | `#b6b6b0` | |
| `--accent` | Cor de destaque e foco | `#2f4bff` | `#8ea2ff` | |
| `--button-text` | Texto sobre botões de destaque | `#ffffff` | `#101014` | |
| `--line` | Espessura de bordas | `3px` | `3px` | |
| `--radius` | Arredondamento de cantos | `0` | `0` | |
| `--shadow` | Sombra de blocos principais | `6px 6px 0 var(--ink)` | `6px 6px 0 var(--ink)` | |
| `--font-sans` | Pilha nativa de fonte principal | `system-ui, ...` | `system-ui, ...` | |
| `--font-mono` | Pilha nativa monoespaçada | `ui-monospace, ...` | `ui-monospace, ...` | |

## 3. Descrição livre do estilo desejado (opcional)

*(Ex.: "Quero visual mais editorial e discreto com verde-escuro de destaque, sem sombras pesadas, mantendo tema escuro legível.")*

---

## O que nunca muda ao trocar o estilo gráfico

Para manter compatibilidade com leitores automáticos (ATS), acessibilidade e modelos globais:
- **Zero JavaScript e zero fontes ou recursos externos** no site publicado;
- **Estrutura semântica HTML5 intacta** (`main`, `section`, `article`, um `h1` por página, hierarquia de títulos);
- **Blocos estruturados ocultos intactos** (`#dados-curriculo` e `#dados-projetos`);
- **Referenciais globais preservados** (perfil **SFIA 9**, correspondência **NICE Framework** e distinção entre **Curso**, **Licença** e **Certificação de Idioma**);
- **Contraste >= 4.5:1** obrigatório tanto no tema claro quanto no tema escuro e legibilidade garantida na impressão.
