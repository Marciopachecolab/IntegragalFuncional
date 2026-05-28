# -*- coding: utf-8 -*-
"""
Pagina de mapeamento da placa de extracao com preview visual 8x12.

Contrato de retorno: {"mapeamento": df, "parte": parte,
                      "numero_extracao": str|None, "caminho_arquivo": str}
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from application.extraction_plate_mapping_use_case import (
    ExtractionMappingResult,
    build_extraction_mapping,
)

_ROWS_LABELS = list("ABCDEFGH")
_LINHAS_GRID = _ROWS_LABELS

_KIT_PARTES = {"96": 1, "48": 2, "32": 3, "24": 4}

_COR_PREENCHIDA = "#2ecc71"
_COR_VAZIA = "#95a5a6"
_COR_VALIDO = "#2ecc71"


def _construir_df_mapeamento(file_result: Any, kit: str, parte: int):
    """Compatibility wrapper returning the base mapping DataFrame."""
    return build_extraction_mapping(file_result.df_bloco, kit, parte).mapeamento


class ExtractionPlateMappingPage:
    """Modal de mapeamento da placa. Use abrir_mapeamento_extracao()."""

    def __init__(self, parent: Any) -> None:
        import customtkinter as ctk

        self.resultado: Optional[Dict] = None
        self._file_result = None
        self._mapping_result: Optional[ExtractionMappingResult] = None
        self._df_map = None
        self._grid_cells: Dict[str, Any] = {}

        self._win = ctk.CTkToplevel(parent)
        self._win.title("Mapeamento da Placa de Extracao")
        self._win.geometry("900x740")
        self._win.transient(parent)
        self._win.grab_set()
        self._win.protocol("WM_DELETE_WINDOW", self._cancelar)

        self._kit_var = ctk.StringVar(value="96")
        self._parte_var = ctk.StringVar(value="1")
        self._status_var = ctk.StringVar(value="Nenhum arquivo selecionado.")

        self._build()

    def _build(self) -> None:
        import customtkinter as ctk

        main = ctk.CTkFrame(self._win)
        main.pack(fill="both", expand=True, padx=12, pady=12)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(4, weight=1)

        row_arquivo = ctk.CTkFrame(main, fg_color="transparent")
        row_arquivo.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        ctk.CTkButton(
            row_arquivo,
            text="Selecionar Arquivo (.xlsx)",
            command=self._selecionar_arquivo,
            width=220,
        ).pack(side="left", padx=(0, 10))
        ctk.CTkLabel(row_arquivo, textvariable=self._status_var).pack(side="left")

        row_kit = ctk.CTkFrame(main, fg_color="transparent")
        row_kit.grid(row=1, column=0, sticky="ew", pady=(0, 4))
        ctk.CTkLabel(row_kit, text="Kit:", width=40).pack(side="left")
        for kit_opt in ("96", "48", "32", "24"):
            ctk.CTkRadioButton(
                row_kit,
                text=f"{kit_opt} pocos",
                variable=self._kit_var,
                value=kit_opt,
                command=self._atualizar_partes,
            ).pack(side="left", padx=8)

        self._row_parte = ctk.CTkFrame(main, fg_color="transparent")
        self._row_parte.grid(row=2, column=0, sticky="ew", pady=(0, 4))
        self._parte_label = ctk.CTkLabel(self._row_parte, text="Parte:", width=40)
        self._parte_label.pack(side="left")
        self._parte_radios_frame = ctk.CTkFrame(self._row_parte, fg_color="transparent")
        self._parte_radios_frame.pack(side="left")
        self._atualizar_partes()

        grid_outer = ctk.CTkFrame(main)
        grid_outer.grid(row=3, column=0, sticky="ew", pady=(6, 4))
        ctk.CTkLabel(
            grid_outer,
            text="Pre-visualizacao da placa (8x12):",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        ).pack(fill="x", padx=6, pady=(4, 2))
        self._grid_frame = ctk.CTkFrame(grid_outer, fg_color="transparent")
        self._grid_frame.pack(padx=6, pady=(0, 6))
        self._construir_grid_vazio()

        self._txt = ctk.CTkTextbox(
            main,
            wrap="none",
            height=180,
            font=ctk.CTkFont(family="Courier New", size=11),
        )
        self._txt.grid(row=4, column=0, sticky="nsew", pady=(0, 6))
        self._txt.insert("0.0", "Selecione um arquivo para visualizar o mapeamento.")
        self._txt.configure(state="disabled")

        btn_bar = ctk.CTkFrame(main, fg_color="transparent")
        btn_bar.grid(row=5, column=0, sticky="ew")
        btn_bar.grid_columnconfigure((0, 1, 2, 3), weight=1)
        ctk.CTkButton(
            btn_bar, text="Atualizar Preview", command=self._gerar
        ).grid(row=0, column=0, padx=4, sticky="ew")
        ctk.CTkButton(
            btn_bar, text="Editar Mapeamento", command=self._abrir_editor
        ).grid(row=0, column=1, padx=4, sticky="ew")
        ctk.CTkButton(
            btn_bar, text="Confirmar", command=self._confirmar, fg_color=_COR_VALIDO
        ).grid(row=0, column=2, padx=4, sticky="ew")
        ctk.CTkButton(
            btn_bar, text="Cancelar", command=self._cancelar, fg_color="gray"
        ).grid(row=0, column=3, padx=4, sticky="ew")

    def _construir_grid_vazio(self) -> None:
        import customtkinter as ctk

        for widget in self._grid_frame.winfo_children():
            widget.destroy()
        self._grid_cells = {}

        ctk.CTkLabel(self._grid_frame, text="", width=36).grid(row=0, column=0)
        for col in range(1, 13):
            ctk.CTkLabel(
                self._grid_frame,
                text=str(col),
                width=60,
                font=ctk.CTkFont(weight="bold"),
            ).grid(row=0, column=col, padx=1)

        for row_index, row_label in enumerate(_LINHAS_GRID, 1):
            ctk.CTkLabel(
                self._grid_frame,
                text=row_label,
                width=36,
                font=ctk.CTkFont(weight="bold"),
            ).grid(row=row_index, column=0, pady=1)
            for col in range(1, 13):
                poco = f"{row_label}{col}"
                cell = ctk.CTkLabel(
                    self._grid_frame,
                    text=poco,
                    width=60,
                    height=32,
                    fg_color=_COR_VAZIA,
                    text_color="white",
                    corner_radius=4,
                    font=ctk.CTkFont(size=8),
                )
                cell.grid(row=row_index, column=col, padx=1, pady=1)
                self._grid_cells[poco] = cell

    def _atualizar_partes(self) -> None:
        import customtkinter as ctk

        for widget in self._parte_radios_frame.winfo_children():
            widget.destroy()

        kit = self._kit_var.get()
        n_partes = _KIT_PARTES.get(kit, 1)
        if n_partes == 1:
            self._parte_var.set("1")
            self._row_parte.grid_remove()
        else:
            self._row_parte.grid()
            self._parte_var.set("1")
            for parte in range(1, n_partes + 1):
                ctk.CTkRadioButton(
                    self._parte_radios_frame,
                    text=f"Parte {parte}",
                    variable=self._parte_var,
                    value=str(parte),
                    command=self._recalcular_preview,
                ).pack(side="left", padx=8)
        self._recalcular_preview()

    def _selecionar_arquivo(self) -> None:
        from application.equipment_extraction_use_case import ExtractionUseCase
        from services.tk_file_chooser import TkFileChooser

        uc = ExtractionUseCase(file_chooser=TkFileChooser())
        file_result = uc.executar()
        if file_result is None:
            return
        self._file_result = file_result
        nome = file_result.caminho_arquivo.name
        num = file_result.numero_extracao or ""
        label = f"{nome}" + (f"  [Extracao: {num}]" if num else "")
        self._status_var.set(label)
        self._recalcular_preview(show_errors=True)

    def _gerar(self) -> None:
        if self._file_result is None:
            from tkinter import messagebox

            messagebox.showwarning("Aviso", "Selecione um arquivo primeiro.", parent=self._win)
            return
        self._recalcular_preview(show_errors=True)

    def _recalcular_preview(self, show_errors: bool = False) -> None:
        if self._file_result is None:
            return

        kit = self._kit_var.get()
        parte = int(self._parte_var.get() or "1")

        try:
            self._mapping_result = build_extraction_mapping(
                self._file_result.df_bloco,
                kit,
                parte,
            )
            # Copia mutavel para permitir edicao pelo usuario
            self._df_map = self._mapping_result.mapeamento.copy()
        except Exception as exc:
            self._mapping_result = None
            self._df_map = None
            if show_errors:
                from tkinter import messagebox

                messagebox.showerror("Erro", str(exc), parent=self._win)
            return

        self._atualizar_grid()
        self._atualizar_texto()

    def _atualizar_grid(self) -> None:
        if self._df_map is None:
            return

        # Monta lookup poco -> (amostra, tem_valor) expandindo Poco_Analise
        poco_to_amostra: Dict[str, tuple] = {}
        for _, row in self._df_map.iterrows():
            sample = str(row.get("Amostra", ""))
            tem_valor = bool(sample and sample.strip().lower() not in ("nan", ""))
            poco_analise = row.get("Poco_Analise", None)
            if isinstance(poco_analise, (tuple, list)):
                pocos = [str(p) for p in poco_analise]
            else:
                pocos = [str(row.get("Poco", ""))]
            for poco in pocos:
                poco_to_amostra[poco] = (sample, tem_valor)

        for poco, cell in self._grid_cells.items():
            amostra, tem_valor = poco_to_amostra.get(poco, (poco, False))
            cell.configure(
                text=amostra[:10] if tem_valor else poco,
                fg_color=_COR_PREENCHIDA if tem_valor else _COR_VAZIA,
                text_color="black" if tem_valor else "white",
            )

    def _atualizar_texto(self) -> None:
        if self._mapping_result is None or self._df_map is None:
            return

        bloco = self._mapping_result.bloco_fatiado
        cols = [c for c in ["Poco", "Amostra", "Codigo"] if c in self._df_map.columns]
        texto = (
            "Planilha de extracao (colunas 1-12, linhas A-H):\n"
            f"{bloco.to_string()}\n\n"
            "Mapeamento:\n"
            f"{self._df_map[cols].to_string(index=False)}"
        )
        self._txt.configure(state="normal")
        self._txt.delete("0.0", "end")
        self._txt.insert("0.0", texto)
        self._txt.configure(state="disabled")

    def _abrir_editor(self) -> None:
        if self._df_map is None:
            from tkinter import messagebox

            messagebox.showwarning(
                "Aviso", "Gere o mapeamento antes de editar.", parent=self._win
            )
            return

        import tkinter as tk
        import customtkinter as ctk

        edit_win = ctk.CTkToplevel(self._win)
        edit_win.title("Editar Mapeamento")
        edit_win.geometry("620x500")
        edit_win.transient(self._win)
        edit_win.grab_set()

        edit_win.update_idletasks()
        sw = edit_win.winfo_screenwidth()
        sh = edit_win.winfo_screenheight()
        edit_win.geometry(f"+{sw // 2 - 310}+{sh // 2 - 250}")

        # Botoes na parte inferior (empacotados antes do canvas para garantir visibilidade)
        btnf = ctk.CTkFrame(edit_win)
        btnf.pack(side="bottom", fill="x", padx=10, pady=(0, 8))

        # Area com scroll
        scroll_frame = ctk.CTkFrame(edit_win)
        scroll_frame.pack(side="top", fill="both", expand=True, padx=10, pady=(8, 0))

        canvas = tk.Canvas(scroll_frame, highlightthickness=0)
        vsb = tk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        inner = ctk.CTkFrame(canvas)
        cw_id = canvas.create_window((0, 0), window=inner, anchor="nw")

        # Cabecalho
        header_font = ctk.CTkFont(weight="bold")
        ctk.CTkLabel(inner, text="Poco", width=70, font=header_font).grid(
            row=0, column=0, padx=6, pady=6
        )
        ctk.CTkLabel(inner, text="Amostra", width=220, font=header_font).grid(
            row=0, column=1, padx=6, pady=6
        )
        ctk.CTkLabel(inner, text="Codigo", width=220, font=header_font).grid(
            row=0, column=2, padx=6, pady=6
        )

        df_edit = self._df_map[["Poco", "Amostra", "Codigo"]].reset_index(drop=True)
        entries_amostra: list = []
        entries_codigo: list = []

        for idx in range(len(df_edit)):
            row = df_edit.iloc[idx]
            ctk.CTkLabel(inner, text=str(row["Poco"]), width=70).grid(
                row=idx + 1, column=0, padx=6, pady=2
            )
            val_a = str(row["Amostra"]) if str(row["Amostra"]).lower() not in ("nan", "none") else ""
            ent_a = ctk.CTkEntry(inner, width=220)
            ent_a.insert(0, val_a)
            ent_a.grid(row=idx + 1, column=1, padx=6, pady=2)

            val_c = str(row["Codigo"]) if str(row["Codigo"]).lower() not in ("nan", "none") else ""
            ent_c = ctk.CTkEntry(inner, width=220)
            ent_c.insert(0, val_c)
            ent_c.grid(row=idx + 1, column=2, padx=6, pady=2)

            entries_amostra.append(ent_a)
            entries_codigo.append(ent_c)

        def _on_inner_configure(event: Any) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(event: Any) -> None:
            canvas.itemconfig(cw_id, width=event.width)

        inner.bind("<Configure>", _on_inner_configure)
        canvas.bind("<Configure>", _on_canvas_configure)

        # Scroll com roda do mouse
        def _on_mousewheel(event: Any) -> None:
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        def _salvar() -> None:
            n = len(entries_amostra)
            for i in range(n):
                novo_a = entries_amostra[i].get()
                novo_c = entries_codigo[i].get()
                self._df_map.at[i, "Amostra"] = novo_a
                self._df_map.at[i, "Codigo"] = novo_c
                if "Poço" in self._df_map.columns:
                    pass  # Poco nao muda
                if "Código" in self._df_map.columns:
                    self._df_map.at[i, "Código"] = novo_c
            self._atualizar_grid()
            self._atualizar_texto()
            try:
                canvas.unbind_all("<MouseWheel>")
                edit_win.grab_release()
            except Exception:
                pass
            edit_win.destroy()
            self._win.after(50, self._win.focus_force)

        def _cancelar_edit() -> None:
            try:
                canvas.unbind_all("<MouseWheel>")
                edit_win.grab_release()
            except Exception:
                pass
            edit_win.destroy()
            self._win.after(50, self._win.focus_force)

        ctk.CTkButton(
            btnf, text="Salvar", command=_salvar, fg_color=_COR_VALIDO
        ).pack(side="left", expand=True, padx=6)
        ctk.CTkButton(
            btnf, text="Cancelar", command=_cancelar_edit, fg_color="gray"
        ).pack(side="left", expand=True, padx=6)

    def _confirmar(self) -> None:
        if self._df_map is None or self._file_result is None:
            from tkinter import messagebox

            messagebox.showwarning(
                "Aviso", "Selecione um arquivo valido antes de confirmar.", parent=self._win
            )
            return

        # Garante colunas com acento para compatibilidade maxima
        if "Poço" not in self._df_map.columns:
            self._df_map["Poço"] = self._df_map["Poco"]
        if "Código" not in self._df_map.columns:
            self._df_map["Código"] = self._df_map["Codigo"]

        parte = self._mapping_result.parte if self._mapping_result else int(self._parte_var.get() or "1")

        self.resultado = {
            "mapeamento": self._df_map,
            "parte": parte,
            "numero_extracao": self._file_result.numero_extracao,
            "caminho_arquivo": str(self._file_result.caminho_arquivo),
        }
        self._win.grab_release()
        self._win.destroy()

    def _cancelar(self) -> None:
        self.resultado = None
        try:
            self._win.grab_release()
        except Exception:
            pass
        self._win.destroy()


def abrir_mapeamento_extracao(parent: Any) -> Optional[Dict]:
    """Abre o modal de mapeamento e retorna o contrato ou None se cancelado."""
    page = ExtractionPlateMappingPage(parent)
    parent.wait_window(page._win)
    try:
        parent.focus_force()
        parent.lift()
    except Exception:
        pass
    return page.resultado
