"""
Janela Principal — AppWindow
Sidebar + roteamento entre telas
"""

import customtkinter as ctk
from app.ui.workspace_screen  import WorkspaceScreen
from app.ui.database_screen   import DatabaseScreen


# ── Constantes visuais ────────────────────────────────────────────────────
SIDEBAR_W   = 200
BG_SIDEBAR  = "#0D1B2A"
BG_MAIN     = "#111827"
ACCENT      = "#2E6DA4"
ACCENT_HVR  = "#3A85C8"
TEXT_MUTED  = "#6B7C93"
TEXT_BRIGHT = "#E2E8F0"
ORANGE      = "#E87C2A"


class AppWindow(ctk.CTk):
    def __init__(self, db):
        super().__init__()
        self.db = db

        self.title("SteelBudget Pro — Estruturas Metálicas")
        self.geometry("1280x800")
        self.minsize(1100, 700)
        self.configure(fg_color=BG_MAIN)

        # Tela ativa
        self._current_screen = None
        self._screens: dict[str, ctk.CTkFrame] = {}
        self._nav_buttons: dict[str, ctk.CTkButton] = {}

        self._build_layout()
        self._navigate("workspace")

    # ── Layout base ───────────────────────────────────────────────────────
    def _build_layout(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self, width=SIDEBAR_W, corner_radius=0,
            fg_color=BG_SIDEBAR
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(10, weight=1)

        # Conteúdo principal
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color=BG_MAIN)
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        self._build_sidebar()

    def _build_sidebar(self):
        # ── Logo / Marca ──────────────────────────────────────────────────
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=16, pady=(24, 8), sticky="ew")

        ctk.CTkLabel(
            logo_frame, text="⬡", font=("Helvetica", 28), text_color=ORANGE
        ).pack(anchor="w")
        ctk.CTkLabel(
            logo_frame, text="SteelBudget",
            font=("Helvetica", 15, "bold"), text_color=TEXT_BRIGHT
        ).pack(anchor="w")
        ctk.CTkLabel(
            logo_frame, text="Pro",
            font=("Helvetica", 10), text_color=TEXT_MUTED
        ).pack(anchor="w")

        # Separador
        ctk.CTkFrame(
            self.sidebar, height=1, fg_color="#1E3A54"
        ).grid(row=1, column=0, padx=16, pady=8, sticky="ew")

        # ── Seção PRINCIPAL ───────────────────────────────────────────────
        ctk.CTkLabel(
            self.sidebar, text="PRINCIPAL",
            font=("Helvetica", 9, "bold"), text_color=TEXT_MUTED
        ).grid(row=2, column=0, padx=20, pady=(4, 2), sticky="w")

        self._add_nav_button(3, "workspace", "  ✏  Workspace",
                             "  Criação de Orçamentos")
        self._add_nav_button(4, "database",  "  🗄  Banco de Dados",
                             "  Administração")

        # ── Spacer ───────────────────────────────────────────────────────
        # (row 10 tem weight=1, empurra o rodapé para baixo)

        # ── Rodapé ────────────────────────────────────────────────────────
        footer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        footer.grid(row=11, column=0, padx=16, pady=16, sticky="ew")

        ctk.CTkFrame(footer, height=1, fg_color="#1E3A54").pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(
            footer, text="v1.0.0  |  SQLite + ReportLab",
            font=("Helvetica", 8), text_color=TEXT_MUTED, wraplength=160
        ).pack(anchor="w")

    def _add_nav_button(self, row: int, key: str, label: str, sublabel: str):
        frame = ctk.CTkFrame(self.sidebar, fg_color="transparent", cursor="hand2")
        frame.grid(row=row, column=0, padx=10, pady=2, sticky="ew")

        btn = ctk.CTkButton(
            frame,
            text=label,
            font=("Helvetica", 13),
            fg_color="transparent",
            hover_color="#1B3A5C",
            text_color=TEXT_BRIGHT,
            anchor="w",
            height=40,
            corner_radius=8,
            command=lambda k=key: self._navigate(k),
        )
        btn.pack(fill="x")

        sub = ctk.CTkLabel(
            frame, text=sublabel,
            font=("Helvetica", 9), text_color=TEXT_MUTED, anchor="w"
        )
        sub.pack(fill="x", padx=8)

        self._nav_buttons[key] = btn

    # ── Navegação ─────────────────────────────────────────────────────────
    def _navigate(self, key: str):
        # Oculta telas existentes
        for screen in self._screens.values():
            screen.grid_remove()

        # Atualiza estilo dos botões
        for k, btn in self._nav_buttons.items():
            if k == key:
                btn.configure(fg_color=ACCENT, text_color="white")
            else:
                btn.configure(fg_color="transparent", text_color=TEXT_BRIGHT)

        # Cria tela se não existir
        if key not in self._screens:
            if key == "workspace":
                screen = WorkspaceScreen(self.main_frame, self.db)
            elif key == "database":
                screen = DatabaseScreen(self.main_frame, self.db)
            else:
                return
            screen.grid(row=0, column=0, sticky="nsew")
            self._screens[key] = screen

        self._screens[key].grid()
        self._current_screen = key
