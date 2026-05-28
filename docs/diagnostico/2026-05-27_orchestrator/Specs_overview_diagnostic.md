# Specs_overview_diagnostic - Mapa de leitura dos specs SDD

> **Aviso:** este arquivo NAO e fonte de verdade funcional. Em IntegRAGal a fonte canonica e a pasta `docs/specs/`. Este arquivo apenas **mapeia** o que esta confirmado em codigo, o que esta confirmado em documentacao, o que e inferido, lacunas, decisoes pendentes e riscos de divergencia.

> **Regra de nao-alucinacao:** todas as referencias sao etiquetadas como `confirmado-codigo` | `confirmado-doc` | `inferido` | `lacuna` | `decisao-pendente` | `requer-validacao-humana`.

---

## 1. Estado canonico das fontes SDD

| Arquivo | Tamanho | Status | Papel |
|---|---|---|---|
| [`docs/specs/requirements.md`](../../specs/requirements.md) | (ver hash_manifest) | confirmado-doc | Requisitos, CA, GAP, BUG, TEST, DEC |
| [`docs/specs/design.md`](../../specs/design.md) | confirmado-doc | confirmado-doc | Arquitetura, fluxos, contratos, DT-001..003, LIM-001..003 |
| [`docs/specs/tasks.md`](../../specs/tasks.md) | confirmado-doc | confirmado-doc | T01..T24, E01..E07, R01..R10, T-AUD-001..014 |
| [`docs/specs/equipment_legacy_deprecation.md`](../../specs/equipment_legacy_deprecation.md) | confirmado-doc | confirmado-doc | Deprecacao controlada de equipamentos |
| [`docs/specs/plano_equipamentos_sdd.md`](../../specs/plano_equipamentos_sdd.md) | confirmado-doc | confirmado-doc | Documento historico-orientador |
| [`docs/specs/higienizacao_implantacao.md`](../../specs/higienizacao_implantacao.md) | confirmado-doc | confirmado-doc | Plano HIG H0..H7 |
| [`docs/specs/operations_plan.md`](../../specs/operations_plan.md) | confirmado-doc | confirmado-doc | Plano operacional |
| [`docs/specs/ui_spec.md`](../../specs/ui_spec.md) | confirmado-doc | confirmado-doc | Spec UI |
| [`docs/specs/inventario_services.md`](../../specs/inventario_services.md) | confirmado-doc | confirmado-doc | Inventario de `services/` (DT-002 / T-AUD-010) |
| [`.specify/memory/constitution.md`](../../../.specify/memory/constitution.md) | confirmado-doc | confirmado-doc | Constituicao SpecKit (regra suprema) |

Nenhum desses arquivos foi alterado nesta rodada.

---

## 2. Funcionalidades confirmadas no codigo (`confirmado-codigo`)

Estas funcionalidades sao verificaveis por inspecao direta de codigo no working tree. Esta rodada nao abriu cada arquivo individualmente; **a confirmacao se da pelo cruzamento entre nomes/paths no `hash_manifest.csv` e os topicos definidos em `CLAUDE.md`**. Sempre que possivel, prefira `Grep` direto sobre o caminho indicado.

| Funcionalidade | Path canonico | Validacao recomendada |
|---|---|---|
| Classificacao por CT (VR1e2 / ZDC, bordas 8.01-40.0) | `domain/ct_rules.py` (sem `pandas` - T-AUD-001) | `Grep "math.isnan" domain/ct_rules.py` |
| Resultado_geral com prioridade Invalido > Indeterminado > Detectavel > Nao Detectavel | `domain/` (ct_rules + classificacao) | `Grep -i "Resultado_geral" domain/` |
| Fail-closed de escopo | `domain/exam_scope.py` + `application/` | `Grep "ExamForaDoEscopoError"` |
| Idempotencia GAL (dual-key 4+N) | `application/gal_send_use_case.py` | `Grep "idempotency_key" application/` |
| Mapeamento de placa (contrato `{mapeamento, parte, numero_extracao, caminho_arquivo}`) | `application/extraction_plate_mapping_use_case.py`, `ui/modules/extraction_plate_mapping.py` | `Grep "abrir_mapeamento_extracao"` |
| Contratos de equipamentos | `config/contracts/equipment/*.json` | `Glob "config/contracts/equipment/*.json"` |
| Matriz de autorizacao | `application/access_control.py` | `Grep "access_control"` |
| Autenticacao runtime ativa | `autenticacao/auth_service.py` + `autenticacao/login.py` | `Grep "auth_service\|login" autenticacao/` |
| Legado autenticacao bloqueado em runtime | `core/authentication/user_manager.py` (DEC-003, neutralizado por T-AUD-004B) | `Grep -nR "user_manager" tests/test_auth_legacy_user_manager*` |
| UI menu_handler -> mapeamento extracao | `ui/menu_handler.py::abrir_busca_extracao` | `Grep "abrir_busca_extracao"` |

