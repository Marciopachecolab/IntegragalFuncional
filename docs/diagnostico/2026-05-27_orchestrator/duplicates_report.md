# Relatorio de Duplicatas - Diagnostico Arquitetural read-only

> **Gerado em:** 2026-05-27 (rodada `antigravity-skill-orchestrator`).
> **Fonte:** `hash_manifest.csv` (3309 arquivos hashados, SHA-256).
> **Modo:** read-only. Nenhuma duplicata foi removida, movida ou alterada.

---

## 1. Resumo numerico

- Arquivos hashados (in-scope, exclui `.git/`, `.venv/`, `.agent/`, `.agents/`, `.cursor/`, `.github/`, `.qodo/`, `.vscode/`, `.claude/`, `.snapshots/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `build/`, `dist/`, `.tmp/`, `.tmp_zip/`): **3309**.
- Grupos com SHA-256 identico (>= 2 copias): **1427**.
- Arquivos envolvidos em duplicacao: **2984** (~90% do escopo!).
- Padrao dominante: artefatos runtime espelhados entre `reports/` e `dados/reports/` (rollout staging) + codigo-fonte espelhado em `release/app/`.

---

## 2. Grupos por categoria de origem (hipotese)

### 2.1 Espelhamento `dados/reports/` <-> `reports/` (runtime rollout)

- **Hipotese de origem:** processo de runtime de rollout grava o mesmo artefato em ambos os diretorios (provavelmente duplicacao acidental, possivelmente legado de migracao de "dados/" para topo).
- **Volume:** centenas de pares; 1265 arquivos em `reports/`, 1319 em `dados/` (dos quais boa parte em `dados/reports/`).
- **Risco de remocao:** medio. Pode quebrar idempotencia ou auditorias se algum codigo le de `dados/reports/` enquanto outro escreve em `reports/`. Exige inspecao de codigo (grep) antes de qualquer acao.
- **Recomendacao:** **NAO remover agora**. Abrir rodada HIG-002 (`reports/`, `relatorios/`, `logs/`) com:
  1. Grep de `dados/reports` e `reports/` em todo `*.py` para mapear leitores/gravadores;
  2. Decisao explicita de canon (provavelmente `reports/` permanece, `dados/reports/` deixa de ser gravado);
  3. Politica de retencao/arquivamento;
  4. Atualizacao do `.gitignore` se aplicavel (HIG-004 ja cobre).

### 2.2 Espelhamento `dados/logs/` <-> `logs/` (relatorios de corrida)

- **Hipotese:** mesmo mecanismo da secao 2.1.
- **Volume:** dezenas de pares de `relatorio_final_corrida_*.json`.
- **Anomalia notavel:** `logs/relatorio_final_corrida_last.json` tem o mesmo hash que `logs/relatorio_final_corrida_run_20260525t200321.json` **e** `dados/logs/relatorio_final_corrida_run_20260525t200321.json` -> 3 copias da mesma corrida com nomes diferentes.
- **Recomendacao:** **NAO remover agora**. Tratar como HIG-002 + HIG-007 (politica de retencao). Considerar se `_last.json` deve virar symlink ou alias regenerado, em rodada propria.

### 2.3 `relatorio_final_corrida_*.json` na raiz (HIG-007)

Confirmado por hash:
```
relatorio_final_corrida_last.json  SHA-256: 008E2A5E...B75733
relatorio_final_corrida_vr1.json   SHA-256: 008E2A5E...B75733  (IDENTICO)
```

- **Recomendacao:** **NAO remover agora**. HIG-007 ja resolveu documentalmente (Opcao A, 2026-05-15): `.gitignore` cobre, manifest HIG-008 exclui do release. Acao fisica fica para rodada HIG dedicada.

### 2.4 Codigo-fonte espelhado em `release/app/`

Confirmado por hash em mais de 20 pares dos arquivos mais pesados:
- `release/app/autenticacao/auth_service.py` ≡ `autenticacao/auth_service.py` (38045 bytes)
- `release/app/services/exam_registry.py` ≡ `services/exam_registry.py` (24874 bytes)
- `release/app/services/contract_catalog.py` ≡ `services/contract_catalog.py` (32081 bytes)
- `release/app/services/analysis_helpers.py` ≡ `services/analysis/analysis_helpers.py` (25506 bytes)
- `release/app/services/analysis_runtime_rollout.py` ≡ `services/analysis/analysis_runtime_rollout.py` (33208 bytes)
- `release/app/services/equipment_detector.py` ≡ `services/equipment/equipment_detector.py` (36033 bytes)
- `release/app/services/full_run_status_sync.py` ≡ `services/analysis/full_run_status_sync.py` (63946 bytes)
- `release/app/services/history_report.py` ≡ `services/reports/history_report.py` (39186 bytes)
- `release/app/services/operational_slo_governance.py` ≡ `services/legacy_audit/operational_slo_governance.py` (40732 bytes)
- `release/app/services/operational_tabular_viewer.py` ≡ `services/legacy_audit/operational_tabular_viewer.py` (41893 bytes)
- `release/app/exportacao/exportar_resultados.py` ≡ `exportacao/exportar_resultados.py` (27849 bytes)
- `release/app/ui/modules/*.py` ≡ `ui/modules/*.py` (varios)
- `release/app/utils/gui_utils.py` ≡ `utils/gui_utils.py` (38438 bytes)

- **Hipotese de origem:** `release/` foi povoado por copia direta da arvore fonte como parte da preparacao do pacote de release (HIG-008/REL-004 ja documentam um manifest e script de whitelist; aparentemente um snapshot de copia ja existe no working tree).
- **Risco de remocao:** baixo a medio, dependendo do estado do REL-004. O script `scripts/build_release_whitelist.ps1` opera em modo simulacao por padrao; portanto a presenca de `release/app/` no working tree pode ter origem em execucao anterior nao documentada.
- **Recomendacao:** **NAO remover agora**. Confirmar com o operador se `release/app/` deve permanecer como snapshot historico ou se deve ser regenerado on-demand. Se for regenerado, mover toda a pasta para fora do escopo de versionamento (ja deve estar fora — repo tem 0 arquivos rastreados).

### 2.5 `release/app/banco/` e `release/runtime_private/banco/` (CRITICO)

**`[CRITICAL_FINDING]`**: o manifest HIG-008 declara que `banco/*` NAO entra no release. Porem, o working tree contem ambos:
- `release/app/banco/credenciais.csv` (42 bytes)
- `release/runtime_private/banco/credenciais.csv` (42 bytes)
- `release/app/banco/usuarios.csv` (1158 bytes)
- `release/runtime_private/banco/usuarios.csv` (1158 bytes)
- `release/app/banco/sessoes.csv` (115 bytes)
- `release/runtime_private/banco/sessoes.csv` (115 bytes)

Hashes confirmam que sao seeds identicos a `banco_template/credenciais.csv`, `banco_template/test_creds.csv`, `banco_template/sessoes.csv`. **Conteudo nao foi aberto** - apenas hash + tamanho.

- **Hipotese de origem:** copia de `banco_template/` para `release/` durante experimento de packaging.
- **Risco de remocao:** ALTO se estiver associada a teste de instalacao em andamento; BAIXO se for residuo de packaging experimental.
- **Recomendacao:** **NAO remover agora**. **Pedir decisao humana** registrada em `notas_de_passagem.md` antes de qualquer acao, com referencia explicita a HIG-008 e a PRIV-001 (LGPD).

### 2.6 Seeds `banco/` espelhados em `dados/banco/`

Hashes confirmam:
- `banco\equipamentos.csv` ≡ `dados\banco\equipamentos.csv`
- `banco\placas.csv` ≡ `dados\banco\placas.csv`
- `banco\regras.csv` ≡ `dados\banco\regras.csv`
- `banco\usuarios.csv` ≡ `dados\banco\usuarios.csv` (SENSITIVE_NAME_MATCH)

- **Hipotese:** duplicacao por migracao parcial de seeds para `dados/banco/` (runtime).
- **Recomendacao:** **NAO remover agora**. Tratar em HIG-009 (planejamento `banco_template/` + `banco_runtime/`). Verificar se `dados/banco/` e leitura runtime ou copia legada.

### 2.7 `banco/exames_config.csv` ≡ `banco/exames_metadata.csv` (mesmo dir)

Dois arquivos diferentes no mesmo diretorio com mesmo hash (210 bytes, SHA `C0130F70...`). Sugere copia acidental ou geracao errada de um dos dois.

- **Recomendacao:** investigar manualmente qual e o canon, possivel `[FINDING]` em PRIV-001.

### 2.8 Logos em multiplas localizacoes (3 copias cada)

- `images/INTEGRAGAL.jpg` ≡ `ui/modules/INTEGRAGAL.jpg` ≡ `release/app/ui/modules/INTEGRAGAL.jpg` (51722 bytes cada -> ~155 KB)
- `images/logolacen.jpg` ≡ `ui/modules/logolacen.jpg` ≡ `release/app/ui/modules/logolacen.jpg` (225402 bytes cada -> ~676 KB)

- **Recomendacao:** consolidacao em `ui/modules/` ou `images/` como canon, com pointer documentado. Sem urgencia. Pode aguardar UI-AUD-001.

### 2.9 Demais grupos

- `debug/gal_login_fail.png` ≡ `exportacao/debug/gal_login_fail.png` (113959 bytes) - artefato de depuracao Selenium.
- `dados/reports/teste.xlsx` ≡ `reports/teste.xlsx` - mesmo padrao 2.1.
- Outros 1290+ grupos de duplicatas tem o mesmo padrao runtime do 2.1/2.2.

---

## 3. Avaliacao de risco consolidada

| Categoria | Volume estimado | Risco de remocao | Acao recomendada |
|---|---|---|---|
| 2.1 `dados/reports/` <-> `reports/` (rollout staging) | ~1250 pares | Medio | HIG-002 dedicada, grep antes de tudo |
| 2.2 `dados/logs/` <-> `logs/` (corridas) | ~20 pares | Medio | HIG-002 + HIG-007 |
| 2.3 raiz `relatorio_final_corrida_*.json` | 2 arquivos | Baixo | HIG-007 (ja resolvido documentalmente) |
| 2.4 `release/app/*.py` <-> source | ~50 arquivos | Medio | Validar REL-004 e regenerar on-demand |
| 2.5 `release/.../banco/*` | ~16 arquivos (sensiveis) | ALTO | **CRITICAL_FINDING** - decisao humana |
| 2.6 `banco/` <-> `dados/banco/` | 5 arquivos (sensiveis) | Medio-alto | HIG-009 + PRIV-001 |
| 2.7 `banco/exames_config.csv` ≡ `exames_metadata.csv` | 1 par | Baixo | Investigar canon |
| 2.8 Logos 3x | 2 logos | Baixo | UI-AUD-001 |
| 2.9 Outros | Diversos | Variavel | Cobertos em HIG/UI-AUD |

---

## 4. Itens marcados como `[CRITICAL_FINDING]`

1. `release/app/banco/credenciais.csv` e `release/runtime_private/banco/credenciais.csv` (e similares para `usuarios.csv`, `sessoes.csv`) - presenca em `release/` aparentemente contradiz o manifest HIG-008. **Aguarda decisao humana**. Nao abrir conteudo.

---

## 5. Acoes proibidas ate aprovacao humana

- Nao remover, mover, renomear, compactar ou alterar nenhum arquivo listado neste relatorio.
- Nao abrir conteudo de arquivos marcados `SENSITIVE_NAME_MATCH`.
- Nao executar scripts de limpeza (`scripts/limpeza_*.ps1`) sem rodada HIG-003 propria.

---

## 6. Proximos passos sugeridos

1. Operador revisa `[CRITICAL_FINDING]` da secao 2.5 e decide se autoriza registro em `notas_de_passagem.md`.
2. Rodada HIG-002 dedicada cobre 2.1/2.2 (espelhamento dados/reports e logs).
3. Rodada PRIV-001 + HIG-009 cobrem 2.5 e 2.6.
4. UI-AUD-001 cobre 2.8.
