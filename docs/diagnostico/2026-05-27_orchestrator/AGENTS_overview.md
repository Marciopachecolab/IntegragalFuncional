# AGENTS_overview - Indice operacional para a rodada de diagnostico

> **Aviso:** este arquivo NAO substitui a constituicao operacional. Em IntegRAGal a constituicao canonica e formada por **tres documentos identicos/complementares**:
> - [`/AGENTS.md`](../../../AGENTS.md) (raiz)
> - [`/CLAUDE.md`](../../../CLAUDE.md) (raiz, identico a AGENTS.md por regra)
> - [`.specify/memory/constitution.md`](../../../.specify/memory/constitution.md) (SpecKit, constituicao suprema)
>
> Este `AGENTS_overview.md` apenas **indexa** essas fontes e descreve a configuracao especifica desta rodada do orquestrador.

---

## 1. Por que este arquivo existe

O prompt da rodada solicitou a criacao de um `AGENTS.md` inicial. Como `AGENTS.md` ja existe na raiz e **DEVE permanecer identico a `CLAUDE.md`** (regra explicita em `CLAUDE.md §preambulo`), a opcao escolhida foi criar este arquivo com nome distinto que aponta para as fontes canonicas. Nada da constituicao foi reescrito aqui.

---

## 2. Papeis dos agentes nesta rodada

| Papel solicitado | Cumprido por (nesta rodada) | Escopo |
|---|---|---|
| **Arquiteto de Software Chefe** | Claude (sessao atual, Opus 4.7) | Conduzir diagnostico SDD; redigir artefatos de diagnostico; NAO alterar codigo |
| **DevOps & Architecture Agent** | Claude (mesma sessao) | Listar arquivos, hashing, identificar duplicatas, propor topologia, NAO executar acoes destrutivas |
| **File System Scanner** (subagente) | `Explore` (subagent_type) - nao foi usado nesta rodada porque a varredura inline com `Glob`/`Get-ChildItem` foi suficiente | Read-only |
| **Documentation Subagent** | Claude redigindo diretamente (Documentation Subagent nominal nao existe; equivalente: `general-purpose`) - nao foi usado nesta rodada | Read + Write em artefatos de diagnostico |

---

## 3. Comandos permitidos nesta rodada

Conforme `CLAUDE.md §9` + prompt do operador + plano aprovado em `~/.claude/plans/use-as-skills-agentes-whimsical-dahl.md`:

- `Glob`, `Grep`, `Read` (tools nativas).
- `Get-ChildItem` (PowerShell) read-only.
- `Get-FileHash -Algorithm SHA256` (PowerShell) read-only.
- `git status`, `git ls-files`, `git log` (read-only).
- `Write` **apenas** em `docs/diagnostico/2026-05-27_orchestrator/`.

---

## 4. Comandos proibidos nesta rodada

Conforme `CLAUDE.md §9` + plano aprovado:

- `rm`, `del`, `rmdir`, `Remove-Item`, `mv`, `move`, `Move-Item`, `Rename-Item`.
- `git clean`, `git reset --hard`, `git push --force`, `git checkout --`.
- `--no-verify`, `--no-gpg-sign`.
- Edicao de `AGENTS.md`, `CLAUDE.md`, `README.md`, `docs/specs/*`, `.specify/memory/constitution.md`, `notas_de_passagem.md`, `config.json`, codigo-fonte (`.py`, `.html`, `.ps1`, `.sql`).
- Abrir/imprimir conteudo de arquivos sensiveis (`banco/credenciais.csv`, `banco/test_creds.csv`, `banco/usuarios.csv`, `banco/sessoes.csv`, `.env*`, `.db`, `.sqlite`, `relatorio_final_corrida_*.json` alem de tamanho/hash).
- Executar `scripts/limpeza_*.ps1` ou `scripts/build_release_whitelist.ps1 -Execute`.

---

## 5. Regras de nao-alucinacao

