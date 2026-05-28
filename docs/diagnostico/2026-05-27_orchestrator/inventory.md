# Inventario do Repositorio - Diagnostico Arquitetural read-only

> **Gerado em:** 2026-05-27.
> **Escopo:** working tree do projeto IntegRAGal.
> **Modo:** read-only. Nenhuma modificacao realizada.

---

## 1. Arvore resumida (1o nivel)

```
<root>/
  AGENTS.md                          (23.214 bytes - canonico SDD)
  CLAUDE.md                          (23.214 bytes - canonico SDD, identico a AGENTS.md)
  README.md                          ( 7.264 bytes)
  config.json                        ( 8.150 bytes - template/local runtime)
  config.json.bak                    ( 8.155 bytes - **potencialmente orfao**)
  main.py                            ( 9.986 bytes)
  models.py                          ( 2.770 bytes)
  conftest.py                        ( 3.214 bytes)
  pytest.ini                         (   192 bytes)
  requirements.txt                   (   449 bytes)
  test_login.py                      (   471 bytes - na raiz, possivel orfao)
  Integragal.spec                    (   810 bytes - PyInstaller)
  notas_de_passagem.md               (63.859 bytes - log vivo SDD)
  .editorconfig                      (   493 bytes)
  .env.txt                           (    12 bytes - HIG-001, sensivel-by-name)
  .gitattributes                     (   515 bytes)
  .gitignore                         (16.124 bytes - HIG-004)
  battery-report.html                (136.689 bytes - **potencialmente orfao**)
  revert_info.txt                    ( 4.223 bytes - **potencialmente orfao**)
  relatorio_final_corrida_last.json  ( 2.160 bytes - HIG-007)
  relatorio_final_corrida_vr1.json   ( 2.160 bytes - HIG-007, duplicata)

  application/        17 files       (regras de aplicacao SDD)
  autenticacao/        3 files       (auth ativa - DEC-003)
  analise/             6 files       (legado UI-AUD-001?)
  banco/              10 files       (seeds legados - DEC-002)
  banco_runtime/                     (vazio ou nao listado - investigar)
  banco_template/     20 files       (seeds template - HIG-009)
  browser/             4 files       (Selenium global browser)
  config/             46 files       (incl. contracts/equipment/*.json)
  core/                1 file        (top-level, possivel legado)
  dados/           1.319 files       (runtime dados/banco, dados/reports, dados/logs, dados/dados/...)
  data/                1 file        (top-level placeholder?)
  db/                  1 file        (top-level, possivel legado)
  debug/               8 files       (Selenium debug PNG/HTML)
  docs/               16 files       (incl. docs/specs/, docs/obsoletos/)
  domain/              9 files       (regras puras - sem pandas apos T-AUD-001)
  exportacao/         11 files       (formato + envio GAL)
  extracao/            3 files
  images/              3 files       (logos - duplicados em ui/modules/)
  interface/           7 files       (UI customtkinter)
  logs/               25 files       (sistema.log + relatorio_final_corrida_*.json)
  relatorios/          5 files       (relatorios manuais)
  release/           287 files       (HIG-008 / REL-004 - snapshot suspeito)
  reports/         1.263 files       (runtime - rollout staging + corridas)
  scratch/             3 files       (lixo de exploracao?)
  scripts/            36 files       (incl. limpeza_*.ps1 - HIG-003)
  services/           90 files       (cluster amplo - DT-002)
  sql/                 3 files
  test_data/           4 files
  tests/               6 files       (pytest)
  ui/                 49 files       (CustomTkinter UI ativa)
  utils/              31 files

  .specify/                          (SpecKit constitucional - INTOCAVEL)
    memory/constitution.md
  .agent/          4.491 files       (catalogo de skills externos - excluido)
  .agents/         4.495 files       (catalogo de skills externos - excluido)
  .claude/                           (config Claude Code - excluido)
  .cursor/                           (config Cursor - excluido)
  .github/                           (workflows - excluido)
  .qodo/                             (excluido)
  .vscode/                           (excluido)
  .git/                              (excluido)
  .venv/           9.494 files       (259 MB - excluido)
  build/              16 files       ( 49 MB - excluido)
  dist/            1.936 files       (125 MB - excluido)
  .pytest_cache/       2 files       (excluido)
  __pycache__/         3 files       (excluido)
  .tmp/                              (vazio - HIG-001)
  .tmp_zip/                          (vazio)
  .snapshots/          3 files       (5 KB - confirmar com operador)
  snapshots/                         (vazio - HIG-006 ja resolveu)
```

