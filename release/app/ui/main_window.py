"""

Janela Principal Refatorada da aplicação IntegraGAL.

Versão modularizada para melhor manutenibilidade e escalabilidade.

"""



import os
import traceback

from tkinter import messagebox

from typing import Optional



import customtkinter as ctk

import matplotlib

from autenticacao.login import autenticar_usuario

from models import AppState

from services.core.config_service import config_service
from services.system_paths import BASE_DIR

from ui.menu_handler import MenuHandler

from ui.module_host import ModuleHost
from ui.navigation import NavigationManager
from ui.notification_backend import (
    configure_error_handler_for_ui,
    reset_error_handler_backend,
)
from ui.single_window_bootstrap import (
    create_app_with_rollback,
    resolve_single_window_enabled,
)

from ui.status_manager import StatusManager

from utils.after_mixin import AfterManagerMixin

from utils.logger import registrar_log
from utils.gui_utils import safe_destroy_ctk_toplevel
from utils.suppress_ctk_errors import (
    instalar_filtro_bgerror,
    instalar_guardas_customtkinter,
)





# Configurar matplotlib para modo não-interativo

_PLOT_OK = True

try:

    matplotlib.use("TkAgg")

except Exception:

    _PLOT_OK = False



# Importações locais

# Linha comentada devido a alerta do ruff (E402): import em nível de módulo não posicionado no topo do arquivo.

# from autenticacao.login import autenticar_usuario

# Linha comentada devido a alerta do ruff (E402): import em nível de módulo não posicionado no topo do arquivo.

# from models import AppState

# Garantir BASE_DIR no sys.path

# Linha comentada devido a alerta do ruff (E402): import em nível de módulo não posicionado no topo do arquivo.

# from services.system_paths import BASE_DIR

# Importações dos novos módulos

# Linha comentada devido a alerta do ruff (E402): import em nível de módulo não posicionado no topo do arquivo.

# from ui.menu_handler import MenuHandler

# Linha comentada devido a alerta do ruff (E402): import em nível de módulo não posicionado no topo do arquivo.

# from ui.navigation import NavigationManager

# Linha comentada devido a alerta do ruff (E402): import em nível de módulo não posicionado no topo do arquivo.

# from ui.status_manager import StatusManager

# Linha comentada devido a alerta do ruff (E402): import em nível de módulo não posicionado no topo do arquivo.

# from utils.after_mixin import AfterManagerMixin

# Linha comentada devido a alerta do ruff (E402): import em nível de módulo não posicionado no topo do arquivo.

# from utils.logger import registrar_log