1. Nada inferido foi rotulado como "confirmado". Etiquetas usadas: `confirmado-evidencia` | `provavel` | `possivel` | `desconhecido` | `requer validacao humana`.
2. Hash SHA-256 e a unica fonte de verdade para duplicatas; ausencia de referencia textual nao implica "orfao confirmado" - sempre "potencialmente orfao".
3. Quando o conteudo do arquivo nao pode ser aberto (regra de seguranca), o artefato so e classificado por **nome + tamanho + hash**.
4. Decisoes ja registradas em `docs/specs/tasks.md §10` (DEC-001..DEC-008) NAO sao reabertas.

---

## 6. Regras de SDD aplicadas

- **Loop SDD** (CLAUDE.md §8): ler `requirements.md`, `design.md`, `tasks.md` antes de agir - cumprido na fase de planejamento.
- **Bloqueio por DHP/DEC**: itens cobertos por DEC ja resolvida nao foram reanalizados; apenas referenciados.
- **Tarefas T-AUD/HIG/PRIV concluidas** (`tasks.md §16`) NAO foram repetidas.

---

## 7. Preservacao de funcionalidade

- Nenhuma alteracao de codigo-fonte foi feita.
- Nenhum teste guardiao foi alterado.
- Nenhum contrato de equipamento (`config/contracts/equipment/*.json`) foi tocado.
- Topologia atual permanece intacta; toda proposta de nova topologia esta em `plan.md` desta pasta, como recomendacao **a ser discutida** com o operador.

---

## 8. Regra de atualizacao documental

- Documentos canonicos SDD em `docs/specs/*` NAO foram alterados.
- `notas_de_passagem.md` NAO foi alterado nesta rodada (registro de achados ficou nos artefatos desta pasta; operador decide se replica para `notas_de_passagem.md`).
- `docs/obsoletos/inventario_de_lixo.md` NAO foi alterado.
- Novos artefatos desta rodada vivem em `docs/diagnostico/2026-05-27_orchestrator/` para nao colidir com nada existente.

---

## 9. Regra de aprovacao humana antes de mudancas destrutivas

- Nenhuma fase de saneamento sera iniciada sem aprovacao explicita do `plan.md` desta pasta + decisao especifica sobre cada `[CRITICAL_FINDING]`.
- Reorganizacao topologica (proposta em `plan.md §4` desta rodada) exige rodada HIG dedicada e respeito ao backlog H0..H7 ja formalizado em `docs/specs/higienizacao_implantacao.md`.
- O **CRITICAL_FINDING** registrado em `duplicates_report.md §2.5` (`release/.../banco/`) aguarda decisao humana antes de qualquer movimentacao.

---

## 10. Configuracao especifica de skills/MCP nesta rodada

- **`agent-memory-mcp`**: NAO disponivel nesta sessao (nao aparece no menu de ferramentas). Nenhum dado foi registrado em memoria MCP. Decisoes arquiteturais aprovadas devem ser registradas em `notas_de_passagem.md` (pelo operador) ou em rodada SDD propria.
- **Skill orquestrador**: `antigravity-skill-orchestrator` foi acionada apenas como meta-coordenadora; o diagnostico em si nao requereu skills especializadas.
- **Subagentes**: `Explore` e `general-purpose` estao disponiveis, mas nao foram acionados porque o volume era controlavel inline.

---

## 11. Como continuar (handoff)

Para o proximo agente / proxima rodada:

1. Ler **toda** esta pasta (`docs/diagnostico/2026-05-27_orchestrator/`) na ordem: `plan.md` -> `inventory.md` -> `duplicates_report.md` -> `cleanup_candidates.md` -> `AGENTS_overview.md` -> `Specs_overview_diagnostic.md` -> `hash_manifest.csv`.
2. Antes de qualquer acao, validar que `CLAUDE.md §9` continua valendo e que nenhum dos achados foi marcado pelo operador como "ignorar".
3. Tratar `[CRITICAL_FINDING]` (release/banco) **antes** de qualquer outra acao.
4. Nao reabrir DECs ja resolvidas.
