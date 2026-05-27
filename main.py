"""
Sistema de Orçamentos - Estruturas Metálicas
Engenharia Industrial | Versão 1.0
"""

import customtkinter as ctk
from app.database import DatabaseManager
from app.ui.app_window import AppWindow

def main():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    db = DatabaseManager()
    db.initialize()
    db.seed_mock_data()
    
    app = AppWindow(db)
    app.mainloop()

if __name__ == "__main__":
    main()
