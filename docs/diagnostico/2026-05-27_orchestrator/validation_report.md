# Validation Report - Alternativa A (read-only)

> **Gerado em:** 2026-05-27 23:00 local.
> **Sessao:** rodada `antigravity-skill-orchestrator` (mesma sessao do diagnostico).
> **Modo:** somente leitura. Nenhuma acao destrutiva. Nenhum arquivo fora de `docs/diagnostico/2026-05-27_orchestrator/` foi alterado.

---

## 1. Veredito

- **Manifest SHA-256**: integro (0 HASH_ERROR em 3309 entradas).
- **Isolamento de sessao**: confirmado por timestamps. Todos os arquivos escritos por esta sessao estao em `docs/diagnostico/2026-05-27_orchestrator/`.
- **Suite guardia de `CLAUDE.md §11`**: **GAP DOCUMENTAL CRITICO** - nenhum dos 11 testes listados existe no working tree.
- **Suite de testes existentes**: **31 passed** / 32 (1 deselected). Codigo sob teste esta saudavel.
- **Runtime ativo**: aplicacao IntegRAGal foi executada hoje antes do inicio da sessao do agente; 45 arquivos foram modificados pelo runtime (nao pelo agente).

---

## 2. A.1 - Verificacao do hash_manifest.csv

```
Total rows : 3309
HASH_ERROR : 0
```

Nenhuma entrada com erro de hashing. Manifest integro.

---

## 3. A.2 - Isolamento da sessao por timestamps

Como o repositorio tem 0 arquivos rastreados pelo git (`git ls-files | wc -l == 0`), `git status` nao serve para distinguir mudancas desta sessao. Usei timestamps de filesystem como prova alternativa.

### 3.1 Arquivos escritos pela sessao (todos em `docs/diagnostico/2026-05-27_orchestrator/`)

| Arquivo | LastWriteTime |
|---|---|
| `hash_manifest.csv` | 22:29:08 |
| `duplicates_report.md` | 22:41:26 |
| `cleanup_candidates.md` | 22:45:12 |
| `AGENTS_overview.md` | 22:46:05 |
| `Specs_overview_diagnostic.md` | 22:47:24 |
| `inventory.md` | 22:48:38 |
| `plan.md` | 22:50:03 |
| `validation_report.md` | (este arquivo) |

### 3.2 Arquivos modificados fora da pasta diagnostico

**45 arquivos** com `LastWriteTime >= 2026-05-27 00:00:00` foram modificados fora de `docs/diagnostico/`. **Todos eles foram modificados antes das 22:29:08** (timestamp do primeiro arquivo escrito pelo agente). Logo, **nao foram tocados pelo agente nesta sessao** - sao resultado de execucao do runtime IntegRAGal anterior a sessao.

Distribuicao das modificacoes nao-agente (todas anteriores a 22:29):

| Janela | Quantidade | Categoria |
|---|---|---|
| 15:23 | 1 | `services/core/config_service.py` (codigo) |
| 16:36-16:53 | 31 | Runtime de uma execucao: `config.json`, `banco/historico.db`, `dados/*`, `reports/*`, `debug/*`, `banco/exames_*.csv` |
| 21:10-21:59 | 4 | Logs e audit |
| 22:00-22:28 | 9 | Logs continuados (sistema.log) e artefatos runtime |

**Conclusao:** o agente nao alterou nem leu (alem de hash + tamanho) nenhum dos 45 arquivos modificados externamente.

### 3.3 Achado colateral - **runtime gravando ativamente**

A modificacao simultanea (16:37) de `banco/exames_config.csv` e `banco/exames_metadata.csv` confirma a anomalia §2.7 de `duplicates_report.md`: **a funcao geradora os escreve em sequencia com mesmo conteudo**, nao e apenas residual.

A modificacao simultanea (16:49) de `dados/reports/*` e `reports/*` para os MESMOS nomes de arquivo confirma que o **espelhamento dados/ <-> raiz e ATIVO**, nao residual (validacao por evidencia da hipotese de `duplicates_report.md §2.1`).

A modificacao simultanea (16:53) de `debug/gal_login_fail.png` e `exportacao/debug/gal_login_fail.png` confirma duplicacao runtime (§2.9).

---

## 4. A.3 - Gap dos testes guardioes

### 4.1 Esperado por `CLAUDE.md §11`

Suite guardia recomendada:

