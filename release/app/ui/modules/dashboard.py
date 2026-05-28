"""
Dashboard Principal - IntegaGal
Fase 3.1 - Interface Gráfica
"""

import customtkinter as ctk
from tkinter import ttk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable, Optional
import os

from .estilos import CORES, FONTES, STATUS_CORES, GRAFICO_CORES
from .componentes import criar_card_estatistica
from services.reports.history_report import HistoryReportService
from utils.gui_utils import safe_destroy_ctk_toplevel
from utils.logger import registrar_log

# Importar sistema de alertas
try:
    from .sistema_alertas import (
        GerenciadorAlertas, CentroNotificacoes, gerar_alertas_exemplo,
        TipoAlerta, CategoriaAlerta,
    )
except ImportError:
    GerenciadorAlertas = None
    CentroNotificacoes = None
    gerar_alertas_exemplo = None
    TipoAlerta = None
    CategoriaAlerta = None

# Compatibilidade: expor classes usadas por testes legados
try:
    from .visualizador_exame import VisualizadorExame
    from .graficos_qualidade import GraficosQualidade
    from .historico_analises import HistoricoAnalises
except Exception:
    VisualizadorExame = None
    GraficosQualidade = None
    HistoricoAnalises = None


class Dashboard(ctk.CTkFrame):
    """
    Dashboard principal em modo legado (Toplevel) ou página (single-window).
    """

    def __init__(
        self,
        master=None,
        *,
        host_frame: Optional[ctk.CTkFrame] = None,
        on_navigate: Optional[Callable[[str], None]] = None,
        on_close_callback: Optional[Callable[[], None]] = None,
    ):
        self._is_page_mode = host_frame is not None
        self._window: Optional[ctk.CTkToplevel] = None
        self._navigate_callback = on_navigate
        self._on_close_callback = on_close_callback

        if self._is_page_mode:
            super().__init__(master=host_frame)
            self.pack(expand=True, fill="both")
        else:
            self._window = ctk.CTkToplevel(master=master)
            super().__init__(master=self._window)
            self.pack(expand=True, fill="both")

        self._parent = master
        self._graficos_window = None
        self._historico_window = None
        self._criando_graficos_window = False
        self._criando_historico_window = False
        self._closing = False

        if self._window is not None:
            self._window.title("IntegaGal - Dashboard de Analises")
            self._window.geometry("1400x900")
            if master is not None:
                self._window.transient(master)

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.df_historico = None
        self.cards = {}

        if GerenciadorAlertas:
            self.gerenciador_alertas = GerenciadorAlertas()
        else:
            self.gerenciador_alertas = None
        self.badge_alertas = None

        self._criar_interface()

        if self.gerenciador_alertas:
            self.gerenciador_alertas.registrar_callback(self._atualizar_badge_alertas)

        self.carregar_dados()

        if self._window is not None:
            self._window.protocol("WM_DELETE_WINDOW", self._on_close)

    def _navigate_route(self, route_name: str) -> bool:
        """Navega no modo pagina quando callback de navegacao estiver disponivel."""
        if not getattr(self, "_is_page_mode", False):
            return False
        callback = getattr(self, "_navigate_callback", None)
        if callback is None:
            return False
        callback(route_name)
        return True

    def _criar_interface(self):
        """Cria toda a interface do dashboard"""
        # Configurar grid principal
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header
        self._criar_header()
        
        # Container principal com scroll
        self.main_container = ctk.CTkScrollableFrame(
            self,
            fg_color=CORES['fundo'],
            corner_radius=0
        )
        self.main_container.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        self.main_container.grid_columnconfigure(0, weight=1)
        
        # Seções do dashboard (row 0 reservado para banner)
        self._criar_secao_cards()  # row 1
        self._criar_secao_grafico()  # row 2
        self._criar_secao_tabela()  # row 3
    
    def _criar_header(self):
        """Cria header com logo e navegação"""
        header = ctk.CTkFrame(
            self,
            fg_color=CORES['primaria'],
            corner_radius=0,
            height=70
        )
        
        # Banner de aviso (será atualizado em carregar_dados)
        self.banner_dados = None
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(1, weight=1)
        
        # Logo e título
        frame_logo = ctk.CTkFrame(header, fg_color="transparent")
        frame_logo.grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        label_icone = ctk.CTkLabel(
            frame_logo,
            text="🧬",
            font=("Arial", 32),
            text_color=CORES['branco']
        )
        label_icone.pack(side="left", padx=(0, 10))
        
        label_titulo = ctk.CTkLabel(
            frame_logo,
            text="IntegaGal",
            font=FONTES['titulo_grande'],
            text_color=CORES['branco']
        )
        label_titulo.pack(side="left")
        
        # Botões de navegação
        frame_nav = ctk.CTkFrame(header, fg_color="transparent")
        frame_nav.grid(row=0, column=1, padx=20, pady=10, sticky="e")
        
        btn_dashboard = ctk.CTkButton(
            frame_nav,
            text="Dashboard",
            fg_color=CORES['branco'],
            text_color=CORES['primaria'],
            hover_color=CORES['fundo'],
            corner_radius=5,
            width=120,
            command=self.atualizar_dados,
        )
        btn_dashboard.pack(side="left", padx=5)

        btn_voltar = ctk.CTkButton(
            frame_nav,
            text="← Menu",
            fg_color="transparent",
            text_color=CORES['branco'],
            hover_color=CORES['primaria_escuro'],
            border_width=2,
            border_color=CORES['branco'],
            corner_radius=5,
            width=120,
            command=self._voltar_menu,
        )
        btn_voltar.pack(side="left", padx=5)
        
        btn_graficos = ctk.CTkButton(
            frame_nav,
            text="📊 Gráficos",
            fg_color="transparent",
            text_color=CORES['branco'],
            hover_color=CORES['primaria_escuro'],
            border_width=2,
            border_color=CORES['branco'],
            corner_radius=5,
            width=120,
            command=self._abrir_graficos
        )
        btn_graficos.pack(side="left", padx=5)
        
        btn_historico = ctk.CTkButton(
            frame_nav,
            text="Histórico",
            fg_color="transparent",
            text_color=CORES['branco'],
            hover_color=CORES['primaria_escuro'],
            border_width=2,
            border_color=CORES['branco'],
            corner_radius=5,
            width=120,
            command=self._abrir_historico
        )
        btn_historico.pack(side="left", padx=5)
        
        # Botão Alertas com badge
        frame_alertas = ctk.CTkFrame(frame_nav, fg_color="transparent")
        frame_alertas.pack(side="left", padx=5)
        
        self.btn_alertas = ctk.CTkButton(
            frame_alertas,
            text="🔔 Alertas",
            fg_color="transparent",
            text_color=CORES['branco'],
            hover_color=CORES['primaria_escuro'],
            border_width=2,
            border_color=CORES['branco'],
            corner_radius=5,
            width=120,
            command=self._abrir_alertas
        )
        self.btn_alertas.pack()
        
        # Badge de notificações
        if self.gerenciador_alertas:
            stats = self.gerenciador_alertas.get_estatisticas()
            nao_lidos = stats['nao_lidos']
            if nao_lidos > 0:
                self.badge_alertas = ctk.CTkLabel(
                    frame_alertas,
                    text=str(nao_lidos) if nao_lidos < 100 else "99+",
                    fg_color=CORES['erro'],
                    text_color=CORES['branco'],
                    corner_radius=10,
                    width=24,
                    height=24,
                    font=('Segoe UI', 10, 'bold')
                )
                self.badge_alertas.place(x=95, y=5)
            else:
                self.badge_alertas = None
        else:
            self.badge_alertas = None
        
        btn_configuracoes = ctk.CTkButton(
            frame_nav,
            text="⚙️ Configurações",
            fg_color="transparent",
            text_color=CORES['branco'],
            hover_color=CORES['primaria_escuro'],
            border_width=2,
            border_color=CORES['branco'],
            corner_radius=5,
            width=140
        )
        btn_configuracoes.pack(side="left", padx=5)
    
    def _criar_secao_cards(self):
        """Cria seção de cards de resumo"""
        # Container dos cards
        frame_cards = ctk.CTkFrame(
            self.main_container,
            fg_color="transparent"
        )
        frame_cards.grid(row=1, column=0, sticky="ew", padx=20, pady=20)
        frame_cards.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Criar 4 cards
        self.cards['total'] = criar_card_estatistica(
            frame_cards,
            titulo="Total de Análises",
            valor="0",
            tipo="info"
        )
        self.cards['total'].grid(row=0, column=0, sticky="ew", padx=10)
        
        self.cards['validas'] = criar_card_estatistica(
            frame_cards,
            titulo="Análises Válidas",
            valor="0",
            tipo="sucesso"
        )
        self.cards['validas'].grid(row=0, column=1, sticky="ew", padx=10)
        
        self.cards['alertas'] = criar_card_estatistica(
            frame_cards,
            titulo="Alertas Pendentes",
            valor="0",
            tipo="aviso"
        )
        self.cards['alertas'].grid(row=0, column=2, sticky="ew", padx=10)
        
        self.cards['ultima'] = criar_card_estatistica(
            frame_cards,
            titulo="Última Análise",
            valor="--:--",
            tipo="info"
        )
        self.cards['ultima'].grid(row=0, column=3, sticky="ew", padx=10)
    
    def _criar_secao_grafico(self):
        """Cria seção com gráfico de tendências"""
        # Container do gráfico
        frame_grafico = ctk.CTkFrame(
            self.main_container,
            fg_color=CORES['fundo_card'],
            corner_radius=10,
            border_width=1,
            border_color=CORES['borda']
        )
        frame_grafico.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
        frame_grafico.grid_columnconfigure(0, weight=1)
        
        # Título
        label_titulo = ctk.CTkLabel(
            frame_grafico,
            text="📊 Análises por Dia (Últimos 30 dias)",
            font=FONTES['subtitulo'],
            text_color=CORES['texto']
        )
        label_titulo.grid(row=0, column=0, sticky="w", padx=20, pady=(15, 10))
        
        # Frame para o gráfico matplotlib
        self.frame_canvas_grafico = ctk.CTkFrame(
            frame_grafico,
            fg_color=CORES['branco']
        )
        self.frame_canvas_grafico.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 15))
        
        # Placeholder - será preenchido em carregar_dados()
        self.canvas_grafico = None
    
    def _criar_secao_tabela(self):
        """Cria seção com tabela de análises recentes"""
        # Container da tabela
        frame_tabela = ctk.CTkFrame(
            self.main_container,
            fg_color=CORES['fundo_card'],
            corner_radius=10,
            border_width=1,
            border_color=CORES['borda']
        )
        frame_tabela.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))
        frame_tabela.grid_columnconfigure(0, weight=1)
        
        # Título
        label_titulo = ctk.CTkLabel(
            frame_tabela,
            text="📋 Análises Recentes",
            font=FONTES['subtitulo'],
            text_color=CORES['texto']
        )
        label_titulo.grid(row=0, column=0, sticky="w", padx=20, pady=(15, 10))
        
        # Frame para a tabela
        frame_tree = ctk.CTkFrame(
            frame_tabela,
            fg_color=CORES['branco']
        )
        frame_tree.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 15))
        frame_tree.grid_columnconfigure(0, weight=1)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(frame_tree, orient="vertical")
        
        # Treeview (tabela)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=CORES['branco'],
            foreground=CORES['texto'],
            rowheight=30,
            fieldbackground=CORES['branco'],
            font=FONTES['corpo']
        )
        style.configure(
            "Treeview.Heading",
            font=FONTES['corpo_bold'],
            background=CORES['fundo'],
            foreground=CORES['texto']
        )
        style.map('Treeview', background=[('selected', CORES['primaria_claro'])])
        
        self.tree = ttk.Treeview(
            frame_tree,
            columns=("data_hora", "exame", "equipamento", "status"),
            show="headings",
            yscrollcommand=scrollbar.set,
            height=10
        )
        
        # Configurar colunas
        self.tree.heading("data_hora", text="Data/Hora")
        self.tree.heading("exame", text="Exame")
        self.tree.heading("equipamento", text="Equipamento")
        self.tree.heading("status", text="Status")
        
        self.tree.column("data_hora", width=150, anchor="w")
        self.tree.column("exame", width=250, anchor="w")
        self.tree.column("equipamento", width=200, anchor="w")
        self.tree.column("status", width=120, anchor="center")
        
        scrollbar.config(command=self.tree.yview)
        
        self.tree.grid(row=0, column=0, sticky="ew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Bind para duplo clique (futura navegação para detalhes)
        self.tree.bind("<Double-1>", self._on_item_double_click)
    
    def carregar_dados(self):
        """
        Carrega dados do histórico de análises DE FORMA ASSÍNCRONA.
        
        OTIMIZAÇÃO CRÍTICA (2026-01-08):
        - Implementado threading para não bloquear UI durante leitura de CSV pesado
        - Polling via .after() mantém Tkinter responsivo
        - Tela de loading exibida enquanto dados são processados
        """
        # Mostrar indicador de loading
        self._mostrar_loading()
        
        # Iniciar carregamento em background
        from threading import Thread
        from queue import Queue
        
        self._data_queue = Queue()
        worker = Thread(target=self._carregar_dados_worker, args=(self._data_queue,), daemon=True)
        worker.start()
        
        # Polling para verificar quando dados estiverem prontos
        self._verificar_dados_carregados()
    
    def _mostrar_loading(self):
        """Exibe tela de carregamento enquanto dados são processados."""
        # Limpar conteúdo anterior
        for widget in self.main_container.winfo_children():
            widget.destroy()
        
        # Frame de loading
        loading_frame = ctk.CTkFrame(self.main_container)
        loading_frame.pack(expand=True)
        
        ctk.CTkLabel(
            loading_frame,
            text="⏳ Carregando Dashboard...",
            font=("Arial", 18, "bold")
        ).pack(pady=20)
        
        self.loading_label = ctk.CTkLabel(
            loading_frame,
            text="Lendo histórico de análises...",
            font=("Arial", 12)
        )
        self.loading_label.pack(pady=10)
    
    def _carregar_dados_worker(self, result_queue):
        """
        Worker thread que carrega dados em background.
        NÃO PODE TOCAR NA UI - apenas processa dados.
        """
        try:
            dados = {"df": None, "origem": None, "erro": None}

            # 1. Fonte canônica via service (provider + fallback contratual)
            try:
                df_hist = HistoryReportService().ler_historico(limit=1000)
                if df_hist is not None and not df_hist.empty:
                    df = df_hist.copy()
                    if 'status' in df.columns and 'status_corrida' not in df.columns:
                        df['status_corrida'] = df['status']
                    if 'equipamento' not in df.columns:
                        df['equipamento'] = df.get('exame', 'N/A')
                    if 'data_hora' not in df.columns and 'data_hora_analise' in df.columns:
                        df['data_hora'] = df['data_hora_analise']
                    df = self._normalizar_dataframe_historico(df)

                    dados["df"] = df
                    dados["origem"] = "HistoryReportService"
                    result_queue.put(dados)
                    return
            except Exception:
                pass

            # 2. Fallback legado via db_utils
            try:
                from db.db_utils import obter_historico_analises
                df_db = obter_historico_analises(limit=1000)

                if df_db is not None and not df_db.empty:
                    df = df_db.copy()
                    if 'status' in df.columns:
                        df['status_corrida'] = df['status']
                    if 'equipamento' not in df.columns:
                        df['equipamento'] = df.get('exame', 'N/A')
                    if 'data_hora' not in df.columns and 'data_hora_analise' in df.columns:
                        df['data_hora'] = df['data_hora_analise']
                    df = self._normalizar_dataframe_historico(df)

                    dados["df"] = df
                    dados["origem"] = "Banco de Dados"
                    result_queue.put(dados)
                    return
            except Exception as e:
                dados["erro"] = f"Erro ao carregar histórico: {e}"

            # 3. Nenhuma fonte disponível - usar dados de exemplo
            dados["df"] = None
            dados["origem"] = "Exemplo"
            result_queue.put(dados)

        except Exception as e:
            result_queue.put({"df": None, "origem": None, "erro": str(e)})

    def _verificar_dados_carregados(self):
        """
        Polling - verifica se worker thread terminou.
        Chama a si mesmo via .after() até dados estarem prontos.
        """
        if not self._data_queue.empty():
            # Dados prontos!
            resultado = self._data_queue.get()
            
            if resultado.get("erro"):
                print(f"❌ Erro ao carregar dados: {resultado['erro']}")
                self._criar_dados_exemplo()
                self._finalizar_carregamento(exemplo=True)
            elif resultado["df"] is not None:
                self.df_historico = resultado["df"]
                print(f"✅ Dashboard carregado com {len(self.df_historico)} registros de {resultado['origem']}")
                self._finalizar_carregamento(origem=resultado["origem"])
            else:
                # Sem dados - usar exemplo
                self._criar_dados_exemplo()
                self._finalizar_carregamento(exemplo=True)
        else:
            # Ainda processando - verificar novamente em 100ms
            self.after(100, self._verificar_dados_carregados)
    
    def _finalizar_carregamento(self, origem=None, exemplo=False):
        """Atualiza UI após dados carregados - THREAD-SAFE."""
        # Limpar loading screen
        for widget in self.main_container.winfo_children():
            widget.destroy()
        
        # Recriar interface
        self._criar_interface()
        
        # Mostrar banner apropriado
        if exemplo:
            self._mostrar_banner_dados_exemplo()
        else:
            self._mostrar_banner_dados_reais(origem=origem)

        # Gerar alertas reais a partir dos dados carregados
        if self.gerenciador_alertas and self.df_historico is not None and not exemplo:
            self._gerar_alertas_reais()

        # Atualizar com dados
        self._atualizar_interface_com_dados()
    
    def _on_item_double_click(self, event):
        """Handler para duplo clique na tabela - abre visualizador"""
        item = self.tree.selection()
        if not item:
            return
        
        valores = self.tree.item(item[0])['values']
        data_hora = valores[0]
        exame = valores[1]
        equipamento = valores[2]
        status = valores[3]
        
        try:
            # Importar visualizador
            from .visualizador_exame import VisualizadorExame, criar_dados_exame_exemplo
    
        except Exception as e:
            registrar_log("Dashboard", f"Erro ao carregar dados: {e}", "WARNING")
            # Continuar sem dados se falhar
    
    def _mostrar_banner_dados_reais(self, origem="Dados Reais"):
        """Mostra banner indicando que está usando dados reais"""
        if self.banner_dados:
            self.banner_dados.destroy()
        
        self.banner_dados = ctk.CTkFrame(
            self.main_container,
            fg_color="#28a745",  # Verde
            corner_radius=8,
            height=40
        )
        self.banner_dados.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 10))
        
        ctk.CTkLabel(
            self.banner_dados,
            text=f"✅ Dashboard com {origem} ({len(self.df_historico)} registros)",
            font=("", 12, "bold"),
            text_color="white"
        ).pack(pady=10)
    
    def _mostrar_banner_dados_exemplo(self):
        """Mostra banner indicando que está usando dados de exemplo"""
        if self.banner_dados:
            self.banner_dados.destroy()
        
        self.banner_dados = ctk.CTkFrame(
            self.main_container,
            fg_color="#ff9800",  # Laranja
            corner_radius=8,
            height=40
        )
        self.banner_dados.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 10))
        
        ctk.CTkLabel(
            self.banner_dados,
            text="⚠️ DADOS DE EXEMPLO - Execute análises para ver dados reais",
            font=("", 12, "bold"),
            text_color="white"
        ).pack(pady=10)
    
    def _criar_dados_exemplo(self):
        """Cria dados de exemplo para demonstração"""
        # Dados fictícios para demonstração
        dados = []
        equipamentos = ["ABI 7500", "Biomanguinhos", "QuantStudio"]
        exames = ["VR1e2 Biomanguinhos", "Dengue PCR", "Zika RT-PCR", "Chikungunya"]
        status = ["Valida", "Valida", "Invalida", "Aviso"]
        
        for i in range(30):
            data = datetime.now() - timedelta(days=29-i)
            dados.append({
                'data_hora': data.strftime("%Y-%m-%d %H:%M:%S"),
                'exame': exames[i % len(exames)],
                'equipamento': equipamentos[i % len(equipamentos)],
                'status_corrida': status[i % len(status)],
                'analista': 'Usuario Teste'
            })
        
        self.df_historico = self._normalizar_dataframe_historico(pd.DataFrame(dados))

    @staticmethod
    def _parse_data_hora_series(values: pd.Series) -> pd.Series:
        """Converte datas em formatos mistos para datetime de forma tolerante."""
        raw = values.astype(str).str.strip()
        parsed = pd.to_datetime(raw, format="%Y-%m-%d %H:%M:%S", errors="coerce")
        for fmt in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%Y-%m-%d", "%d/%m/%Y"):
            missing = parsed.isna()
            if not missing.any():
                break
            parsed.loc[missing] = pd.to_datetime(raw.loc[missing], format=fmt, errors="coerce")
        return parsed

    def _normalizar_dataframe_historico(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normaliza DataFrame de historico para renderizacao segura no dashboard."""
        normalized = df.copy()
        if 'status' in normalized.columns and 'status_corrida' not in normalized.columns:
            normalized['status_corrida'] = normalized['status']
        if 'equipamento' not in normalized.columns:
            normalized['equipamento'] = normalized.get('exame', 'N/A')
        if 'data_hora' not in normalized.columns and 'data_hora_analise' in normalized.columns:
            normalized['data_hora'] = normalized['data_hora_analise']
        if 'data_hora' not in normalized.columns:
            normalized['data_hora'] = ""

        normalized['data_hora_dt'] = self._parse_data_hora_series(normalized['data_hora'])
        invalid_dates = int(normalized['data_hora_dt'].isna().sum())
        if invalid_dates > 0:
            registrar_log(
                "Dashboard",
                (
                    "Normalizacao de data_hora com valores invalidos "
                    f"(total={len(normalized)}, invalidos={invalid_dates})."
                ),
                "WARNING",
            )
        return normalized
    
    def _atualizar_interface_com_dados(self):
        """Atualiza toda a interface com os dados carregados"""
        if self.df_historico is None or len(self.df_historico) == 0:
            return
        
        # Atualizar cards
        self._atualizar_cards()
        
        # Atualizar gráfico
        self._atualizar_grafico()
        
        # Atualizar tabela
        self._atualizar_tabela()
    
    def _gerar_alertas_reais(self):
        """Gera alertas baseados nos dados reais carregados."""
        if not self.gerenciador_alertas or not TipoAlerta or not CategoriaAlerta:
            return
        df = self.df_historico
        if df is None or df.empty:
            return

        # 1. Verificar placas invalidas recentes
        status_col = df.get('status_corrida', df.get('status', pd.Series(dtype=str)))
        status_norm = status_col.fillna('').str.strip().str.lower()
        invalidas = int((status_norm == 'invalida').sum())
        if invalidas > 0:
            self.gerenciador_alertas.criar_alerta(
                TipoAlerta.ALTO,
                CategoriaAlerta.QUALIDADE,
                f"{invalidas} analise(s) com status Invalida no historico",
                detalhes=f"Total de analises invalidas encontradas nos dados carregados: {invalidas}.",
            )

        # 2. GAL - envios nao realizados
        if 'status_gal' in df.columns:
            gal_falhas = df['status_gal'].fillna('').str.strip()
            nao_enviados = int((gal_falhas.isin(['não enviável', 'nao enviavel', 'erro', ''])).sum())
            if nao_enviados > 0:
                self.gerenciador_alertas.criar_alerta(
                    TipoAlerta.MEDIO,
                    CategoriaAlerta.SISTEMA,
                    f"{nao_enviados} registro(s) sem envio ao GAL",
                    detalhes="Registros com status GAL vazio, nao enviavel ou com erro.",
                )

        # 3. Quantidade total como info
        self.gerenciador_alertas.criar_alerta(
            TipoAlerta.INFO,
            CategoriaAlerta.SISTEMA,
            f"Historico carregado com {len(df)} registros reais",
            detalhes="Dados carregados com sucesso do HistoryReportService.",
        )

    def _atualizar_cards(self):
        """Atualiza valores dos cards de resumo"""
        if self.df_historico is None:
            return
        
        # Total
        total = len(self.df_historico)
        self.cards['total'].atualizar_valor(str(total))
        
        # Válidas
        validas = len(self.df_historico[self.df_historico['status_corrida'] == 'Valida'])
        self.cards['validas'].atualizar_valor(str(validas))
        
        # Alertas (avisos + inválidas)
        alertas = len(self.df_historico[self.df_historico['status_corrida'].isin(['Aviso', 'Invalida'])])
        self.cards['alertas'].atualizar_valor(str(alertas))
        
        # Última análise
        if len(self.df_historico) > 0:
            data_series = (
                self.df_historico['data_hora_dt']
                if 'data_hora_dt' in self.df_historico.columns
                else self._parse_data_hora_series(self.df_historico['data_hora'])
            )
            ultima = data_series.max()
            if pd.isna(ultima):
                self.cards['ultima'].atualizar_valor("--:--")
            else:
                self.cards['ultima'].atualizar_valor(ultima.strftime("%H:%M"))
    
    def _atualizar_grafico(self):
        """Atualiza gráfico de tendências"""
        if self.df_historico is None or len(self.df_historico) == 0:
            return
        
        # Limpar gráfico anterior
        if self.canvas_grafico:
            self.canvas_grafico.get_tk_widget().destroy()
        
        # Preparar dados
        df = self.df_historico.copy()
        if 'data_hora_dt' not in df.columns:
            df['data_hora_dt'] = self._parse_data_hora_series(df['data_hora'])
        df = df[df['data_hora_dt'].notna()].copy()
        if df.empty:
            return
        df['data'] = df['data_hora_dt'].dt.date
        
        # Agrupar por data
        df_agrupado = df.groupby('data').size().reset_index(name='count')
        
        # Criar figura matplotlib
        fig = Figure(figsize=(12, 4), dpi=100, facecolor=CORES['branco'])
        ax = fig.add_subplot(111)
        
        # Plotar linha
        ax.plot(
            df_agrupado['data'],
            df_agrupado['count'],
            color=CORES['primaria'],
            linewidth=2,
            marker='o',
            markersize=6,
            markerfacecolor=CORES['primaria'],
            markeredgecolor=CORES['branco'],
            markeredgewidth=2
        )
        
        # Estilo
        ax.set_xlabel('Data', fontsize=10)
        ax.set_ylabel('Quantidade', fontsize=10)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_facecolor(CORES['branco'])
        
        # Rotacionar labels do eixo x
        fig.autofmt_xdate()
        
        # Ajustar layout
        fig.tight_layout()
        
        # Criar canvas tkinter
        self.canvas_grafico = FigureCanvasTkAgg(fig, master=self.frame_canvas_grafico)
        self.canvas_grafico.draw()
        self.canvas_grafico.get_tk_widget().pack(fill="both", expand=True)
    
    def _atualizar_tabela(self):
        """Atualiza tabela de análises recentes"""
        if self.df_historico is None:
            return
        
        # Limpar tabela
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Pegar últimas 20 análises
        df_recentes = self.df_historico.copy()
        if 'data_hora_dt' not in df_recentes.columns:
            df_recentes['data_hora_dt'] = self._parse_data_hora_series(df_recentes['data_hora'])
        df_recentes = df_recentes.sort_values('data_hora_dt', ascending=False).head(20)
        
        # Adicionar linhas
        for _, row in df_recentes.iterrows():
            # Formatar data/hora
            dt = row.get('data_hora_dt')
            if pd.isna(dt):
                data_hora_fmt = str(row.get('data_hora', 'N/A'))
            else:
                data_hora_fmt = dt.strftime("%d/%m/%Y %H:%M")
            
            # Formatar status
            status_map = {
                'Valida': '✅ Válida',
                'Invalida': '❌ Inválida',
                'Aviso': '⚠️ Aviso'
            }
            status_fmt = status_map.get(row['status_corrida'], row.get('status_corrida', 'N/A'))
            
            # Inserir na tabela
            self.tree.insert(
                "",
                "end",
                values=(
                    data_hora_fmt,
                    row['exame'],
                    row['equipamento'],
                    status_fmt
                )
            )
    
    def _on_item_double_click(self, event):
        """Handler para duplo clique na tabela - abre visualizador"""
        item = self.tree.selection()
        if not item:
            return
        
        valores = self.tree.item(item[0])['values']
        data_hora = valores[0]
        exame = valores[1]
        equipamento = valores[2]
        status = valores[3]
        
        try:
            # Importar visualizador
            from .visualizador_exame import VisualizadorExame, criar_dados_exame_exemplo
            
            # TODO (Banco de Dados): Buscar métricas reais do banco/arquivos
            # Depende de: serviços de agregação de dados (services/analytics/)
            # Atualmente usa dados sintéticos para demonstração
            # Por enquanto, usar dados de exemplo adaptados
            dados_exame = criar_dados_exame_exemplo()
            dados_exame['exame'] = exame
            dados_exame['data_hora'] = data_hora
            dados_exame['equipamento'] = equipamento
            dados_exame['status'] = status.lower()
            
            # Abrir visualizador
            VisualizadorExame(self, dados_exame)
            
        except Exception as e:
            print(f"Erro ao abrir visualizador: {e}")
    
    def _abrir_graficos(self):
        """Abre tela de graficos no modo pagina ou janela legado."""
        try:
            if self.df_historico is None or len(self.df_historico) == 0:
                print("Dashboard sem dados para graficos")
                return
            if self._navigate_route("graficos_qualidade"):
                return
            if GraficosQualidade is None:
                print("GraficosQualidade indisponivel")
                return
            if getattr(self, "_criando_graficos_window", False):
                return
            existing = getattr(self, "_graficos_window", None)
            if existing is not None:
                try:
                    if existing.winfo_exists():
                        existing.focus()
                        existing.lift()
                        return
                except Exception:
                    pass
            self._criando_graficos_window = True
            self._graficos_window = GraficosQualidade(self, self.df_historico)
        except Exception as e:
            print(f"Erro ao abrir graficos: {e}")
        finally:
            self._criando_graficos_window = False

    def _abrir_historico(self):
        """Abre tela de historico no modo pagina ou janela legado."""
        try:
            if self.df_historico is None or len(self.df_historico) == 0:
                print("Dashboard sem dados para historico")
                return
            if self._navigate_route("historico_analises"):
                return
            if HistoricoAnalises is None:
                print("HistoricoAnalises indisponivel")
                return
            if getattr(self, "_criando_historico_window", False):
                return
            existing = getattr(self, "_historico_window", None)
            if existing is not None:
                try:
                    if existing.winfo_exists():
                        existing.focus()
                        existing.lift()
                        return
                except Exception:
                    pass
            self._criando_historico_window = True
            self._historico_window = HistoricoAnalises(self, self.df_historico)
        except Exception as e:
            print(f"Erro ao abrir historico: {e}")
        finally:
            self._criando_historico_window = False

    def _abrir_alertas(self):
        """Abre centro de notificacoes."""
        try:
            if not self.gerenciador_alertas or not CentroNotificacoes:
                print("Sistema de alertas nao disponivel")
                return
            CentroNotificacoes(self, self.gerenciador_alertas)
        except Exception as e:
            print(f"Erro ao abrir alertas: {e}")

    def _atualizar_badge_alertas(self):
        """Atualiza badge de alertas nao lidos."""
        try:
            if not self.gerenciador_alertas:
                return

            stats = self.gerenciador_alertas.get_estatisticas()
            nao_lidos = stats['nao_lidos']

            if nao_lidos > 0:
                texto = str(nao_lidos) if nao_lidos < 100 else "99+"
                if self.badge_alertas:
                    self.badge_alertas.configure(text=texto)
                else:
                    frame_alertas = self.btn_alertas.master
                    self.badge_alertas = ctk.CTkLabel(
                        frame_alertas,
                        text=texto,
                        fg_color=CORES['erro'],
                        text_color=CORES['branco'],
                        corner_radius=10,
                        width=24,
                        height=24,
                        font=('Segoe UI', 10, 'bold')
                    )
                    self.badge_alertas.place(x=95, y=5)
            else:
                if self.badge_alertas:
                    self.badge_alertas.destroy()
                    self.badge_alertas = None
        except Exception as e:
            print(f"Erro ao atualizar badge: {e}")

    def _on_close(self):
        if self._closing:
            return
        self._closing = True

        if getattr(self, "_is_page_mode", False):
            callback = getattr(self, "_on_close_callback", None)
            if callback is not None:
                callback()
            else:
                self.destroy()
            return

        try:
            if self._graficos_window is not None and self._graficos_window.winfo_exists():
                safe_destroy_ctk_toplevel(self._graficos_window)
        except Exception:
            pass
        try:
            if self._historico_window is not None and self._historico_window.winfo_exists():
                safe_destroy_ctk_toplevel(self._historico_window)
        except Exception:
            pass
        try:
            if self._parent is not None and hasattr(self._parent, 'menu_handler'):
                handler = self._parent.menu_handler
                if getattr(handler, '_dashboard_window', None) is self:
                    handler._dashboard_window = None
        except Exception:
            pass

        window = getattr(self, "_window", None)
        if window is not None:
            safe_destroy_ctk_toplevel(window)
        else:
            try:
                safe_destroy_ctk_toplevel(self)
            except Exception:
                # Em testes de unidade, o objeto pode ser criado via __new__
                # sem inicializacao completa do Tk.
                if hasattr(self, "_w") and hasattr(self, "children"):
                    self.destroy()

    def _voltar_menu(self) -> None:
        """Retorna ao menu principal em modo pagina ou fecha janela no modo legado."""
        if self._navigate_route("main_menu"):
            return
        self._on_close()

    def atualizar_dados(self):
        """Recarrega dados e atualiza interface."""
        self.carregar_dados()


def create_dashboard_page(parent: ctk.CTkFrame, main_window) -> ctk.CTkFrame:
    """Cria dashboard como pagina para o ModuleHost."""

    def _navigate(route_name: str) -> None:
        nav = getattr(main_window, "navigation_manager", None)
        if nav and hasattr(nav, "navigate_to"):
            nav.navigate_to(route_name)

    def _close() -> None:
        _navigate("main_menu")

    page = Dashboard(
        master=main_window,
        host_frame=parent,
        on_navigate=_navigate,
        on_close_callback=_close,
    )
    return page

def main():
    """Função principal para executar o dashboard"""
    app = Dashboard()
    app.mainloop()


if __name__ == '__main__':
    main()

