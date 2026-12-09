# Instruções para o agente de IA (`intake/` -> `content/` e `theme.css`)

Leia este guia para revisar o trabalho do agente ou preparar uma nova entrada. Confirme que cada dado veio de uma fonte aceita e que os arquivos privados permanecem fora do Git.

Este documento define o contrato obrigatório para qualquer agente que leia documentos brutos do usuário em `intake/documentos/` e atualize o repositório. Trate `intake/` como uma **camada anticorrupção (*Anti-Corruption Layer*)**: nunca deixe ruído de PDFs, LinkedIn ou rascunhos corromper a estrutura do site nem vazar dados privados para o Git.

---

## 1. Privacidade e limites de segurança

1. **Nunca** copie, mova ou referencie arquivos de `intake/documentos/` em `static/`, `content/`, `docs/` ou commits Git.
2. **Nunca** extraia CPF, RG, CNH, endereço residencial completo, telefone pessoal privado ou documentos sigilosos sem autorização explícita do usuário.
3. Confira `git status --short` antes de encerrar: `intake/documentos/*` (exceto `.gitkeep`), `intake/preferencias-visuais.md` e `intake/relatorio-extracao-local.md` **não** podem aparecer como arquivos rastreados nem prontos para commit.

## 2. Fidelidade factual e tratamento de lacunas

1. Extraia **apenas** fatos explicitamente comprovados nos documentos em `intake/documentos/`.
2. **Nunca** transforme curso ou formação em andamento/prevista em formação concluída (use `DateRange` com a previsão futura correta).
3. **Nunca** invente níveis SFIA (`1..7`), tarefas NICE (`Txxxx`), cargas horárias ou resultados numéricos sem **Evidência** direta vinculada a uma `Experiencia`, `Projeto`, `Formacao`, `Publicacao` ou `Curso`.
4. Quando faltar informação obrigatória (ex.: tradução para uma **Variante** ativa, contribuição individual em `Projeto` não planejado, URL válida ou comprovação de evidência), **não chute**: registre cada pendência ou dúvida em `intake/relatorio-extracao-local.md` (ignorado pelo Git) para confirmação do usuário.

## 3. Mapeamento para o modelo (`content/`)

Consulte a terminologia em `GLOSSARY.md` na raiz do repositório e mapeie os fatos extraídos para:

- **`content/locales.json`:** configure as **Variantes** desejadas (`code` BCP-47, `dir` em segmento único `^[A-Za-z0-9-]+$`, `active` e `is_base` booleanos, com exatamente 1 `is_base: true` ativo).
- **`content/ui/<locale>.json`:** traduza apenas os rótulos fixos de interface para cada **Variante** ativa.
- **`content/profile/*.json`:** preencha as entidades do **`PerfilProfissional`**:
  - Use **`LocalizedText = str | dict[str, str]`**: `str` simples para termos invariantes (`"Python"`, `"TCP/IP"`, nomes próprios de tecnologias/instituições) e `dict[str, str]` para campos traduzidos em todas as **Variantes** ativas.
  - Mapeie corretamente: `Experiencia`, `Formacao`, `Projeto` (estado `concluido`, `em_andamento` ou `planejado`), `Publicacao` (estado `publicada`, `em_andamento` ou `planejada`, com vínculo opcional a `Projeto`), `Curso` (capacitações livres), `Licenca` (exclusiva para habilitações formais/regulatórias como NR/OSHA; pode permanecer `[]`), `GrupoCompetencia` / `SkillTag`, `CompetenciaSFIA`, `TarefaNICE`, `ProficienciaIdioma` + `CertificacaoIdioma`, `Reconhecimento` e `Contato`.
  - Use **apenas** URLs com `https://`, `mailto:` ou caminho relativo válido (sem `javascript:`, `data:` ou `//`).

## 4. Customização do estilo gráfico (`static/assets/css/theme.css`)

Se existir `intake/preferencias-visuais.md`:

1. Edite **exclusivamente** `static/assets/css/theme.css` (camada `@layer theme`) ajustando tokens de cores (modos claro e escuro), fontes nativas do sistema, bordas (`--line`), raios (`--radius`), sombras (`--shadow`, `--shadow-sm`) e espaçamento (`--gap`).
2. **Proibições absolutas:**
   - **Não** altere o HTML estrutural, `#dados-curriculo`, `#dados-projetos`, blocos SFIA 9 / NICE ou classes estruturais de `styles.css`;
   - **Não** adicione JavaScript, `@font-face` externo ou chamadas a CDNs/Google Fonts;
   - **Não** enfraqueça o contraste abaixo de **4.5:1** (texto normal) nem comprometa `@media print` ou a legibilidade em `320 CSS px`.

## 5. Verificação obrigatória após editar

Quando o gerador e os testes estiverem presentes no checkout, execute e só finalize se todos passarem:

```powershell
python3 -m unittest
python3 -m src.cli validate
python3 -m src.cli build
python3 -m src.cli build --check
git diff --check
git status --short
```