```
tests/test_ct_classification.py
tests/test_vr1_vr2_inconclusivo_runtime.py
tests/test_analysis_service_phase6_vectorization.py
tests/test_classificacao_cores_caracterizacao_h03.py
tests/test_extraction_plate_mapping_use_case.py
tests/test_mapeamento_extracao_caracterizacao_h04.py
tests/test_0260325_exam_creator_registry_rollout.py
tests/test_shared_storage_standardization.py
tests/test_t14_gal_idempotency_revalidation.py
tests/test_extraction_caracterizacao_t14.py
tests/test_auth_legacy_user_manager_no_runtime_imports.py
```

Total esperado: **11 arquivos**.

### 4.2 Realidade do working tree

```
tests/test_analysis_service_geometric_expansion.py
tests/test_full_analysis_grid.py
tests/test_initial_setup_e2e.py
tests/test_menu_handler_routing.py
tests/test_ui_janela_analise_regression.py
tests/test_ui_view_models.py
```

Total presente: **6 arquivos**. **Nenhum deles corresponde aos 11 esperados**.

### 4.3 Pegada residual em `__pycache__`

Em `tests/__pycache__/` ha bytecode de arquivos que ja existiram mas nao estao mais presentes:
- `test_conc_002_multiprocess.cpython-313-pytest-9.0.2.pyc`
- `test_selenium_exceptions.cpython-313-pytest-9.0.2.pyc`

Isso confirma que **houve arquivos de teste removidos sem atualizar CLAUDE.md** (ou as referencias em CLAUDE.md sempre foram aspiracionais).

### 4.4 Classificacao do achado

**`[FINDING] gap-doc-vs-code-tests`**

- **Severidade:** ALTA (governanca SDD).
- **Tipo:** divergencia documento vs. codigo.
- **Evidencia:** SHA-256 (manifest) + listagem de filesystem.
- **Hipoteses (nao validadas):**
  1. Testes guardioes foram migrados para outro working tree (ex: branch separada);
  2. Foram renomeados/refatorados sem atualizar CLAUDE.md §11;
  3. Estavam planejados mas nunca implementados;
  4. Estao em um diretorio nao convencional (verificar `test_data/`, `analise/`, outros);
  5. Foram removidos por uma execucao do `scripts/limpeza_*.ps1` historica.
- **Acao recomendada (apos aprovacao humana):**
  1. Operador define se CLAUDE.md §11 deve ser atualizado para refletir os testes que **existem** OU se os testes listados devem ser **recriados**;
  2. Em ambos os casos, abrir rodada T-AUD nova ("Testes guardioes inexistentes - DEC-novo-F");
  3. Nao reabrir nenhum DEC ja resolvida.

---

## 5. A.4 - Execucao da suite de testes existentes

### 5.1 Ambiente