---

## 2. Principais diretorios (in-scope)

Os 5 maiores em quantidade de arquivos:
1. `dados/` (1319 arquivos, 10.7 MB) - runtime de banco/reports/logs.
2. `reports/` (1263 arquivos, 2.0 MB) - artefatos runtime de rollout staging + corridas.
3. `release/` (287 arquivos, 2.7 MB) - **snapshot de packaging** (espelha `application/`, `autenticacao/`, `services/`, `ui/`, `exportacao/`, `utils/`, `banco/`).
4. `services/` (90 arquivos) - **DT-002 registrada** (cluster amplo, T-AUD-010 pendente).
5. `ui/` (49 arquivos).

Os 5 maiores em volume:
1. `.venv/` (259 MB) - excluido.
2. `dist/` (125 MB) - excluido.
3. `build/` (49 MB) - excluido.
4. `dados/` (10.7 MB) - in-scope.
5. `logs/` (5.1 MB) - in-scope (incl. `sistema.log` 4.69 MB).

---

## 3. Tipos de arquivos encontrados (in-scope, exclui catalogos)

| Extensao | Quantidade aproximada |
|---|---|
| `.json` | ~2400 (sendo ~2500 rollout staging em `reports/` + `dados/reports/`) |
| `.py` | ~370 (excluindo catalogos externos) |
| `.md` | ~30 (excluindo catalogos externos; `docs/` + raiz) |
| `.csv` | ~80 (banco, dados, release, logs) |
| `.txt` | ~10 |
| `.html` | ~5 (incl. battery-report) |
| `.xlsx` | ~6 |
| `.ps1` | ~11 (scripts/, scripts/limpeza_*) |
| `.bak` | 1 (config.json.bak) |
| `.db` / `.sqlite` | 3 (banco_template/historico.db, banco_template/usuarios.db, dados/banco/historico.db) |
| `.png` / `.jpg` / `.jpeg` | ~15 (incl. logos duplicados, debug PNGs) |
| `.spec` | 1 (Integragal.spec) |
| `.sql` | 3 |

> Catalogos externos `.agent/` + `.agents/` adicionam ~10.000 arquivos `.md`/`.json`/`.py`/`.sh`/`.patch`/`.xsd`/etc, **fora do escopo de projeto** mas presentes no working tree.

---

## 4. Arquivos potencialmente sensiveis (por nome - **conteudo nao foi aberto**)

Conforme regra de seguranca de `CLAUDE.md §9`, apenas inventario por nome + tamanho + hash.

| Caminho | Tamanho | Politica aplicavel |
|---|---|---|
| `.env.txt` | 12 bytes | HIG-001 - nao distribuir |
| `banco/credenciais.csv` | (nao listado individualmente, ver `banco/`) | DEC-002 / PRIV-001 |
| `banco/test_creds.csv` | 42 bytes | PRIV-001 |
| `banco/usuarios.csv` | 439 bytes | PRIV-001 - SENSITIVE_NAME_MATCH |
| `banco/sessoes.csv` | (verificar) | PRIV-001 |
| `banco_template/credenciais.csv` | 42 bytes | bootstrap |
| `banco_template/test_creds.csv` | 42 bytes (mesmo hash de credenciais.csv) | bootstrap, mas duplicacao suspeita |
| `banco_template/usuarios.csv` | 1159 bytes | bootstrap |
| `banco_template/sessoes.csv` | 115 bytes | bootstrap |
| `banco_template/usuarios.db` | 24576 bytes | bootstrap |
| `banco_template/historico.db` | 3.15 MB | bootstrap |
| `banco/historico.db` | 532480 bytes | runtime |
| `dados/banco/historico.db` | 131072 bytes | runtime |
| `dados/banco/usuarios.csv` | 439 bytes (== `banco/usuarios.csv`) | SENSITIVE_NAME_MATCH |
| **`release/app/banco/credenciais.csv`** | **42 bytes** | **`[CRITICAL_FINDING]` - viola HIG-008** |
| **`release/runtime_private/banco/credenciais.csv`** | **42 bytes** | **`[CRITICAL_FINDING]` - viola HIG-008** |
| **`release/app/banco/usuarios.csv`** | **1158 bytes** | **`[CRITICAL_FINDING]`** |
| **`release/runtime_private/banco/usuarios.csv`** | **1158 bytes** | **`[CRITICAL_FINDING]`** |
| **`release/app/banco/sessoes.csv`** | **115 bytes** | **`[CRITICAL_FINDING]`** |
| `relatorio_final_corrida_*.json` (varias localizacoes) | 2.160 - 23.416 bytes | HIG-007 (raiz resolvida documentalmente) |
| `dados/logs/sistema.log` | 6.74 MB | HIG-002 - retencao |
| `logs/sistema.log` | 4.69 MB | HIG-002 - retencao |

