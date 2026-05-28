# -*- coding: utf-8 -*-
"""Adapter dedicado para coleta de dialogs da UI no fluxo GAL."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Optional

from tkinter import filedialog, simpledialog


@dataclass(frozen=True)
class GalUIDialogResult:
    """Resultado consolidado da coleta de dialogs para envio GAL."""

    csv_path: str
    observacao: str
    relatorio_filename: str


class GalUIDialogAdapter:
    """Encapsula dialogs de selecao/entrada da UI para envio GAL."""

    def __init__(
        self,
        *,
        select_file_fn: Optional[Callable[[object], Optional[str]]] = None,
        ask_string_fn: Optional[Callable[[str, str, object, Optional[str]], Optional[str]]] = None,
        now_fn: Optional[Callable[[], datetime]] = None,
    ) -> None:
        self._select_file_fn = select_file_fn or self._default_select_file
        self._ask_string_fn = ask_string_fn or self._default_ask_string
        self._now_fn = now_fn or datetime.now

    @staticmethod
    def _default_select_file(parent: object) -> Optional[str]:
        return filedialog.askopenfilename(
            title="Selecionar CSV de resultados",
            filetypes=[("CSV files", "*.csv")],
            parent=parent,
        )

    @staticmethod
    def _default_ask_string(
        title: str,
        prompt: str,
        parent: object,
        initialvalue: Optional[str] = None,
    ) -> Optional[str]:
        kwargs = {"parent": parent}
        if initialvalue is not None:
            kwargs["initialvalue"] = initialvalue
        return simpledialog.askstring(title, prompt, **kwargs)

    def collect(self, parent: object) -> Optional[GalUIDialogResult]:
        """Coleta arquivo, observacao e nome de relatorio; retorna None se cancelado."""
        csv_path = (self._select_file_fn(parent) or "").strip()
        if not csv_path:
            return None

        observacao_raw = self._ask_string_fn(
            "Observacoes",
            "Informe observacoes sobre esta corrida (opcional):",
            parent,
            None,
        )
        if observacao_raw is None:
            return None
        observacao = observacao_raw.strip() or "Nenhuma observacao."

        initial_name = f"relatorio_envio_{self._now_fn().strftime('%Y%m%d_%H%M')}"
        report_name_raw = self._ask_string_fn(
            "Nome do Relatorio",
            "Nome do arquivo para o relatorio TXT:",
            parent,
            initial_name,
        )

        report_name = (report_name_raw or "").strip()
        if not report_name:
            report_name = f"relatorio_envio_{self._now_fn().strftime('%Y%m%d_%H%M%S')}.txt"
        elif not report_name.lower().endswith(".txt"):
            report_name = f"{report_name}.txt"

        return GalUIDialogResult(
            csv_path=csv_path,
            observacao=observacao,
            relatorio_filename=report_name,
        )