class MainWindow(AfterManagerMixin, ctk.CTk):

    """Janela principal refatorada da aplicação IntegraGAL"""



    def __init__(self, app_state: AppState):

        """

        Inicializa a janela principal



        Args:

            app_state: Estado da aplicação

        """

        super().__init__()

        # Instalar guardas de ciclo de vida e filtro Tcl para callbacks de UI.
        instalar_guardas_customtkinter()
        instalar_filtro_bgerror(self)
        configure_error_handler_for_ui(lambda: self)



        # Estado da aplicação

        self.app_state = app_state



        # Configuração da janela

        self.title("IntegraGAL - Menu Principal")

        self._configurar_janela()



        # Widgets principais

        self.main_frame: Optional[ctk.CTkFrame] = None
        self.content_frame: Optional[ctk.CTkFrame] = None
        self.module_host: Optional[ModuleHost] = None



        # Gerenciadores de módulos

        self.menu_handler: Optional[MenuHandler] = None

        self.status_manager: Optional[StatusManager] = None

        self.navigation_manager: Optional[NavigationManager] = None
        self.service_container = None



        # Criar interface

        self._criar_widgets()



        # Configurar eventos

        self.protocol("WM_DELETE_WINDOW", self._on_close)



        # Log de inicialização

        registrar_log(

            "Sistema", "Aplicação principal inicializada (versão refatorada).", "INFO"

        )



    def report_callback_exception(self, exc, val, tb):
        """Captura excecoes de callbacks Tkinter no log operacional."""
        try:
            exc_name = getattr(exc, "__name__", str(exc))
            registrar_log(
                "UI Callback",
                f"Excecao em callback Tkinter: {exc_name}: {val}",
                "ERROR",
                error_code="UI_CALLBACK_EXCEPTION",
            )
            tb_text = "".join(traceback.format_exception(exc, val, tb))
            registrar_log("UI Callback", tb_text, "DEBUG")
        except Exception:
            pass

    def _configurar_janela(self):

        """Configura as propriedades da janela principal"""

        # Obter dimensões da tela

        largura_tela = self.winfo_screenwidth()

        altura_tela = self.winfo_screenheight()



        # Definir dimensões da janela

        largura_janela, altura_janela = 900, 850

        x_pos = (largura_tela - largura_janela) // 2

        y_pos = (altura_tela - altura_janela) // 2



        # Configurar geometria

        self.geometry(f"{largura_janela}x{altura_janela}+{x_pos}+{y_pos}")

        self.minsize(700, 500)



        # Configurar appearance

        ctk.set_appearance_mode("System")



        # Configurar ícone se disponível

        try:

            # Adicionar ícone da aplicação se existir

            icon_path = os.path.join(BASE_DIR, "assets", "icon.ico")

            if os.path.exists(icon_path):

                self.iconbitmap(icon_path)

        except Exception:

            pass  # Ignorar erros de ícone



    def _criar_widgets(self):

        """Cria todos os widgets da interface principal"""

        # Frame principal

        self.main_frame = ctk.CTkFrame(self)

        self.main_frame.pack(expand=True, fill="both", padx=20, pady=20)



        # Titulo da aplicacao

        self._criar_titulo()

        # Host central de modulos (fase 2 single-window)
        self.content_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.content_frame.pack(expand=True, fill="both")
        self.module_host = ModuleHost(self.content_frame)



        # Inicializar gerenciadores de modulos

        self._inicializar_gerenciadores()



    def _criar_titulo(self):

        """Cria o título da aplicação"""

        titulo = ctk.CTkLabel(

            self.main_frame,

            text="MENU PRINCIPAL - INTEGRAÇÃO GAL",

            font=ctk.CTkFont(size=24, weight="bold"),

        )

        titulo.pack(pady=(10, 30))



    def _inicializar_gerenciadores(self):

        """Inicializa todos os gerenciadores de módulos"""

        try:

            from services.core.service_container import get_service_container

            self.service_container = get_service_container(self.app_state)

            # Gerenciador de status

            self.status_manager = StatusManager(self)



            # Gerenciador de navegação

            self.navigation_manager = NavigationManager(self)



            # Gerenciador de menu

            self.menu_handler = MenuHandler(self, services=self.service_container)



            registrar_log(

                "Sistema",

                "Todos os gerenciadores de módulo inicializados com sucesso.",

                "INFO",

            )



        except Exception as e:
            # DEBUG: Imprimir erro completo no console
            import traceback
            print("=" * 80)
            print("ERRO DETALHADO NA INICIALIZAÇÃO DOS MÓDULOS:")
            print("=" * 80)
            print(traceback.format_exc())
            print("=" * 80)
            
            registrar_log("Sistema", f"Erro ao inicializar gerenciadores: {e}", "ERROR")
            # Fallback para caso de erro
            if hasattr(self, "status_manager") and self.status_manager:
                self.status_manager.update_status("Erro na inicialização dos módulos")



    def update_status(self, message: str):

        """

        Atualiza a mensagem de status (método de compatibilidade)



        Args:

            message: Nova mensagem de status

        """

        if self.status_manager:

            self.status_manager.update_status(message)



    def get_main_frame(self):

        """

        Retorna o frame principal (método de compatibilidade)



        Returns:

            Frame principal da interface

        """

        return self.main_frame



    def get_content_frame(self):

        """

        Retorna o frame de conteúdo central (área navegável).

        """

        return self.content_frame or self.main_frame



    def get_module_host(self) -> Optional[ModuleHost]:

        """

        Retorna o host de modulos para navegacao single-window.

        """

        return self.module_host



    def get_app_state(self):

        """

        Retorna o estado da aplicação (método de compatibilidade)



        Returns:

            Estado atual da aplicação

        """

        return self.app_state



    def _on_close(self):

        """Handler para fechamento da aplicacao"""

        try:
            nav = self.get_navigation_manager()
            current_module = (
                nav.get_current_module() if nav and hasattr(nav, "get_current_module") else None
            )
            if current_module == "analise_completa":
                nav.navigate_to("main_menu")
                registrar_log(
                    "Sistema",
                    "Fechamento em analise_completa redirecionado para menu principal.",
                    "INFO",
                )
                return
        except Exception:
            pass

        if messagebox.askokcancel(

            "Sair", "Tem a certeza que deseja fechar o sistema?", parent=self

        ):

            registrar_log("Sistema", "Sistema encerrado pelo utilizador.", "INFO")
            reset_error_handler_backend()
            safe_destroy_ctk_toplevel(self)




    def show_info(self, title: str, message: str):

        """

        Exibe uma mensagem de informação (método de compatibilidade)



        Args:

            title: Título da janela

            message: Mensagem a ser exibida

        """

        messagebox.showinfo(title, message, parent=self)



    def show_warning(self, title: str, message: str):

        """

        Exibe uma mensagem de aviso (método de compatibilidade)



        Args:

            title: Título da janela

            message: Mensagem a ser exibida

        """

        messagebox.showwarning(title, message, parent=self)



    def show_error(self, title: str, message: str):

        """

        Exibe uma mensagem de erro (método de compatibilidade)



        Args:

            title: Título da janela

            message: Mensagem a ser exibida

        """

        messagebox.showerror(title, message, parent=self)



    def get_navigation_manager(self):

        """

        Retorna o gerenciador de navegação (método de acesso público)



        Returns:

            Instância do NavigationManager

        """

        return self.navigation_manager



    def get_menu_handler(self):

        """

        Retorna o gerenciador de menu (método de acesso público)



        Returns:

            Instância do MenuHandler

        """

        return self.menu_handler



    def get_status_manager(self):

        """

        Retorna o gerenciador de status (método de acesso público)



        Returns:

            Instância do StatusManager

        """

        return self.status_manager



    def refresh_interface(self):

        """Atualiza toda a interface (método para refresh manual)"""

        try:

            self._criar_widgets()

            registrar_log("Sistema", "Interface atualizada manualmente.", "INFO")

        except Exception as e:

            registrar_log("Sistema", f"Erro ao atualizar interface: {e}", "ERROR")





