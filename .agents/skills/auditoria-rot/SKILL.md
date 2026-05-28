---
name: "auditoria-rot"
description: "Realiza análise ROT (Redundante, Obsoleto e Trivial) no sistema local."
---
# PROTOCOLO DE AUDITORIA ROT
1. Analise todos os arquivos da pasta IntegraGal.
2. Classifique em: Apagar (lixo/morto), Desconsiderar (doc velha), Alterar (acoplado) ou Manter (núcleo funcional).
3. Use '! ls -R' para mapear sem gastar tokens lendo tudo.
4. Gere o arquivo 'inventario_de_lixo.md' com a lista para deleção.
