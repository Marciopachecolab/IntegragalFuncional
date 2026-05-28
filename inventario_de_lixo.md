# Inventário de Lixo (Auditoria ROT)

Este arquivo foi gerado pela skill `@auditoria-rot`. Conforme as regras do repositório (DEC-002, DEC-004, DEC-005 e HIG-005), os artefatos abaixo foram identificados como redundantes/obsoletos, porém **NÃO SERÃO EXCLUÍDOS**. Eles foram apenas listados e isolados via `.gitignore`.

## Arquivos Classificados como Apagar (lixo/morto) - AÇÃO BLOQUEADA

| Diretório / Padrão | Motivo | Restrição Aplicada |
| --- | --- | --- |
| `banco/*` (banco/usuarios.csv, banco/historico.db, etc.) | Dados reais de produção / fallback legado. | Bloqueado por DEC-002 e HIG-005. Mantidos em runtime. |
| `snapshots/encoding_backup_*` | Backups transientes. | Bloqueado por DEC-004. Mantidos em runtime. |
| `relatorio_final_corrida_*.json` | Output operacional gerado runtime. | Bloqueado por DEC-005. |
| `logs/*` | Logs de sistema volumosos transientes. | HIG-004. |
| `reports/` e `relatorios/` | Exportações de laudos finalizados. | HIG-004. |
| `.env`, `.env.txt` | Segredos locais. | HIG-004. |

## Conclusão da Auditoria
Nenhum arquivo listado acima foi apagado fisicamente. O arquivo `.gitignore` foi rigorosamente atualizado para impedir o rastreamento git e evitar vazamento de dados sensíveis para o repositório remoto.