def criar_aplicacao_principal():

    """

    Função factory para criar a aplicação principal



    Returns:

        Instância da MainWindow ou None se falhar

    """

    try:

        # Autenticar usuário

        usuario_autenticado = autenticar_usuario()

        if usuario_autenticado:

            # Criar estado da aplicação

            estado = AppState()

            estado.usuario_logado = usuario_autenticado["usuario"]

            estado.nivel_acesso = usuario_autenticado.get("nivel_acesso", "DIAGNOSTICO")



            # Criar e retornar janela principal

            root = MainWindow(app_state=estado)

            return root

        else:

            registrar_log(

                "Sistema", "Login falhou ou foi cancelado. Programa encerrado.", "INFO"

            )

            return None



    except Exception as e:

        registrar_log(

            "Sistema", f"Erro crítico ao criar aplicação principal: {e}", "CRITICAL"

        )

        messagebox.showerror(

            "Erro Crítico",

            f"Não foi possível inicializar a aplicação.\n\nDetalhes: {e}",

        )

        return None




def criar_aplicacao_principal_single_window():

    """

    Bootstrap single-window (Fase 1).

    Mantém uma única root CTk e exibe login como modal sobre ela.

    """

    root = None
    try:
        estado = AppState()
        root = MainWindow(app_state=estado)
        root.withdraw()

        usuario_autenticado = autenticar_usuario(master=root)
        if not usuario_autenticado:
            registrar_log(
                "Sistema", "Login falhou ou foi cancelado. Programa encerrado.", "INFO"
            )
            try:
                root.destroy()
            except Exception:
                pass
            return None

        estado.usuario_logado = usuario_autenticado["usuario"]
        estado.nivel_acesso = usuario_autenticado.get("nivel_acesso", "DIAGNOSTICO")
        _ensure_main_window_visible_after_login(root)
        registrar_log(
            "Sistema",
            "Aplicação principal inicializada (single-window fase 1).",
            "INFO",
        )
        return root

    except Exception as e:
        registrar_log(
            "Sistema",
            f"Erro crítico ao criar aplicação principal (single-window): {e}",
            "CRITICAL",
        )
        try:
            if root is not None:
                root.destroy()
        except Exception:
            pass
        try:
            messagebox.showerror(
                "Erro Crítico",
                f"Não foi possível inicializar a aplicação.\n\nDetalhes: {e}",
            )
        except Exception:
            pass
        return None