**Status:** confirmado-doc (CLAUDE.md menciona explicitamente); validacao final em codigo recomendada antes de qualquer refatoracao.

---

## 3. Funcionalidades confirmadas em documentacao (`confirmado-doc`)

Estas estao formalmente declaradas nas fontes SDD listadas em §1. Resumo cruzado com `CLAUDE.md`:

- **Escopo ativo obrigatorio**: `VR1e2 Biomanguinhos 7500` e `ZDC BioManguinhos` (CLAUDE.md §2).
- **Stack**: Python 3.x, CustomTkinter/Tkinter, Pandas/OpenPyXL, Selenium+seleniumrequests, CSV/JSON + SQLite-first (CLAUDE.md §3).
- **Linguagem ubiqua**: glossario canonico (CLAUDE.md §5).
- **Regras de arquitetura**: `domain/` sem pandas, `application/` orquestra com DTOs, `services/` cluster amplo (DT-002), `ui/`/`interface/` sem regra clinica duplicada (CLAUDE.md §6).
- **Regras de operacao**: multiusuario apto-com-restricoes; Instalacao Inicial funcional-com-restricoes; `shared_storage.required=true` exige `data_root` + `allowed_roots`; `config.json` versionado e template (CLAUDE.md §7).
- **Politica HIG H0..H7**: 9 fases formais, REL-004 com `scripts/build_release_whitelist.ps1` (modo simulacao), HIG-008 manifest documental (`docs/specs/higienizacao_implantacao.md`).
- **Politica DEC**: DEC-001..008 + DEC-010 resolvidas; nenhuma DHP pendente (CLAUDE.md §15).
- **Dividas tecnicas**: DT-001 (RESOLVIDA), DT-002 (services/), DT-003 (core/authentication/user_manager).
- **Limitacoes**: LIM-001 (config.json), LIM-002 (mojibake corrigido), LIM-003 (`banco/*` legados).

Nenhuma destas e reaberta nesta rodada.

---

## 4. Funcionalidades inferidas (`inferido`)

Inferencias desta rodada, **nao validadas em codigo**, todas marcadas como inferido:

- **Inferido:** `release/app/` foi gerado por copia direta da arvore fonte (com base em SHA-256 identico para >20 arquivos `.py`). **Validacao recomendada:** localizar entrada de `git log` ou registro de execucao do `scripts/build_release_whitelist.ps1` que justifique.
- **Inferido:** `dados/reports/` e `reports/` sao gravados pelo mesmo modulo de runtime de rollout, possivelmente apos refatoracao incompleta de path. **Validacao recomendada:** `Grep -nR "dados/reports\|reports/" --include="*.py"` para localizar leitores/gravadores.
- **Inferido:** `dados/banco/` recebe seeds copiados em runtime a partir de `banco/` ou `banco_template/`. **Validacao recomendada:** `Grep` por `dados/banco` em `services/`, `application/`.
- **Inferido:** `images/` e legado pre-UI; `ui/modules/` e canon de UI ativo (logos triplicados sugerem ausencia de canon documentado).
- **Inferido:** `data/` (vazio ou quase) na raiz pode ser placeholder para nova topologia.
- **Inferido:** `db/` na raiz pode ser legado de migracao parcial.

---

## 5. Lacunas (`lacuna`)

Lacunas detectadas nesta rodada, ainda nao registradas em `tasks.md`:

- **Lacuna L-D01**: `docs/specs/higienizacao_implantacao.md §HIG-008` declara `banco/*` excluido do release, mas o working tree contem `release/app/banco/` e `release/runtime_private/banco/` com seeds (incluindo `credenciais.csv`, `usuarios.csv`, `sessoes.csv`). Documento e realidade divergem. **Requer-validacao-humana.**
- **Lacuna L-D02**: nao existe canon documentado para a duplicacao `dados/reports/` <-> `reports/` (rollout staging). Cobertura parcial em HIG-002, mas sem decisao tecnica sobre qual e canon.
- **Lacuna L-D03**: ausencia de canon para localizacao de assets graficos (`images/` vs `ui/modules/` vs `release/app/ui/modules/`).
- **Lacuna L-D04**: nao ha registro SDD do uso (ou nao-uso) de `data/`, `db/`, `core/` (top-level), `analise/` em runtime.
- **Lacuna L-D05**: `battery-report.html` (136 KB na raiz) nao tem origem documentada.
- **Lacuna L-D06**: `config.json.bak` (8155 bytes) nao tem origem documentada nem politica de retencao.
- **Lacuna L-D07**: `revert_info.txt` (4223 bytes) - finalidade nao documentada.
- **Lacuna L-D08**: catalogos `.agent/` e `.agents/` (~9000 arquivos cada) sao mantidos em duplicidade dentro do projeto - nao ha registro SDD do porque.

---

## 6. Decisoes pendentes (`decisao-pendente`)

Conforme `tasks.md §10` (consolidado em CLAUDE.md §15.2): **nenhuma DHP pendente** apos DEC-002.

Decisoes **abertas nesta rodada** que precisam de DHP nova:

- **DHP-novo-A (sugerido)**: politica de `release/app/` - regenerar on-demand vs. manter como snapshot versionado?
- **DHP-novo-B (sugerido)**: tratamento de `release/.../banco/*` (seeds em release) frente a HIG-008.
- **DHP-novo-C (sugerido)**: canon de path para artefatos runtime - `reports/` ou `dados/reports/`?
- **DHP-novo-D (sugerido)**: politica para catalogos `.agent/` + `.agents/` dentro do working tree.
- **DHP-novo-E (sugerido)**: politica para `battery-report.html`, `revert_info.txt`, `config.json.bak`.

Nenhuma dessas e implementada nesta rodada; apenas registradas para abertura formal pelo operador.

---

## 7. Riscos de divergencia (`requer-validacao-humana`)

Divergencias **observadas por evidencia de hash** que podem indicar codigo, doc e comportamento real fora de sincronia:

| Risco | Categoria | Evidencia | Recomendacao |
|---|---|---|---|
| Manifest HIG-008 declara `banco/*` excluido do release, mas working tree tem `release/.../banco/*` | divergencia doc vs. realidade | hash match com `banco_template/*` | Abrir DHP-novo-B; **`[CRITICAL_FINDING]`** registrado em `duplicates_report.md §2.5` |
| `release/app/*.py` ≡ `services/*.py` e `ui/modules/*.py` | divergencia processo vs. doc (REL-004 documenta script em modo simulacao) | hash match | Validar origem (script ja executado? snapshot manual?) |
| `dados/reports/*` ≡ `reports/*` | divergencia codigo runtime vs. doc | hash match em 1250+ pares | HIG-002 dedicada; `Grep` em runtime de rollout |
| `banco/exames_config.csv` ≡ `banco/exames_metadata.csv` | possivel bug de geracao | hash identico, nomes distintos no mesmo dir | Investigar geracao em codigo |
| 9000+ arquivos em `.agent/` + `.agents/` sem politica de release | risco de inflar repositorio | inventario | DHP-novo-D |

---

## 8. Mapa de prioridade sugerido para acoes futuras (sem implementar)

Ordem de tratamento sugerida (apos aprovacao):

1. `[CRITICAL_FINDING]` `release/.../banco/*` (DHP-novo-B + HIG-008 fix).
2. Validacao de origem do espelhamento `release/app/*.py` (DHP-novo-A).
3. HIG-002 dedicada para `dados/reports/` <-> `reports/` (canon).
4. PRIV-001 + HIG-009 para `banco/*` <-> `dados/banco/` <-> `banco_template/`.
5. UI-AUD-001 + L-D03 para consolidar logos.
6. L-D08 para catalogos `.agent/`+`.agents/`.
7. L-D05/L-D06/L-D07 para artefatos avulsos na raiz.

---

## 9. O que NAO foi feito nesta rodada (intencionalmente)

- Nao foi reescrita nenhuma das fontes SDD em `docs/specs/*`.
- Nao foi alterado o `tasks.md`.
- Nao foi aberto conteudo de arquivos sensiveis.
- Nao foi reabordada nenhuma DEC ja resolvida.
- Nao foi criada nova T-AUD nem novo HIG ID - apenas sugeridos como DHP-novo-A..E (operador formaliza).
