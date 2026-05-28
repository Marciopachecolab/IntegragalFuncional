# Candidatos a Saneamento - Diagnostico Arquitetural read-only

> **Gerado em:** 2026-05-27.
> **Modo:** read-only. Nada foi removido, movido ou alterado.
> **Cruzamentos:** `docs/obsoletos/inventario_de_lixo.md`, `docs/specs/higienizacao_implantacao.md`, `duplicates_report.md` (rodada atual).

---

## 1. Disclaimer e legenda

- Nivel de confianca: `confirmado-evidencia` | `provavel` | `possivel` | `desconhecido`.
- Acao sugerida ocorre **apenas apos aprovacao humana**, em rodada HIG/PRIV/UI-AUD propria.
- Itens sem referencia textual sao classificados **"potencialmente orfao"** (nunca "orfao confirmado").
- Conteudo de arquivos sensiveis (`credenciais.csv`, `usuarios.csv`, `sessoes.csv`, `.env*`, `.db`, `.sqlite`) NAO foi aberto.

---

## 2. Candidatos a lixo de compilacao / cache (excluidos do escopo destrutivo)

Apenas para registro - **nao tocar**, ja estao fora do alcance de qualquer acao.

| Diretorio | Tamanho aprox. | Status | Cobertura |
|---|---|---|---|
| `.venv/` | 259 MB / 9494 arquivos | Cache de virtualenv | `.gitignore` HIG-004 |
| `dist/` | 125 MB / 1936 arquivos | Build PyInstaller | `.gitignore` HIG-004 |
| `build/` | 49 MB / 16 arquivos | Build PyInstaller | `.gitignore` HIG-004 |
| `__pycache__/` | 19 KB / 3 arquivos | Cache Python | `.gitignore` HIG-004 |
| `.pytest_cache/` | 3 KB | Cache Pytest | `.gitignore` HIG-004 |
| `.tmp/` | 0 KB (vazio) | Lixo temporario - **vazio** | HIG-001 (READ-ONLY) |
| `.tmp_zip/` | 0 KB (vazio) | Lixo temporario - **vazio** | HIG-001 |
| `.snapshots/` | 5 KB / 3 arquivos | Snapshots Tortoise (Windows)? Confirmar com operador | - |
| `snapshots/` | 0 KB | Encoding backups - HIG-006 ja resolvido (16 dirs vazios) | HIG-006 |

**Confianca:** confirmado-evidencia.
**Acao sugerida:** nenhuma. Manter exclusao no script de release (HIG-008).

---

## 3. Candidatos a arquivos duplicados (alta evidencia)

### 3.1 Espelhamento runtime `dados/reports/` <-> `reports/` (rollout staging)

- **Volume:** ~1250 pares (SHA-256 identico).
- **Confianca:** confirmado-evidencia.
- **Evidencia:** `duplicates_report.md §2.1` + 5 grupos de 8 copias listados.
- **Recomendacao:** mapear leitores/gravadores (`grep -r "dados/reports\|reports/"`) e canon em rodada HIG-002.
- **Acao sugerida apos aprovacao humana:** consolidar para `reports/` apenas; eliminar gravacao em `dados/reports/`; politica de retencao para `reports/`.

### 3.2 Espelhamento runtime `dados/logs/` <-> `logs/`

- **Volume:** ~20 pares.
- **Confianca:** confirmado-evidencia.
- **Recomendacao:** HIG-002 + HIG-007. Considerar substituir `logs/relatorio_final_corrida_last.json` por symlink/atalho regenerado.

### 3.3 `relatorio_final_corrida_last.json` ≡ `relatorio_final_corrida_vr1.json` na raiz

- **Confianca:** confirmado-evidencia (mesmo SHA-256 `008E2A5E...B75733`).
- **Status no projeto:** HIG-007 ja resolveu documentalmente (Opcao A, 2026-05-15); `.gitignore` cobre.
- **Recomendacao:** ja coberto; sem nova acao.

### 3.4 `release/app/*.py` <-> source-tree

- **Volume:** dezenas de arquivos Python identicos a `application/`, `autenticacao/`, `exportacao/`, `services/`, `ui/`, `utils/`.
- **Confianca:** confirmado-evidencia.
- **Hipotese de origem:** execucao previa nao documentada de copia de `release/app/`, possivelmente do script REL-004 (`scripts/build_release_whitelist.ps1`) ou snapshot manual.
- **Risco de remocao:** medio - confirmar com o operador se `release/app/` deve permanecer como snapshot ou se deve ser regenerado on-demand pelo script.
- **Acao sugerida apos aprovacao humana:** decidir se `release/` e gerado on-demand (apaga e regenera) ou versionado como artefato. Documentar em `docs/specs/higienizacao_implantacao.md`.

