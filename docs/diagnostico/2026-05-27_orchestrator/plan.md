# Plano Consolidado - Diagnostico Arquitetural read-only (IntegRAGal)

> **Gerado em:** 2026-05-27 (rodada `antigravity-skill-orchestrator`).
> **Modo:** somente leitura. Nenhuma acao destrutiva ou de movimentacao foi executada.
> **Cumpre:** plano aprovado em `~/.claude/plans/use-as-skills-agentes-whimsical-dahl.md`.
> **Status:** **aguarda aprovacao humana** antes de qualquer Fase de saneamento.

---

## 1. Objetivo da fase

Produzir um diagnostico arquitetural completo, baseado em evidencia (SHA-256 + inventario), sem alterar nenhum arquivo existente do projeto, gerando uma base para decisoes humanas sobre saneamento, reorganizacao topologica e remocao controlada de artefatos.

---

## 2. Escopo analisado

- 3.309 arquivos do projeto, totalizando ~28.7 MB.
- Diretorios in-scope (com analise + hashing): `application/`, `autenticacao/`, `analise/`, `banco/`, `banco_template/`, `browser/`, `config/`, `core/`, `dados/`, `data/`, `db/`, `debug/`, `docs/`, `domain/`, `exportacao/`, `extracao/`, `images/`, `interface/`, `logs/`, `relatorios/`, `release/`, `reports/`, `scratch/`, `scripts/`, `services/`, `sql/`, `test_data/`, `tests/`, `ui/`, `utils/`, + arquivos avulsos da raiz.

---

## 3. Escopo excluido da analise destrutiva (tratado apenas como referencia)