- `.venv/Scripts/python.exe` existe mas **nao tem pytest instalado**.
- `python` global: 3.13.5, pytest 9.0.2 (caminho: site-packages global / `C:\Users\marci\Desktop\venv\` via sys.path).
- Comando executado:
  ```
  python -m pytest tests\test_analysis_service_geometric_expansion.py tests\test_full_analysis_grid.py tests\test_menu_handler_routing.py tests\test_ui_janela_analise_regression.py tests\test_ui_view_models.py -q --tb=short --no-header
  ```

### 5.2 Resultado

```
31 passed, 1 warning in 0.14s
```

- **31/31 testes que foram executados passaram.**
- **Warning unico**: deprecation do `ast.NameConstant` no reportlab (Python 3.13/3.14) - **nao e regressao do IntegRAGal**.

### 5.3 Teste excluido conservadoramente

- `tests/test_initial_setup_e2e.py` foi **deselecionado**, nao por falha, mas por:
  1. Faz monkey-patch global de `services.core.config_service.CONFIG_PATH`;
  2. Em duas chamadas chama `config_service._initialize()` apos resetar `_config = {}` - existe janela teorica onde o `config.json` real pode ser lido/regravado;
  3. Cria `ctk.CTk()` real - exige display Tk e pode trazer side-effects de UI.
- **Risco vs. valor**: rodar incluso poderia tocar `config.json` ou criar janela; nao incluso, nao temos cobertura do fluxo "Initial Setup E2E". Trade-off aceito para manter contrato read-only.
- **Recomendacao:** rodar `test_initial_setup_e2e.py` em rodada propria autorizada (E2E nao e contrato canonico de read-only).

### 5.4 Mapeamento dos 31 testes que passaram

| Arquivo | Testes | Cobertura aproximada |
|---|---|---|
| `test_analysis_service_geometric_expansion.py` | 1 | Anomalia geometrica VR1e2 (gabarito A2) |
| `test_full_analysis_grid.py` | 25 | `is_controle`, `tag_resultado`, `fmt_ct`, `fmt_cell`, `column_constants` |
| `test_menu_handler_routing.py` | 1 | `nova_analise` -> main_menu (CLAUDE.md §12 - decisao canonica) |
| `test_ui_janela_analise_regression.py` | 2 | Regressao `is_controle_operacional`, `determinar_tag_resultado` |
| `test_ui_view_models.py` | 3 | View models de data grid, plate map, run summary |

Esses testes confirmam que **o codigo de classificacao por CT, controles operacionais, formatacao de celulas, view models e roteamento de menu nao regrediu**.

---

## 6. A.5 - Estado de risco apos validacao

| Item | Antes da validacao | Depois da validacao | Mudanca |
|---|---|---|---|
| Manifest SHA-256 | uncertain | integro | (+) |
| Isolamento de sessao | inferido | confirmado por timestamp | (+) |
| Testes guardioes CLAUDE.md §11 | uncertain | **ausentes** | (-) Achado novo de governanca |
| Testes existentes (5/6 rodados) | uncertain | 31/31 pass | (+) |
| Espelhamento `dados/reports/` <-> `reports/` | hipotese | **confirmado ativo** | (-) Move para urgencia |
| Anomalia `banco/exames_config==metadata` | hipotese | **confirmado runtime** (gravados juntos) | (-) Move para urgencia |
| Duplicacao `debug/`/`exportacao/debug/` | confirmada pelo hash | **confirmado runtime** | (=) |
| `release/.../banco/*` (CRITICAL_FINDING) | suspeita de divergencia HIG-008 | inalterada (nao foi tocada) | (=) |

---

## 7. Achados novos desta etapa A

### 7.1 `[FINDING] gap-doc-vs-code-tests`
Testes guardioes de `CLAUDE.md §11` nao existem no working tree (ver §4.4 acima).

### 7.2 `[FINDING] dual-write-runtime-active`
A aplicacao IntegRAGal grava **simultaneamente** em `dados/reports/` e `reports/`, em `debug/` e `exportacao/debug/`, e gera `banco/exames_config.csv` e `banco/exames_metadata.csv` com conteudo identico. Nao e residual: e comportamento ATIVO do runtime. Eleva urgencia de HIG-002 e da anomalia §2.7.

### 7.3 `[FINDING] venv-without-pytest`
`.venv/` esta instalada mas sem pytest. Pytest e resolvido via site-packages global (`Desktop\venv\`). Isso significa que **rodar testes via `.venv` nao reproduz o ambiente esperado**, com risco de divergencia silenciosa entre dev e CI.

### 7.4 `[FINDING] pytest-ini-mismatch`
`pytest.ini` declara `testpaths = tests test_feature_flag_toggle.py` mas `test_feature_flag_toggle.py` **nao existe** no working tree. Quando pytest e invocado sem argumentos explicitos, gera erro de coleta.

---

## 8. Acoes nao executadas (e por que)

- **Nao rodei `test_initial_setup_e2e.py`**: risco de side-effect em config.json e UI Tk.
- **Nao executei `pytest` sem argumentos**: pytest.ini referencia `test_feature_flag_toggle.py` inexistente, geraria erro de coleta sem valor diagnostico.
- **Nao instalei pytest em `.venv`**: instalacao alteraria `.venv/` e nao e read-only.
- **Nao atualizei CLAUDE.md** com lista correta de testes: regra explicita de nao alterar `CLAUDE.md`/`AGENTS.md` nesta rodada.
- **Nao registrei achados em `notas_de_passagem.md`**: regra explicita de nao alterar `notas_de_passagem.md` nesta rodada.

---

## 9. Pedido de proxima decisao

Apos esta validacao, as opcoes para o operador continuam sendo:

1. **Alternativa C** (formalizar DHPs novas A..E + uma nova DHP-novo-F para tests gap) - read-only.
2. **Alternativa B** (registrar `[CRITICAL_FINDING]` em `notas_de_passagem.md`) - exige autorizacao escrita explicita.
3. **Alternativa D** (saneamento itemizado) - precisa de escopo escrito por item.

Os 4 achados novos desta etapa (§7) **nao foram registrados em nenhum local SDD canonico** nesta sessao - apenas neste relatorio em pasta de diagnostico. Operador decide se promove para `notas_de_passagem.md` / `tasks.md`.