### 3.5 **`[CRITICAL_FINDING]`** `release/app/banco/` e `release/runtime_private/banco/`

- **Conteudo (por nome, sem abrir):** `credenciais.csv`, `usuarios.csv`, `sessoes.csv`, `test_creds.csv`, etc. - mesmos hashes de `banco_template/*`.
- **Conflito:** manifest HIG-008 declara `banco/*` excluido do release.
- **Confianca:** confirmado-evidencia (hash match).
- **Risco de remocao:** ALTO se for ativo de instalacao em curso; BAIXO se for residuo de packaging experimental.
- **Acao sugerida apos aprovacao humana:**
  1. Decisao humana registrada em `notas_de_passagem.md` autorizando ou nao manter os arquivos em `release/`;
  2. Se nao autorizado, mover (nao apagar) para `docs/obsoletos/release_banco_2026-05-27/` em rodada propria, apos baseline e backup;
  3. Atualizar `docs/specs/higienizacao_implantacao.md` para refletir o estado real (manifest HIG-008 atualmente nao reflete realidade do working tree).

### 3.6 `banco/` <-> `dados/banco/` (seeds replicados em runtime)

- **Confianca:** confirmado-evidencia (5 pares; `usuarios.csv` SENSITIVE_NAME_MATCH).
- **Recomendacao:** HIG-009 + PRIV-001 (auditoria LGPD).
- **Acao sugerida apos aprovacao humana:** decidir se `dados/banco/` e runtime gerado ou copia legada; se legado, mover para arquivo morto.

### 3.7 `banco/exames_config.csv` ≡ `banco/exames_metadata.csv` (mesmo diretorio)

- **Confianca:** confirmado-evidencia (mesmo SHA, 210 bytes).
- **Hipotese:** geracao duplicada ou erro de naming.
- **Acao sugerida apos aprovacao humana:** investigar manualmente qual e o canon; corrigir geracao.

### 3.8 Logos triplicados

- `images/INTEGRAGAL.jpg` ≡ `ui/modules/INTEGRAGAL.jpg` ≡ `release/app/ui/modules/INTEGRAGAL.jpg`
- `images/logolacen.jpg` ≡ `ui/modules/logolacen.jpg` ≡ `release/app/ui/modules/logolacen.jpg`
- **Confianca:** confirmado-evidencia.
- **Acao sugerida apos aprovacao humana:** consolidar em `ui/modules/` (proximo do consumo), referenciar de `images/` por copia controlada se necessario para documentacao. UI-AUD-001.

### 3.9 `debug/gal_login_fail.png` ≡ `exportacao/debug/gal_login_fail.png`

- **Confianca:** confirmado-evidencia.
- **Acao sugerida apos aprovacao humana:** consolidar em uma das duas localizacoes; possivelmente excluir de release.

---

## 4. Candidatos a arquivos temporarios / runtime na raiz

| Arquivo | Tamanho | Confianca | Origem hipotetica | Cobertura existente |
|---|---|---|---|---|
| `battery-report.html` | 136 KB | possivel | Relatorio Windows `powercfg /batteryreport`; nao parece artefato de projeto | NENHUMA - **potencialmente orfao** |
| `config.json.bak` | 8155 bytes | provavel | Backup automatico de `config.json` (8150 bytes); difere em 5 bytes | T-AUD-008-CFG ja tocou `config.json`; `.bak` nao mencionado |
| `revert_info.txt` | 4223 bytes | possivel | Anotacao manual de rollback; verificar se ainda e referenciado | NENHUMA - **potencialmente orfao** |
| `relatorio_final_corrida_last.json` | 2160 bytes | confirmado | Runtime dump (HIG-007) | HIG-007 (resolvida documentalmente) |
| `relatorio_final_corrida_vr1.json` | 2160 bytes | confirmado | Runtime dump (HIG-007), duplicata do anterior | HIG-007 |
| `.env.txt` | 12 bytes | confirmado | Marcador de ambiente; auditoria HIG-001 ja classificou como possivel sensivel | HIG-001 |
| `test_login.py` (raiz) | 471 bytes | possivel | Teste avulso na raiz; pytest provavelmente colhe via `tests/` | NENHUMA - investigar se conftest.py inclui ou exclui |
| `Integragal.spec` | 810 bytes | provavel | Spec PyInstaller para gerar `dist/` | Pode permanecer; nao incluir no release operacional |

**Acao sugerida apos aprovacao humana:**
- `battery-report.html`, `revert_info.txt`: confirmar com operador; se aprovado, mover para `docs/obsoletos/` em rodada propria.
- `config.json.bak`: investigar fonte (script auto?). Se manual, mover para baseline arquivado.
- `test_login.py`: validar com `conftest.py` se ainda esta no escopo de testes; se sim, manter; se nao, mover para `tests/` ou `docs/obsoletos/`.