- `.git/`, `.venv/`, `venv/`, `env/`, `node_modules/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `build/`, `dist/`, `.tmp/`, `.tmp_zip/`.
- `.agent/` e `.agents/` (catalogos externos de skills, ~9000 arquivos cada).
- `.cursor/`, `.github/`, `.qodo/`, `.vscode/`, `.claude/`, `.snapshots/`.
- `snapshots/encoding_backup_*/` (HIG-006 ja resolveu - 16 dirs vazios).
- Conteudo de arquivos sensiveis (apenas hash + tamanho + nome): `banco/credenciais.csv`, `banco/test_creds.csv`, `banco/usuarios.csv`, `banco/sessoes.csv`, `.env*`, `.db`, `.sqlite`, `relatorio_final_corrida_*.json`.

---

## 4. Riscos identificados (consolidados)

### 4.1 `[CRITICAL_FINDING]` Seeds sensiveis em `release/`

- **Risco:** **ALTO**.
- **Evidencia:** `release/app/banco/credenciais.csv`, `release/runtime_private/banco/credenciais.csv` (+ `usuarios.csv`, `sessoes.csv`) tem o mesmo SHA-256 dos seeds em `banco_template/`.
- **Divergencia:** manifest HIG-008 declara `banco/*` excluido do release.
- **Aguarda:** decisao humana antes de qualquer movimentacao.

### 4.2 Codigo-fonte espelhado em `release/app/`

- **Risco:** **MEDIO**.
- **Evidencia:** dezenas de `.py` em `release/app/` com SHA-256 identico aos em `application/`, `autenticacao/`, `services/`, `ui/`, `utils/`, `exportacao/`.
- **Hipotese:** execucao previa nao documentada do script REL-004 (`scripts/build_release_whitelist.ps1`), que e oficialmente em modo simulacao por padrao.
- **Aguarda:** validacao de origem.

### 4.3 Espelhamento runtime `dados/reports/` <-> `reports/`

- **Risco:** **MEDIO**.
- **Evidencia:** ~1250 pares de SHA-256 identicos.
- **Hipotese:** runtime de rollout grava em ambos os paths.
- **Aguarda:** mapeamento de leitores/gravadores em codigo (HIG-002 dedicada).

### 4.4 Seeds replicados (`banco/` <-> `dados/banco/` <-> `banco_template/`)

- **Risco:** **MEDIO-ALTO** (envolve sensitive-name).
- **Evidencia:** 5 pares com SHA-256 identico; `usuarios.csv` flagged SENSITIVE_NAME_MATCH.
- **Aguarda:** PRIV-001 + HIG-009.

### 4.5 Anomalia `banco/exames_config.csv` ≡ `banco/exames_metadata.csv`

- **Risco:** **BAIXO**.
- **Evidencia:** mesmo hash, nomes distintos no mesmo diretorio.
- **Hipotese:** bug de geracao.

### 4.6 Catalogos externos `.agent/` + `.agents/` redundantes

- **Risco:** **BAIXO** (mas inflate working tree).
- **Volume:** ~9000 arquivos cada.
- **Aguarda:** decisao humana (DHP-novo-D).

### 4.7 Artefatos avulsos na raiz sem origem documentada

- `battery-report.html` (136 KB), `revert_info.txt` (4.2 KB), `config.json.bak` (8.2 KB).
- **Risco:** **BAIXO**, mas **potencialmente orfaos**.

---

## 5. Proposta de nova topologia limpa (NAO aplicar)

Conforme aprovado no plano-meta:

```
<root>/
  src/                  <- alias documental (aliases para application/, domain/, services/, ui/, interface/, exportacao/, extracao/, browser/, utils/, core/)
  config/               <- ja existe
  data/
    input/              <- futuro (dados/ runtime input)
    output/             <- futuro (reports/, relatorios/ runtime output)
  docs/                 <- ja existe
    specs/              <- canonico SDD (intocavel)
    diagnostico/        <- esta rodada
    obsoletos/          <- ja existe
  tests/                <- ja existe
  .specify/             <- constituicao (intocavel)
  .agent/, .agents/     <- catalogos externos (decisao DHP-novo-D)
  release/              <- gerado on-demand pelo script REL-004 (DHP-novo-A)
  scripts/              <- ja existe
```

**Observacoes:**

- Esta topologia e **proposta documental** apenas. Aplicacao requer rodada HIG propria.
- `.agent`/`.agent` (conflito) NAO sera renomeado.
- `src/` e um **alias logico**; NAO se propoe mover application/, domain/, services/ etc. para um subdir comum nesta fase. Em IntegRAGal, a topologia atual e canonica para `domain/`, `application/`, `services/` (CLAUDE.md §4).

---

## 6. Plano de migracao (apenas conceitual, NAO executavel agora)

Sequencia recomendada (somente apos aprovacao humana, cada item em rodada HIG/PRIV dedicada):

| Ordem | Acao | Cobertura | Pre-requisitos |
|---|---|---|---|
| 1 | Tratamento de `[CRITICAL_FINDING]` (seeds em release) | DHP-novo-B + HIG-008 fix | Decisao humana registrada em `notas_de_passagem.md` |
| 2 | Validacao de origem do snapshot `release/app/*.py` | DHP-novo-A | `git log` / log do REL-004 |
| 3 | HIG-002 dedicada: canon `reports/` vs. `dados/reports/` | HIG-002 | `Grep` em codigo runtime |
| 4 | PRIV-001 + HIG-009: bootstrap `banco_template/` -> `banco_runtime/` + auditoria LGPD | PRIV-001 / HIG-009 | Refatoracao de ~18 arquivos `.py` |
| 5 | UI-AUD-001 + L-D03: canon de assets graficos | UI-AUD-001 | Inventario UI canonico |
| 6 | DHP-novo-D: politica para catalogos `.agent/` + `.agents/` | (nova) | Aprovacao humana |
| 7 | DHP-novo-E: politica para `battery-report.html`, `revert_info.txt`, `config.json.bak` | (nova) | Aprovacao humana |

---

## 7. Arquivos candidatos a remocao, movimentacao ou arquivamento

> Ver `cleanup_candidates.md` para detalhe por item.

### 7.1 Recomendacao "MANTER" (sem acao)

- Toda fonte SDD em `docs/specs/`.
- Constituicao em `.specify/memory/constitution.md`.
- `AGENTS.md`, `CLAUDE.md`, `README.md`.
- `domain/`, `application/`, `autenticacao/` (fluxo ativo), `services/`, `ui/`, `interface/`, `exportacao/`, `browser/`, `utils/`, `config/`.
- `tests/`, `test_data/`, `conftest.py`, `pytest.ini`.
- `notas_de_passagem.md`.

### 7.2 Candidatos a ARQUIVAMENTO (mover para `docs/obsoletos/` em rodada propria)

- `battery-report.html` (raiz)
- `revert_info.txt` (raiz)
- `config.json.bak` (raiz) - validar origem
- `scratch/*` (3 arquivos)

### 7.3 Candidatos a CONSOLIDACAO (decidir canon antes)

- Logos `images/INTEGRAGAL.jpg` + `ui/modules/INTEGRAGAL.jpg` + `release/app/ui/modules/INTEGRAGAL.jpg`.
- Logos `images/logolacen.jpg` + `ui/modules/logolacen.jpg` + `release/app/ui/modules/logolacen.jpg`.
- `debug/gal_login_fail.png` + `exportacao/debug/gal_login_fail.png`.
- `banco/exames_config.csv` vs `banco/exames_metadata.csv`.

### 7.4 Candidatos a REGENERACAO ON-DEMAND (nao versionar)

- `release/` completa - decidir DHP-novo-A.
- `dados/reports/` (se for confirmado redundante com `reports/`).
- `logs/`, `reports/`, `relatorios/` (politica de retencao via HIG-002).

### 7.5 Candidatos a REMOCAO CONTROLADA (apenas apos `[CRITICAL_FINDING]` resolvido)

- `release/app/banco/credenciais.csv`, `release/runtime_private/banco/credenciais.csv` e correlatos (sensiveis - **aguarda decisao**).

---

## 8. Criterios usados para cada recomendacao

1. **Hash identico (SHA-256)** = duplicacao confirmada por evidencia.
2. **Nome sensivel** (`credenciais`, `usuarios`, `sessoes`, `test_creds`, `.env`, `.db`) = nao abrir conteudo; tratamento exige PRIV-001 / DEC associada.
3. **Cobertura por DEC/HIG ja resolvida** = nao reabrir nem propor acao adicional.
4. **Ausencia de referencia textual** = "potencialmente orfao", nunca "orfao confirmado".
5. **Volume + sobreposicao com `.gitignore` HIG-004** = candidato a regeneracao on-demand.

---

## 9. Acoes proibidas ate aprovacao humana (espelhando CLAUDE.md §9)

- Nao excluir, mover, renomear, compactar ou arquivar arquivo algum.
- Nao executar `rm`, `del`, `rmdir`, `Remove-Item`, `mv`, `move`, `Move-Item`, `Rename-Item`, `git clean`, `git reset --hard`, `git push --force`, `git checkout --`.
- Nao usar `--no-verify`, `--no-gpg-sign`.
- Nao alterar `AGENTS.md`, `CLAUDE.md`, `README.md`, `docs/specs/*`, `.specify/memory/constitution.md`, `notas_de_passagem.md`.
- Nao alterar codigo-fonte (`.py`, `.html`, `.ps1`, `.sql`).
- Nao alterar configuracao funcional (`config.json`, `.env*`, `pyproject.toml`, `requirements.txt`, `pytest.ini`, `conftest.py`).
- Nao abrir conteudo de arquivos sensiveis.
- Nao executar `scripts/limpeza_*.ps1` ou `scripts/build_release_whitelist.ps1 -Execute`.
- Nao classificar arquivo como "orfao confirmado".
- Nao avancar para Fase 3 (saneamento) sem aprovacao explicita.

---

## 10. Checklist de validacao - PRE migracao (apos aprovacao)

- [ ] Baseline disponivel: `integragal_baseline_pre_higienizacao_2026-05-15.zip` (RELEASE-001).
- [ ] Backup adicional caso necessario (rodada propria H0).
- [ ] Hash manifest desta rodada arquivado: `hash_manifest.csv` em `docs/diagnostico/2026-05-27_orchestrator/`.
- [ ] Operador autorizou cada `[CRITICAL_FINDING]` por escrito em `notas_de_passagem.md`.
- [ ] DHPs novas (A..E) formalizadas em `docs/specs/tasks.md §10`.
- [ ] `.gitignore` validado (HIG-004 ja aplicada).
- [ ] Scripts destrutivos (`scripts/limpeza_*.ps1`) bloqueados ate auditoria HIG-003 explicita.

## 11. Checklist de validacao - POS migracao (apos cada acao destrutiva)

- [ ] Suite de testes guardioes (CLAUDE.md §11) executada e verde:
  - `tests/test_ct_classification.py`, `tests/test_vr1_vr2_inconclusivo_runtime.py`
  - `tests/test_analysis_service_phase6_vectorization.py`, `tests/test_classificacao_cores_caracterizacao_h03.py`
  - `tests/test_extraction_plate_mapping_use_case.py`, `tests/test_mapeamento_extracao_caracterizacao_h04.py`
  - `tests/test_0260325_exam_creator_registry_rollout.py`, `tests/test_shared_storage_standardization.py`
  - `tests/test_t14_gal_idempotency_revalidation.py`, `tests/test_extraction_caracterizacao_t14.py`
- [ ] Teste guardiao de nao uso runtime de `core.authentication.user_manager`.
- [ ] Teste guardiao de imports em `domain/` (sem `pandas`, `selenium`, etc).
- [ ] Smoke test fail-closed para `active_exams`.
- [ ] Novo hash manifest pos-acao gerado; diff com este manifest revisado.
- [ ] Atualizacao de `docs/specs/tasks.md` com IDs T-AUD/HIG correspondentes.
- [ ] Atualizacao de `notas_de_passagem.md` com evidencia da acao.

---

## 12. Artefatos produzidos nesta rodada

Em `docs/diagnostico/2026-05-27_orchestrator/`:

1. **`plan.md`** (este arquivo)
2. **`inventory.md`** - arvore, tipos, sensiveis, grandes, caches.
3. **`hash_manifest.csv`** - 3309 linhas (517 KB).
4. **`duplicates_report.md`** - 1427 grupos de duplicatas; CRITICAL_FINDING registrado.
5. **`cleanup_candidates.md`** - candidatos rotulados por nivel de confianca.
6. **`AGENTS_overview.md`** - indice operacional (NAO substitui `AGENTS.md` canonico).
7. **`Specs_overview_diagnostic.md`** - mapa de leitura dos specs SDD (NAO substitui `docs/specs/*`).

---

## 13. Pedido explicito de aprovacao humana

Esta rodada **NAO autoriza** nenhuma das seguintes acoes:
- movimentacao;
- exclusao;
- renomeacao;
- compactacao;
- arquivamento;
- alteracao de codigo-fonte;
- alteracao de configuracao funcional;
- execucao de scripts destrutivos.

Para avancar para Fase 3 (saneamento), o operador deve:

1. **Aprovar este plan.md por escrito** (em `notas_de_passagem.md` ou via decisao SDD formal).
2. **Decidir** sobre cada `[CRITICAL_FINDING]` registrado em `duplicates_report.md §2.5` e `cleanup_candidates.md §3.5`.
3. **Formalizar** as DHPs novas (A..E) sugeridas em `Specs_overview_diagnostic.md §6` em `docs/specs/tasks.md §10`.
4. **Definir escopo exato** de cada rodada futura (uma rodada HIG/PRIV/UI-AUD por bloco).
5. Apenas entao, autorizar agente a executar acoes especificas, **uma a uma**.

---

## 14. Limites desta rodada (resumo)

- 0 arquivos alterados fora de `docs/diagnostico/2026-05-27_orchestrator/`.
- 0 arquivos removidos.
- 0 arquivos movidos.
- 0 comandos destrutivos executados.
- 0 conteudos sensiveis lidos.
- 0 registros em `agent-memory-mcp` (MCP nao disponivel; aviso registrado).
- 0 reabertura de DEC ja resolvida.
- 0 alteracao em `docs/specs/*`, `AGENTS.md`, `CLAUDE.md`, `.specify/memory/constitution.md`, `notas_de_passagem.md`.