---

## 5. Arquivos grandes (>= 1 MB)

Conforme listagem Fase A:

| Path | MB |
|---|---|
| `dados/logs/sistema.log` | 6.74 |
| `logs/sistema.log` | 4.69 |
| `banco_template/historico.db` | 3.15 |
| `relatorios/*` | (todos < 100 KB) |
| (assets em `.agent/`/`.agents/` foram excluidos do escopo do projeto) |

---

## 6. Diretorios de cache / build / saida

| Diretorio | Tamanho | Quantidade | Politica |
|---|---|---|---|
| `.venv/` | 259 MB | 9494 | `.gitignore` HIG-004 |
| `dist/` | 125 MB | 1936 | `.gitignore` HIG-004 |
| `build/` | 49 MB | 16 | `.gitignore` HIG-004 |
| `__pycache__/` (top) | 19 KB | 3 | `.gitignore` HIG-004 |
| `.pytest_cache/` | 3 KB | 2 | `.gitignore` HIG-004 |
| `.tmp/` | 0 KB | 0 | HIG-001 |
| `.tmp_zip/` | 0 KB | 0 | (verificar com operador) |
| `snapshots/` | 0 KB | 0 | HIG-006 (16 dirs vazios) |
| `.snapshots/` | 5 KB | 3 | (verificar com operador) |

---

## 7. Catalogos externos (excluidos do escopo destrutivo)

- `.agent/` (~4491 arquivos) e `.agents/` (~4495 arquivos) - **catalogos de skills externos** (antigravity-awesome-skills, microsoft, etc). Nao parecem ser dependencia funcional do produto IntegRAGal. Tratados como referencia em todas as fases.
- Recomenda-se decisao formal sobre se permanecem no working tree ou se sao movidos para `~/.claude/skills/` (DHP-novo-D, ver `Specs_overview_diagnostic.md §6`).

---

## 8. Estado de versionamento (git)

- Branch atual: `master` (e nao `main`).
- Arquivos rastreados: **0** (`git ls-files | wc -l == 0`).
- Arquivos em working tree (incluindo nao rastreados): mais de 12.000 in-scope.
- Conclusao: o repositorio **nao esta sob controle ativo de git** neste working tree, embora `.git/` exista. Isso ja era nota da auditoria HIG (`docs/specs/higienizacao_implantacao.md §1`: "0 arquivos rastreados e 2586 arquivos nao rastreados").

---

## 9. Observacoes de seguranca

- Conteudo de arquivos sensiveis NAO foi aberto nesta rodada (regra `CLAUDE.md §9`).
- Hashes SHA-256 calculados apenas para registrar identidade, sem inspecao de conteudo.
- Nenhuma credencial, token, senha ou caminho operacional foi registrado em memoria ou em qualquer artefato.

---

## 10. Arquivos criados nesta pasta (`docs/diagnostico/2026-05-27_orchestrator/`)

1. `plan.md` (consolidacao final - ver Fase F)
2. `inventory.md` (este arquivo)
3. `hash_manifest.csv` (3309 linhas + cabecalho; 517 KB)
4. `duplicates_report.md`
5. `cleanup_candidates.md`
6. `AGENTS_overview.md`
7. `Specs_overview_diagnostic.md`

Nenhum outro arquivo foi tocado.
