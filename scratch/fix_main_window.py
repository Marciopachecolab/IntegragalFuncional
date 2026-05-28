import os

with open('ui/main_window.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start_idx = -1
for i, line in enumerate(lines):
    if line.startswith("    def _configurar_janela(self):"):
        start_idx = i
        break

end_idx = -1
for i, line in enumerate(lines):
    if line.startswith("    def get_content_frame(self):"):
        end_idx = i
        break

insertion = """    def _configurar_janela(self):
        \"\"\"Configura as propriedades da janela principal\"\"\"
        largura_tela = self.winfo_screenwidth()
        altura_tela = self.winfo_screenheight()

        largura_janela, altura_janela = 1024, 768
        x_pos = (largura_tela - largura_janela) // 2
        y_pos = (altura_tela - altura_janela) // 2

        self.geometry(f"{largura_janela}x{altura_janela}+{x_pos}+{y_pos}")
        self.minsize(800, 600)
        ctk.set_appearance_mode("System")

        try:
            icon_path = os.path.join(BASE_DIR, "assets", "icon.ico")
            if os.path.exists(icon_path):
                self.iconbitmap(icon_path)
        except Exception:
            pass

    def _criar_widgets(self):
        \"\"\"Cria todos os widgets da interface principal\"\"\"
        self.configure(fg_color=Theme.BG_ROOT)

        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(expand=True, fill="both")

        self.sidebar_frame = ctk.CTkFrame(
            self.main_frame, 
            width=260, 
            corner_radius=0, 
            fg_color=Theme.BG_CARD,
            border_width=1,
            border_color=Theme.BORDER_DEFAULT
        )
        self.sidebar_frame.pack(side="left", fill="y")
        self.sidebar_frame.pack_propagate(False)

        self._criar_titulo(self.sidebar_frame)

        self.content_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.content_frame.pack(side="right", expand=True, fill="both", padx=24, pady=24)
        
        self.module_host = ModuleHost(self.content_frame)
        self._inicializar_gerenciadores()

    def _criar_titulo(self, parent=None):
        \"\"\"Cria o título da aplicação\"\"\"
        parent = parent or self.main_frame
        titulo = ctk.CTkLabel(
            parent,
            text="IntegraGAL",
            font=Theme.get_font_primary(size=20, weight="bold"),
            text_color=Theme.PRIMARY_BLUE
        )
        titulo.pack(pady=(30, 30), padx=20, anchor="w")

    def _inicializar_gerenciadores(self):
        \"\"\"Inicializa todos os gerenciadores de módulos\"\"\"
        try:
            from services.core.service_container import get_service_container
            self.service_container = get_service_container(self.app_state)
            self.status_manager = StatusManager(self)
            self.navigation_manager = NavigationManager(self)
            self.menu_handler = MenuHandler(self, services=self.service_container)
            registrar_log("Sistema", "Todos os gerenciadores de módulo inicializados com sucesso.", "INFO")
        except Exception as e:
            import traceback
            registrar_log("Sistema", f"Erro ao inicializar gerenciadores: {e}", "ERROR")
            if hasattr(self, "status_manager") and self.status_manager:
                self.status_manager.update_status("Erro na inicialização dos módulos")

    def update_status(self, message: str):
        \"\"\"Atualiza a mensagem de status (método de compatibilidade)\"\"\"
        if self.status_manager:
            self.status_manager.update_status(message)

    def get_main_frame(self):
        \"\"\"Retorna o frame principal (método de compatibilidade)\"\"\"
        return self.main_frame

"""

if start_idx != -1 and end_idx != -1:
    new_lines = lines[:start_idx] + [insertion] + lines[end_idx:]
    with open('ui/main_window.py', 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    print("Fixed successfully!")
else:
    print(f"Failed to find indices. start: {start_idx}, end: {end_idx}")
