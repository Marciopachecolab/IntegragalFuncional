import re

file_path = "c:/Users/marci/Downloads/Integragal - Backup - 20260128_151811/ui/janela_analise_completa.py"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add imports
content = content.replace(
    "from utils.logger import registrar_log\nfrom utils.after_mixin import AfterManagerMixin",
    "from utils.logger import registrar_log\nfrom utils.after_mixin import AfterManagerMixin\nfrom ui.components.scientific_data_grid import ScientificDataGrid\nfrom application.contracts.ui_view_models import DataGridRowViewModel"
)

# 2. Update init
content = content.replace(
    "        # Criar TreeView inicial\n        self._criar_treeview()\n        \n        # Popular tabela\n        self._popular_tabela()",
    "        # Criar ScientificDataGrid inicial\n        self._criar_scientific_grid()\n        \n        # Popular tabela\n        self._popular_tabela()"
)

# 3. Replace methods
# We will use regex to find from "def _criar_treeview(self):" until "def _selecionar_todos(self):"
pattern = r"    def _criar_treeview\(self\):.*?    def _selecionar_todos\(self\):"

new_methods = """    def _criar_scientific_grid(self):
        \"\"\"Instancia o ScientificDataGrid no lugar do antigo Treeview.\"\"\"
        if hasattr(self, 'scientific_grid') and self.scientific_grid:
            self.scientific_grid.destroy()
            
        self.scientific_grid = ScientificDataGrid(
            self.table_frame,
            on_toggle_select=self._on_grid_toggle_select
        )
        self.scientific_grid.pack(fill="both", expand=True)
        
    def _on_grid_toggle_select(self, well: str, new_state: bool):
        \"\"\"Callback invocado pelo grid quando o usuário clica no checkbox.\"\"\"
        # Atualiza o dataframe sem forçar re-render da tabela toda
        mask = self.df_analise["Poço"] == well
        self.df_analise.loc[mask, "Selecionado"] = new_state
        
    def _popular_tabela(self):
        \"\"\"Converte o df_analise em ViewModels e delega ao ScientificDataGrid para chunking.\"\"\"
        if not hasattr(self, 'scientific_grid') or not self.scientific_grid:
            return
            
        view_models = []
        result_cols = listar_colunas_alvo(self.df_analise.columns)
        
        for index, row in self.df_analise.iterrows():
            well = str(row.get("Poço", ""))
            sample = str(row.get("Amostra", ""))
            
            # Construir summary
            summary_parts = []
            for res_c in result_cols:
                ct_c = res_c.replace("Resultado ", "CT ")
                if ct_c in self.df_analise.columns:
                    ct_val = row[ct_c]
                    res_val = row[res_c]
                    alvo = res_c.replace("Resultado ", "")
                    ct_f = _formatar_valor_celula(ct_c, ct_val)
                    res_f = _formatar_valor_celula(res_c, res_val)
                    # res_f geralmente é 'Detectado' ou 'Não Detectável', etc.
                    summary_parts.append(f"{alvo}: {ct_f} ({str(res_f)[:3]})")
            
            targets_summary = " | ".join(summary_parts)
            tag_cor = _determinar_tag_resultado(row) or "indeterminado"
            
            # Condições de UI
            is_control = any(ctrl in sample.upper() for ctrl in ["CN", "CP", "NEG", "POS"])
            is_disabled = (tag_cor == "invalido")
            
            # Para controles e inválidos, desmarcamos forçadamente e travamos seleção na source of truth
            if is_control or is_disabled:
                is_selected = False
                self.df_analise.at[index, "Selecionado"] = False
            else:
                is_selected = bool(row.get("Selecionado", False))
                
            vm = DataGridRowViewModel(
                well=well,
                sample=sample,
                targets_summary=targets_summary,
                result_tag=tag_cor,
                is_selected=is_selected,
                is_disabled=is_disabled,
                is_control=is_control
            )
            view_models.append(vm)
            
        self.scientific_grid.populate(view_models)

    def _selecionar_todos(self):"""

content = re.sub(pattern, new_methods, content, flags=re.DOTALL)

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated janela_analise_completa.py successfully!")
