"""
Tela 2 — Banco de Dados: CRUD Administrativo
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
import tkinter as tk

BG    = "#111827"
CARD  = "#1E2D3D"
CARD2 = "#162032"
BORDER= "#1E3A54"
ACCENT= "#2E6DA4"
ORANGE= "#E87C2A"
TEXT  = "#E2E8F0"
MUTED = "#6B7C93"
WHITE = "#FFFFFF"
GREEN = "#22C55E"
RED   = "#EF4444"


def _style_tree():
    style = ttk.Style()
    style.theme_use("default")
    style.configure("DB.Treeview",
                    background="#162032", foreground=TEXT,
                    fieldbackground="#162032", rowheight=26,
                    font=("Helvetica",10))
    style.configure("DB.Treeview.Heading",
                    background=CARD2, foreground=MUTED,
                    font=("Helvetica",9,"bold"), relief="flat")
    style.map("DB.Treeview", background=[("selected","#1B3A5C")])


class DatabaseScreen(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.db = db
        _style_tree()

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self, text="🗄  BANCO DE DADOS — ADMINISTRAÇÃO",
                     font=("Helvetica",14,"bold"), text_color=TEXT
                    ).grid(row=0, column=0, sticky="w", padx=20, pady=(16,8))

        tabs = ctk.CTkTabview(self, fg_color=CARD, corner_radius=10,
                              segmented_button_fg_color=CARD2,
                              segmented_button_selected_color=ACCENT,
                              segmented_button_selected_hover_color="#3A85C8",
                              text_color=TEXT)
        tabs.grid(row=1, column=0, padx=16, pady=(0,16), sticky="nsew")

        for name in ["Perfis","Chapas","Fixação","Histórico de Obras"]:
            tabs.add(name)

        self._build_perfis_tab(tabs.tab("Perfis"))
        self._build_chapas_tab(tabs.tab("Chapas"))
        self._build_fixacao_tab(tabs.tab("Fixação"))
        self._build_historico_tab(tabs.tab("Histórico de Obras"))

    # ── Helpers de layout ─────────────────────────────────────────────────
    def _make_tree(self, parent, cols):
        """cols: list of (id, header, width)"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=8, pady=4)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        ids = [c[0] for c in cols]
        tree = ttk.Treeview(frame, columns=ids, show="headings",
                            selectmode="browse", style="DB.Treeview")
        for cid, hdr, w in cols:
            tree.heading(cid, text=hdr)
            tree.column(cid, width=w, anchor="center" if cid != ids[0] else "w")

        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")
        return tree

    def _action_bar(self, parent, add_cmd, edit_cmd, del_cmd):
        bar = ctk.CTkFrame(parent, fg_color="transparent")
        bar.pack(fill="x", padx=8, pady=(6,4))
        btns = [
            ("➕  Adicionar", ACCENT,   "#3A85C8", add_cmd),
            ("✏  Editar",    CARD2,    "#1B3A5C", edit_cmd),
            ("🗑  Excluir",  "#7F1D1D","#991B1B", del_cmd),
        ]
        for lbl,fg,hfg,cmd in btns:
            ctk.CTkButton(bar, text=lbl, width=130, height=30,
                          fg_color=fg, hover_color=hfg,
                          font=("Helvetica",11), corner_radius=6,
                          command=cmd
                         ).pack(side="left", padx=(0,6))

    def _field_row(self, parent, label, row, width=200, values=None):
        ctk.CTkLabel(parent, text=label, font=("Helvetica",10), text_color=MUTED
                    ).grid(row=row, column=0, sticky="w", padx=10, pady=4)
        var = tk.StringVar()
        if values:
            w = ctk.CTkOptionMenu(parent, variable=var, values=values,
                                  width=width, height=30, fg_color=CARD2,
                                  button_color=ACCENT, font=("Helvetica",10))
        else:
            w = ctk.CTkEntry(parent, textvariable=var, width=width, height=30,
                             fg_color=CARD2, border_color=BORDER, text_color=TEXT,
                             font=("Helvetica",11))
        w.grid(row=row, column=1, padx=10, pady=4, sticky="w")
        return var

    # ══ PERFIS ════════════════════════════════════════════════════════════
    def _build_perfis_tab(self, tab):
        tab.grid_rowconfigure(1, weight=1)
        tab.grid_columnconfigure(0, weight=1)

        self._perfis_tree = self._make_tree(tab, [
            ("nome","Nome do Perfil",220), ("tipo","Tipo",80),
            ("peso","Peso kg/m",90), ("custo","Custo R$/kg",100),
            ("arred","Arr. 6m",70),
        ])
        self._action_bar(tab,
            lambda: self._perfil_dialog(),
            lambda: self._perfil_dialog(edit=True),
            self._delete_perfil,
        )
        self._load_perfis()

    def _load_perfis(self):
        for row in self._perfis_tree.get_children():
            self._perfis_tree.delete(row)
        for p in self.db.get_perfis():
            self._perfis_tree.insert("", "end", iid=str(p["id"]), values=(
                p["nome"], p["tipo"],
                f"{p['peso_kg_m']:.3f}", f"{p['custo_kg']:.2f}",
                "Sim" if p["arredondar_6m"] else "Não"
            ))

    def _perfil_dialog(self, edit=False):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Editar Perfil" if edit else "Novo Perfil")
        dlg.geometry("360x320")
        dlg.grab_set()
        dlg.configure(fg_color=CARD)

        frame = ctk.CTkFrame(dlg, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=16, pady=16)
        frame.grid_columnconfigure(1, weight=1)

        v_nome  = self._field_row(frame, "Nome:",       0, 220)
        v_tipo  = self._field_row(frame, "Tipo:",       1, 220,
                                  values=["Metalon","W","HP","U","UE"])
        v_peso  = self._field_row(frame, "Peso (kg/m):",2, 100)
        v_custo = self._field_row(frame, "Custo (R$/kg):",3,100)
        v_arr   = self._field_row(frame, "Arred. 6m:", 4, 100,
                                  values=["Sim","Não"])

        if edit:
            sel = self._perfis_tree.selection()
            if not sel: dlg.destroy(); messagebox.showinfo("","Selecione um perfil."); return
            vals = self._perfis_tree.item(sel[0])["values"]
            v_nome.set(vals[0]); v_tipo.set(vals[1])
            v_peso.set(vals[2]); v_custo.set(vals[3])
            v_arr.set(vals[4])

        def _save():
            try:
                arr = 1 if v_arr.get() == "Sim" else 0
                if edit:
                    self.db.update_perfil(int(sel[0]), v_nome.get(), v_tipo.get(),
                                          float(v_peso.get()), float(v_custo.get()), arr)
                else:
                    self.db.add_perfil(v_nome.get(), v_tipo.get(),
                                       float(v_peso.get()), float(v_custo.get()), arr)
                self._load_perfis(); dlg.destroy()
            except Exception as e:
                messagebox.showerror("Erro", str(e))

        ctk.CTkButton(frame, text="Salvar", fg_color=ACCENT, hover_color="#3A85C8",
                      command=_save, height=34, font=("Helvetica",11,"bold")
                     ).grid(row=5, column=0, columnspan=2, pady=(12,0), sticky="ew")

    def _delete_perfil(self):
        sel = self._perfis_tree.selection()
        if not sel: return
        if messagebox.askyesno("Confirmar","Excluir este perfil?"):
            self.db.delete_perfil(int(sel[0]))
            self._load_perfis()

    # ══ CHAPAS ════════════════════════════════════════════════════════════
    def _build_chapas_tab(self, tab):
        tab.grid_rowconfigure(1, weight=1)
        tab.grid_columnconfigure(0, weight=1)

        self._chapas_tree = self._make_tree(tab, [
            ("esp","Espessura",200),("peso","Peso kg/m²",110),("custo","Custo R$/kg",110),
        ])
        self._action_bar(tab,
            lambda: self._chapa_dialog(),
            lambda: self._chapa_dialog(edit=True),
            self._delete_chapa,
        )
        self._load_chapas()

    def _load_chapas(self):
        for row in self._chapas_tree.get_children():
            self._chapas_tree.delete(row)
        for c in self.db.get_chapas():
            self._chapas_tree.insert("", "end", iid=str(c["id"]), values=(
                c["espessura"], f"{c['peso_kg_m2']:.2f}", f"{c['custo_kg']:.2f}"
            ))

    def _chapa_dialog(self, edit=False):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Editar Chapa" if edit else "Nova Chapa")
        dlg.geometry("340x240")
        dlg.grab_set()
        dlg.configure(fg_color=CARD)

        frame = ctk.CTkFrame(dlg, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=16, pady=16)
        frame.grid_columnconfigure(1, weight=1)

        v_esp   = self._field_row(frame, "Espessura:",    0, 200)
        v_peso  = self._field_row(frame, "Peso (kg/m²):", 1, 100)
        v_custo = self._field_row(frame, "Custo (R$/kg):",2, 100)

        if edit:
            sel = self._chapas_tree.selection()
            if not sel: dlg.destroy(); messagebox.showinfo("","Selecione uma chapa."); return
            vals = self._chapas_tree.item(sel[0])["values"]
            v_esp.set(vals[0]); v_peso.set(vals[1]); v_custo.set(vals[2])

        def _save():
            try:
                if edit:
                    self.db.update_chapa(int(sel[0]), v_esp.get(),
                                         float(v_peso.get()), float(v_custo.get()))
                else:
                    self.db.add_chapa(v_esp.get(), float(v_peso.get()), float(v_custo.get()))
                self._load_chapas(); dlg.destroy()
            except Exception as e:
                messagebox.showerror("Erro", str(e))

        ctk.CTkButton(frame, text="Salvar", fg_color=ACCENT, hover_color="#3A85C8",
                      command=_save, height=34, font=("Helvetica",11,"bold")
                     ).grid(row=3, column=0, columnspan=2, pady=(12,0), sticky="ew")

    def _delete_chapa(self):
        sel = self._chapas_tree.selection()
        if not sel: return
        if messagebox.askyesno("Confirmar","Excluir esta chapa?"):
            self.db.delete_chapa(int(sel[0]))
            self._load_chapas()

    # ══ FIXAÇÃO ════════════════════════════════════════════════════════════
    def _build_fixacao_tab(self, tab):
        tab.grid_rowconfigure(1, weight=1)
        tab.grid_columnconfigure(0, weight=1)

        self._fix_tree = self._make_tree(tab, [
            ("esp","Especificação",300),("custo","Custo Unitário (R$)",160),
        ])
        self._action_bar(tab,
            lambda: self._fix_dialog(),
            lambda: self._fix_dialog(edit=True),
            self._delete_fix,
        )
        self._load_fixacao()

    def _load_fixacao(self):
        for row in self._fix_tree.get_children():
            self._fix_tree.delete(row)
        for f in self.db.get_fixacao():
            self._fix_tree.insert("", "end", iid=str(f["id"]), values=(
                f["especificacao"], f"R$ {f['custo_unitario']:.2f}"
            ))

    def _fix_dialog(self, edit=False):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Editar Fixação" if edit else "Nova Fixação")
        dlg.geometry("360x200")
        dlg.grab_set()
        dlg.configure(fg_color=CARD)

        frame = ctk.CTkFrame(dlg, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=16, pady=16)
        frame.grid_columnconfigure(1, weight=1)

        v_esp   = self._field_row(frame, "Especificação:", 0, 220)
        v_custo = self._field_row(frame, "Custo Unitário:",1, 100)

        if edit:
            sel = self._fix_tree.selection()
            if not sel: dlg.destroy(); messagebox.showinfo("","Selecione um item."); return
            vals = self._fix_tree.item(sel[0])["values"]
            v_esp.set(vals[0])
            v_custo.set(vals[1].replace("R$ ",""))

        def _save():
            try:
                if edit:
                    self.db.update_fixacao(int(sel[0]), v_esp.get(), float(v_custo.get()))
                else:
                    self.db.add_fixacao(v_esp.get(), float(v_custo.get()))
                self._load_fixacao(); dlg.destroy()
            except Exception as e:
                messagebox.showerror("Erro", str(e))

        ctk.CTkButton(frame, text="Salvar", fg_color=ACCENT, hover_color="#3A85C8",
                      command=_save, height=34, font=("Helvetica",11,"bold")
                     ).grid(row=2, column=0, columnspan=2, pady=(12,0), sticky="ew")

    def _delete_fix(self):
        sel = self._fix_tree.selection()
        if not sel: return
        if messagebox.askyesno("Confirmar","Excluir este item?"):
            self.db.delete_fixacao(int(sel[0]))
            self._load_fixacao()

    # ══ HISTÓRICO ══════════════════════════════════════════════════════════
    def _build_historico_tab(self, tab):
        tab.grid_rowconfigure(1, weight=1)
        tab.grid_columnconfigure(0, weight=1)

        self._hist_tree = self._make_tree(tab, [
            ("obra","Obra / Projeto",240),("peso","Peso Total (kg)",130),
            ("valor","Valor Total",130),("cpkg","R$/kg Final",100),("data","Data",90),
        ])
        self._action_bar(tab,
            lambda: self._hist_dialog(),
            lambda: self._hist_dialog(edit=True),
            self._delete_hist,
        )
        self._load_historico()

    def _load_historico(self):
        for row in self._hist_tree.get_children():
            self._hist_tree.delete(row)
        for h in self.db.get_historico():
            cpkg = h["valor_total"] / h["peso_total_kg"] if h["peso_total_kg"] > 0 else 0
            self._hist_tree.insert("", "end", iid=str(h["id"]), values=(
                h["nome_obra"],
                f"{h['peso_total_kg']:,.1f}",
                f"R$ {h['valor_total']:,.2f}".replace(",","X").replace(".",",").replace("X","."),
                f"R$ {cpkg:,.2f}".replace(",","X").replace(".",",").replace("X","."),
                h["data"]
            ))

    def _hist_dialog(self, edit=False):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Editar Obra" if edit else "Nova Obra")
        dlg.geometry("380x260")
        dlg.grab_set()
        dlg.configure(fg_color=CARD)

        frame = ctk.CTkFrame(dlg, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=16, pady=16)
        frame.grid_columnconfigure(1, weight=1)

        v_nome  = self._field_row(frame, "Nome da Obra:", 0, 230)
        v_peso  = self._field_row(frame, "Peso Total (kg):", 1, 120)
        v_valor = self._field_row(frame, "Valor Total (R$):", 2, 120)
        v_data  = self._field_row(frame, "Data (AAAA-MM-DD):", 3, 120)

        if edit:
            sel = self._hist_tree.selection()
            if not sel: dlg.destroy(); messagebox.showinfo("","Selecione uma obra."); return
            h = self.db.get_historico()
            dados = {str(x["id"]): x for x in h}
            obj = dados[sel[0]]
            v_nome.set(obj["nome_obra"])
            v_peso.set(str(obj["peso_total_kg"]))
            v_valor.set(str(obj["valor_total"]))
            v_data.set(obj["data"])

        def _save():
            try:
                if edit:
                    self.db.update_historico(int(sel[0]), v_nome.get(),
                                              float(v_peso.get()), float(v_valor.get()), v_data.get())
                else:
                    self.db.add_historico(v_nome.get(), float(v_peso.get()), float(v_valor.get()), v_data.get())
                self._load_historico(); dlg.destroy()
            except Exception as e:
                messagebox.showerror("Erro", str(e))

        ctk.CTkButton(frame, text="Salvar", fg_color=ACCENT, hover_color="#3A85C8",
                      command=_save, height=34, font=("Helvetica",11,"bold")
                     ).grid(row=4, column=0, columnspan=2, pady=(12,0), sticky="ew")

    def _delete_hist(self):
        sel = self._hist_tree.selection()
        if not sel: return
        if messagebox.askyesno("Confirmar","Excluir este registro histórico?"):
            self.db.delete_historico(int(sel[0]))
            self._load_historico()