---

## 5. Candidatos a arquivos orfaos (potenciais)

> Lembre-se: ausencia de referencia textual NAO implica "orfao confirmado". Todos abaixo sao **potencialmente orfaos** ate validacao de aprovacao humana e checagem ativa via grep/refatoracao.

| Caminho | Por que e candidato | Recomendacao |
|---|---|---|
| `battery-report.html` (raiz) | Nao tem nome compativel com produto | Confirmar com operador |
| `revert_info.txt` | Nao referenciado nos contratos SDD | Verificar `git log` (se houver) e operador |
| `scratch/*` | Nome sugere lixo de exploracao | Operador autoriza ou nao |
| `debug/*` | Pode ser legado de Selenium debug | Verificar se ainda e gerado |
| `data/` (alem de `dados/`) | Topologia: ha um `data/` e um `dados/` no topo - duplicidade lexical | Operador define canon (provavelmente `data/` para target topology, mas migracao depende de HIG) |
| `db/` (raiz) | Diretorio top-level pouco populado; confirmar uso | Operador |
| `analise/` | 6 arquivos; pode ser legado UI-AUD-001 | UI-AUD-001 |
| `core/` (1 arquivo top-level) | Conflito potencial com `application/`/`domain/` | Operador / UI-AUD |

**Acao sugerida apos aprovacao humana:** auditoria de imports (`grep -nR "from data\|from db\|from analise" --include="*.py"`) em rodada UI-AUD/T-AUD especifica antes de qualquer movimento.

---

## 6. Catalogos externos (`.agent/`, `.agents/`)

- `.agent/` (~4491 arquivos) e `.agents/` (~4495 arquivos) sao catalogos quase identicos de skills antigravity-awesome-skills + outros.
- **Hipotese:** instalacao redundante em duas paths para compatibilidade entre `claude-code` e variantes (Codex/Gemini/Cursor).
- **Confianca:** provavel.
- **Tamanho:** dezenas a centenas de MB combinados.
- **Cobertura:** nao parecem estar em `.gitignore` (verificar com operador).
- **Acao sugerida apos aprovacao humana:**
  1. Validar se sao realmente necessarios neste working tree (ou se podem ficar em `~/.claude/skills/` apenas);
  2. Se duplicidade for confirmada, manter apenas um (e linkar o outro), em rodada propria.
- **NAO incluir no release** sob nenhuma hipotese.

---

## 7. Cobertura cruzada com HIG-001..009

| Item desta rodada | Coberto por |
|---|---|
| `.tmp/`, `.tmp_zip/`, `.env.txt` | HIG-001 |
| `reports/`, `logs/`, `relatorios/`, `test_history.csv` | HIG-002 |
| `scripts/limpeza_*.ps1` | HIG-003 |
| `.gitignore` | HIG-004 |
| `banco/*` legado | HIG-005, DEC-002 |
| `snapshots/encoding_backup_*` | HIG-006 |
| `relatorio_final_corrida_*.json` | HIG-007, DEC-005 |
| Manifest do release | HIG-008 |
| Bootstrap `banco_template/` + `banco_runtime/` | HIG-009 |
| PRIV-001 (LGPD `banco/*`) | PRIV-001 |
| Extensoes `.gitignore` para CSVs operacionais | GIG-001 |

Esta rodada **complementa** os itens acima com **evidencia de hash** e **deteccao de espelhamento `dados/` <-> `reports/`/`logs/` + `release/` <-> source**, nao resolvendo nenhum deles.

---

## 8. Itens marcados como `[CRITICAL_FINDING]`

1. `release/app/banco/credenciais.csv`, `release/runtime_private/banco/credenciais.csv` e arquivos correlatos com nomes sensiveis (ver `duplicates_report.md §2.5`). Aguarda decisao humana.

---

## 9. Acoes proibidas ate aprovacao humana

- Nao excluir, mover, renomear, compactar ou arquivar nenhum item desta lista.
- Nao executar `scripts/limpeza_logs_reports.ps1`, `scripts/limpeza_prioridade_alta.ps1` ou similares.
- Nao executar `scripts/build_release_whitelist.ps1 -Execute`.
- Nao abrir conteudo de arquivos sensiveis (`credenciais.csv`, `test_creds.csv`, `usuarios.csv`, `sessoes.csv`, `.env*`, `.db`, `.sqlite`).
- Nao alterar `.gitignore` adicional sem rodada HIG-004 propria.
- Nao classificar nenhum arquivo desta lista como "orfao confirmado".