def _safe_get_window_state(window: ctk.CTk) -> str:
    """Retorna o estado da janela sem propagar excecoes."""
    try:
        return str(window.state())
    except Exception:
        return "unknown"


def _ensure_main_window_visible_after_login(window: ctk.CTk) -> None:
    """
    Forca estado visivel da janela principal apos login.

    Em Windows + CustomTkinter, quando `withdraw()` acontece antes do primeiro
    `mainloop()`, a janela pode permanecer oculta se o estado nao for normalizado.
    """
    try:
        window.deiconify()
    except Exception:
        pass

    try:
        window.state("normal")
    except Exception:
        pass

    try:
        window.update_idletasks()
        window.update()
    except Exception:
        pass

    for attr_name, value in (
        ("_window_exists", True),
        ("_withdraw_called_before_window_exists", False),
        ("_iconify_called_before_window_exists", False),
    ):
        try:
            if hasattr(window, attr_name):
                setattr(window, attr_name, value)
        except Exception:
            pass

    try:
        window.lift()
        window.focus_force()
    except Exception:
        pass

    try:
        window.attributes("-topmost", True)
        window.after(120, lambda: window.attributes("-topmost", False))
    except Exception:
        pass

    try:
        state = _safe_get_window_state(window)
        viewable = int(bool(window.winfo_viewable()))
        mapped = int(bool(window.winfo_ismapped()))
        geometry = window.geometry()
        registrar_log(
            "Sistema",
            (
                "Estado UI pos-login: "
                f"state={state}, viewable={viewable}, mapped={mapped}, geometry={geometry}"
            ),
            "DEBUG",
        )
    except Exception:
        pass

def criar_aplicacao_principal_por_modo():

    """

    Resolve modo de inicializacao da UI com rollback automatico.

    """

    def _config_get(key: str, default=None):
        try:
            return config_service.get(key, default)
        except Exception:
            return default

    single_window_enabled = resolve_single_window_enabled(_config_get)

    def _on_rollback(exc: BaseException) -> None:
        registrar_log(
            "Sistema",
            f"Falha no bootstrap single-window; revertendo para legado: {exc}",
            "WARNING",
        )

    app, mode = create_app_with_rollback(
        single_window_enabled=single_window_enabled,
        create_single=criar_aplicacao_principal_single_window,
        create_legacy=criar_aplicacao_principal,
        on_rollback=_on_rollback,
    )
    registrar_log("Sistema", f"Modo de bootstrap UI resolvido: {mode}", "INFO")
    return app




if __name__ == "__main__":

    """Ponto de entrada da aplicação (alternativo)"""

    import os



    os.chdir(BASE_DIR)



    app = criar_aplicacao_principal_por_modo()

    if app:

        app.mainloop()



