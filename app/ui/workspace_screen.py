"""
Tela 1 — Workspace: Criação de Orçamentos
"""

import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
import tkinter as tk
from datetime import datetime
import os

from app.engine import (
    MotorCalculo, AnaliseEscala,
    calcular_item_perfil, calcular_item_chapa, calcular_item_fixacao
)
from app.pdf_generator import gerar_proposta_pdf

BG       = "#111827"
CARD     = "#1E2D3D"
CARD2    = "#162032"
BORDER   = "#1E3A54"
ACCENT   = "#2E6DA4"
ORANGE   = "#E87C2A"
GREEN    = "#22C55E"
RED      = "#EF4444"
YELLOW   = "#F59E0B"
TEXT     = "#E2E8F0"
MUTED    = "#6B7C93"
WHITE    = "#FFFFFF"


def _money(v): return f"R$ {v:,.2f}".replace(",","X").replace(".",",").replace("X",".")
def _kg(v):    return f"{v:,.2f} kg"


class WorkspaceScreen(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.db = db
        self.motor = MotorCalculo()
        self.escala = AnaliseEscala()
        self._treinar_escala()

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_body()

    # ── Regressão ────────────────────────────────────────────────────────
    def _treinar_escala(self):
        hist = self.db.get_historico()
        self.escala.treinar(hist)

    # ── Header ────────────────────────────────────────────────────────────
    def _build_header(self):
        hdr = ctk.CTkFrame(self, fg_color=CARD2, corner_radius=0, height=90)
        hdr.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        hdr.grid_propagate(False)
        hdr.grid_columnconfigure((0,1,2,3,4), weight=1)

        ctk.CTkLabel(hdr, text="✏  WORKSPACE — NOVO ORÇAMENTO",
                     font=("Helvetica",14,"bold"), text_color=TEXT
                    ).grid(row=0, column=0, columnspan=5, sticky="w", padx=20, pady=(10,4))

        fields = [("cliente","Cliente / Empresa"),("obra","Obra / Projeto"),
                  ("ac","A/C (Aos Cuidados)"),("data","Data")]
        self._hdr_vars = {}
        for i,(key,label) in enumerate(fields):
            f = ctk.CTkFrame(hdr, fg_color="transparent")
            f.grid(row=1, column=i, padx=(20 if i==0 else 8, 8), pady=(0,10), sticky="ew")
            ctk.CTkLabel(f, text=label, font=("Helvetica",9), text_color=MUTED).pack(anchor="w")
            var = tk.StringVar(value=datetime.now().strftime("%d/%m/%Y") if key=="data" else "")
            e = ctk.CTkEntry(f, textvariable=var, height=28,
                             fg_color=CARD, border_color=BORDER, text_color=TEXT,
                             font=("Helvetica",11))
            e.pack(fill="x")
            self._hdr_vars[key] = var

        # Botão PDF
        btn_pdf = ctk.CTkButton(hdr, text="⬇  Gerar PDF", width=120, height=28,
                                fg_color=ORANGE, hover_color="#D06A20", text_color=WHITE,
                                font=("Helvetica",11,"bold"), corner_radius=6,
                                command=self._gerar_pdf)
        btn_pdf.grid(row=1, column=4, padx=20, pady=(0,10), sticky="e")

    # ── Body ──────────────────────────────────────────────────────────────
    def _build_body(self):
        body = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        body.grid(row=1, column=0, sticky="nsew")
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=0)

        self._build_items_panel(body)
        self._build_summary_panel(body)

    # ── Painel de Itens ───────────────────────────────────────────────────
    def _build_items_panel(self, parent):
        frame = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=12)
        frame.grid(row=0, column=0, padx=(16,8), pady=16, sticky="nsew")
        frame.grid_rowconfigure(2, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        # Toolbar
        toolbar = ctk.CTkFrame(frame, fg_color="transparent")
        toolbar.grid(row=0, column=0, padx=12, pady=(12,6), sticky="ew")
        toolbar.grid_columnconfigure(3, weight=1)

        ctk.CTkLabel(toolbar, text="ITENS DO ORÇAMENTO",
                     font=("Helvetica",11,"bold"), text_color=TEXT
                    ).grid(row=0, column=0, sticky="w")

        # Tipo de item
        self._tipo_var = tk.StringVar(value="Perfil")
        tipo_menu = ctk.CTkOptionMenu(toolbar, variable=self._tipo_var,
                                      values=["Perfil","Chapa","Fixação"],
                                      width=110, height=30,
                                      fg_color=CARD2, button_color=ACCENT,
                                      font=("Helvetica",11),
                                      command=self._on_tipo_change)
        tipo_menu.grid(row=0, column=1, padx=(12,4))

        # Material
        self._material_var = tk.StringVar()
        self._material_menu = ctk.CTkOptionMenu(toolbar, variable=self._material_var,
                                                values=["—"], width=220, height=30,
                                                fg_color=CARD2, button_color=ACCENT,
                                                font=("Helvetica",10))
        self._material_menu.grid(row=0, column=2, padx=4)
        self._populate_material_menu()

        # Quantidade
        self._qtd_label_var = tk.StringVar(value="Qtd (m):")
        ctk.CTkLabel(toolbar, textvariable=self._qtd_label_var,
                     font=("Helvetica",10), text_color=MUTED
                    ).grid(row=0, column=3, padx=(12,2), sticky="e")
        self._qtd_var = tk.StringVar(value="1.0")
        qtd_entry = ctk.CTkEntry(toolbar, textvariable=self._qtd_var,
                                 width=70, height=30,
                                 fg_color=CARD2, border_color=BORDER, text_color=TEXT,
                                 font=("Helvetica",11))
        qtd_entry.grid(row=0, column=4, padx=4)

        btn_add = ctk.CTkButton(toolbar, text="+ Adicionar", width=100, height=30,
                                fg_color=ACCENT, hover_color="#3A85C8",
                                font=("Helvetica",11,"bold"), corner_radius=6,
                                command=self._add_item)
        btn_add.grid(row=0, column=5, padx=(4,0))

        # Despesas diretas
        desp = ctk.CTkFrame(frame, fg_color=CARD2, corner_radius=8)
        desp.grid(row=1, column=0, padx=12, pady=(0,8), sticky="ew")
        desp.grid_columnconfigure((0,1,2,3,4,5), weight=1)

        ctk.CTkLabel(desp, text="Despesas Diretas:",
                     font=("Helvetica",9,"bold"), text_color=MUTED
                    ).grid(row=0, column=0, padx=10, pady=6, sticky="w")

        self._mo_var     = tk.StringVar(value="0")
        self._frete_var  = tk.StringVar(value="0")
        self._pint_var   = tk.StringVar(value="0")

        for i,(lbl,var) in enumerate([("Mão de Obra (R$)",self._mo_var),
                                       ("Frete (R$)",self._frete_var),
                                       ("Pintura (R$)",self._pint_var)]):
            ctk.CTkLabel(desp, text=lbl, font=("Helvetica",9), text_color=MUTED
                        ).grid(row=0, column=1+i*2, padx=(10,2), pady=6)
            e = ctk.CTkEntry(desp, textvariable=var, width=90, height=26,
                             fg_color=CARD, border_color=BORDER, text_color=TEXT,
                             font=("Helvetica",10))
            e.grid(row=0, column=2+i*2, padx=(0,8), pady=6)
            var.trace_add("write", lambda *_: self._recalcular())

        # Tabela de itens
        tbl_frame = ctk.CTkFrame(frame, fg_color="transparent")
        tbl_frame.grid(row=2, column=0, padx=12, pady=(0,12), sticky="nsew")
        tbl_frame.grid_rowconfigure(0, weight=1)
        tbl_frame.grid_columnconfigure(0, weight=1)

        cols = ("desc","tipo","qtd_calc","peso","custo")
        self._tree = ttk.Treeview(tbl_frame, columns=cols, show="headings",
                                  selectmode="browse", height=14)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview",
                        background="#162032", foreground=TEXT,
                        fieldbackground="#162032", rowheight=28,
                        font=("Helvetica",10))
        style.configure("Treeview.Heading",
                        background=CARD2, foreground=MUTED,
                        font=("Helvetica",9,"bold"), relief="flat")
        style.map("Treeview", background=[("selected","#1B3A5C")])

        headers = [("desc","Descrição",280),("tipo","Tipo",80),
                   ("qtd_calc","Qtd Calc.",100),("peso","Peso (kg)",100),
                   ("custo","Custo Material",130)]
        for col,hdr,w in headers:
            self._tree.heading(col, text=hdr)
            self._tree.column(col, width=w, anchor="center" if col != "desc" else "w")

        sb = ttk.Scrollbar(tbl_frame, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")

        # Botão remover
        btn_rem = ctk.CTkButton(frame, text="🗑  Remover Selecionado", width=180, height=28,
                                fg_color="#7F1D1D", hover_color="#991B1B",
                                font=("Helvetica",10), corner_radius=6,
                                command=self._remove_item)
        btn_rem.grid(row=3, column=0, padx=12, pady=(0,10), sticky="w")

        btn_clear = ctk.CTkButton(frame, text="✕  Limpar Tudo", width=130, height=28,
                                  fg_color=CARD2, hover_color="#1B3A5C",
                                  font=("Helvetica",10), corner_radius=6,
                                  command=self._clear_all)
        btn_clear.grid(row=3, column=0, padx=(205,0), pady=(0,10), sticky="w")

    # ── Painel Resumo ─────────────────────────────────────────────────────
    def _build_summary_panel(self, parent):
        frame = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=12, width=240)
        frame.grid(row=0, column=1, padx=(0,16), pady=16, sticky="nsew")
        frame.grid_propagate(False)
        frame.configure(width=250)

        ctk.CTkLabel(frame, text="RESUMO FINANCEIRO",
                     font=("Helvetica",10,"bold"), text_color=MUTED
                    ).pack(padx=14, pady=(14,8), anchor="w")

        # Cards de métricas
        self._lbl_peso       = self._metric_card(frame, "Peso Total", "0,00 kg",    "⚖")
        self._lbl_materiais  = self._metric_card(frame, "Materiais",  "R$ 0,00",    "🔩")
        self._lbl_mo         = self._metric_card(frame, "Mão de Obra","R$ 0,00",    "👷")
        self._lbl_frete      = self._metric_card(frame, "Frete",      "R$ 0,00",    "🚚")
        self._lbl_pintura    = self._metric_card(frame, "Pintura",    "R$ 0,00",    "🎨")
        self._lbl_insumos    = self._metric_card(frame, "Insumos (10%)","R$ 0,00",  "📦", accent=True)
        self._lbl_base       = self._metric_card(frame, "Custo Base", "R$ 0,00",    "📊")

        # Valor final
        vf_card = ctk.CTkFrame(frame, fg_color="#0D1B2A", corner_radius=8)
        vf_card.pack(fill="x", padx=12, pady=(4,4))
        ctk.CTkLabel(vf_card, text="VALOR FINAL (BDI 65%)",
                     font=("Helvetica",8,"bold"), text_color=MUTED
                    ).pack(padx=10, pady=(8,2), anchor="w")
        self._lbl_final = ctk.CTkLabel(vf_card, text="R$ 0,00",
                                       font=("Helvetica",18,"bold"), text_color=ORANGE)
        self._lbl_final.pack(padx=10, pady=(0,2), anchor="w")
        self._lbl_custo_kg = ctk.CTkLabel(vf_card, text="R$ 0,00 / kg",
                                          font=("Helvetica",10), text_color=MUTED)
        self._lbl_custo_kg.pack(padx=10, pady=(0,8), anchor="w")

        # Termômetro de escala
        ctk.CTkLabel(frame, text="TERMÔMETRO DE ESCALA",
                     font=("Helvetica",9,"bold"), text_color=MUTED
                    ).pack(padx=14, pady=(10,4), anchor="w")

        thermo_card = ctk.CTkFrame(frame, fg_color=CARD2, corner_radius=8)
        thermo_card.pack(fill="x", padx=12, pady=(0,8))

        self._thermo_canvas = tk.Canvas(thermo_card, height=22, bg=CARD2,
                                        highlightthickness=0)
        self._thermo_canvas.pack(fill="x", padx=10, pady=(8,4))

        self._thermo_label = ctk.CTkLabel(thermo_card, text="Sem dados suficientes",
                                          font=("Helvetica",9), text_color=MUTED)
        self._thermo_label.pack(padx=10, pady=(0,8))

        self._r2_label = ctk.CTkLabel(frame, text="",
                                      font=("Helvetica",8), text_color=MUTED)
        self._r2_label.pack(padx=14, pady=(0,4), anchor="w")

    def _metric_card(self, parent, label, init_val, icon, accent=False):
        card = ctk.CTkFrame(parent, fg_color=CARD2, corner_radius=6, height=36)
        card.pack(fill="x", padx=12, pady=2)
        card.pack_propagate(False)

        ctk.CTkLabel(card, text=f"{icon}  {label}",
                     font=("Helvetica",8), text_color=MUTED
                    ).pack(side="left", padx=8)
        color = ORANGE if accent else TEXT
        lbl = ctk.CTkLabel(card, text=init_val,
                           font=("Helvetica",10,"bold"), text_color=color)
        lbl.pack(side="right", padx=8)
        return lbl

    # ── Lógica de UI ──────────────────────────────────────────────────────
    def _on_tipo_change(self, val):
        self._populate_material_menu()
        labels = {"Perfil":"Qtd (m):","Chapa":"Qtd (m²):","Fixação":"Qtd (un):"}
        self._qtd_label_var.set(labels.get(val,"Qtd:"))

    def _populate_material_menu(self):
        tipo = self._tipo_var.get()
        if tipo == "Perfil":
            items = [p["nome"] for p in self.db.get_perfis()]
        elif tipo == "Chapa":
            items = [c["espessura"] for c in self.db.get_chapas()]
        else:
            items = [f["especificacao"] for f in self.db.get_fixacao()]

        self._material_menu.configure(values=items if items else ["—"])
        self._material_var.set(items[0] if items else "—")

    def _add_item(self):
        tipo  = self._tipo_var.get()
        nome  = self._material_var.get()
        try:
            qtd = float(self._qtd_var.get().replace(",","."))
        except ValueError:
            messagebox.showerror("Erro", "Quantidade inválida."); return
        if qtd <= 0:
            messagebox.showerror("Erro", "Quantidade deve ser maior que zero."); return

        if tipo == "Perfil":
            perfis = {p["nome"]: p for p in self.db.get_perfis()}
            if nome not in perfis:
                messagebox.showerror("Erro","Perfil não encontrado."); return
            calc = calcular_item_perfil(perfis[nome], qtd)
            qtd_str = f"{calc['metros_calculados']:.2f} m"
            self.motor.adicionar_item(nome, "Perfil", calc)

        elif tipo == "Chapa":
            chapas = {c["espessura"]: c for c in self.db.get_chapas()}
            if nome not in chapas:
                messagebox.showerror("Erro","Chapa não encontrada."); return
            calc = calcular_item_chapa(chapas[nome], qtd)
            qtd_str = f"{qtd:.2f} m²"
            self.motor.adicionar_item(nome, "Chapa", calc)

        else:  # Fixação
            fixs = {f["especificacao"]: f for f in self.db.get_fixacao()}
            if nome not in fixs:
                messagebox.showerror("Erro","Item não encontrado."); return
            calc = calcular_item_fixacao(fixs[nome], qtd)
            qtd_str = f"{qtd:.0f} un"
            self.motor.adicionar_item(nome, "Fixação", calc)

        self._tree.insert("", "end", values=(
            nome, tipo, qtd_str,
            f"{calc['peso_kg']:,.2f}",
            _money(calc['custo_material'])
        ))
        self._recalcular()

    def _remove_item(self):
        sel = self._tree.selection()
        if not sel: return
        idx = self._tree.index(sel[0])
        self._tree.delete(sel[0])
        self.motor.remover_item(idx)
        self._recalcular()

    def _clear_all(self):
        if not messagebox.askyesno("Limpar","Remover todos os itens?"): return
        for item in self._tree.get_children():
            self._tree.delete(item)
        self.motor.limpar()
        self._recalcular()

    def _recalcular(self):
        def _f(var):
            try: return float(var.get().replace(",","."))
            except: return 0.0

        self.motor.set_despesas_diretas(
            mao_de_obra = _f(self._mo_var),
            frete       = _f(self._frete_var),
            pintura     = _f(self._pint_var),
        )
        r = self.motor.get_resumo()

        self._lbl_peso.configure(text=_kg(r["peso_total_kg"]))
        self._lbl_materiais.configure(text=_money(r["custo_materiais"]))
        self._lbl_mo.configure(text=_money(r["mao_de_obra"]))
        self._lbl_frete.configure(text=_money(r["frete"]))
        self._lbl_pintura.configure(text=_money(r["pintura"]))
        self._lbl_insumos.configure(text=_money(r["custo_insumos"]))
        self._lbl_base.configure(text=_money(r["custo_base_total"]))
        self._lbl_final.configure(text=_money(r["valor_final_bdi"]))
        self._lbl_custo_kg.configure(
            text=f"{_money(r['custo_por_kg'])} / kg" if r["peso_total_kg"] > 0 else "—"
        )
        self._update_thermometer(r)

    def _update_thermometer(self, r):
        if not self.escala.treinado or r["peso_total_kg"] <= 0:
            self._thermo_label.configure(text="Sem dados históricos")
            self._thermo_canvas.delete("all")
            return

        pct = self.escala.percentil_atual(r["peso_total_kg"], r["custo_por_kg"])
        ref = self.escala.prever_custo_kg(r["peso_total_kg"])

        # Desenha barra
        c = self._thermo_canvas
        c.delete("all")
        c.update_idletasks()
        W = c.winfo_width() or 200
        H = 22

        # Gradiente simulado em 3 cores
        segs = 40
        for i in range(segs):
            t  = i / segs
            x0 = int(t * W)
            x1 = int((i+1) / segs * W)
            r_ = int(34  + (239-34)*t)
            g_ = int(197 + (68-197)*t)
            b_ = int(94  + (68-94)*t)
            clr = f"#{r_:02x}{g_:02x}{b_:02x}"
            c.create_rectangle(x0, 4, x1, H-4, fill=clr, outline="")

        # Indicador
        ix = int(pct * W)
        c.create_polygon(ix-6,0, ix+6,0, ix,H, fill=WHITE, outline="")
        c.create_line(ix, 0, ix, H, fill=WHITE, width=2)

        # Texto
        if pct < 0.35:
            status, color = "▼ Abaixo da curva histórica", GREEN
        elif pct > 0.65:
            status, color = "▲ Acima da curva histórica", RED
        else:
            status, color = "● Dentro da faixa esperada", YELLOW

        self._thermo_label.configure(text=f"{status}  |  Ref: {_money(ref)}/kg", text_color=color)
        self._r2_label.configure(text=f"R² do modelo: {self.escala.r2:.3f}")

    # ── Geração de PDF ────────────────────────────────────────────────────
    def _gerar_pdf(self):
        if not self.motor.itens:
            messagebox.showwarning("Aviso","Adicione pelo menos um item antes de gerar o PDF.")
            return

        cliente = self._hdr_vars["cliente"].get() or "Cliente não informado"
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF","*.pdf")],
            initialfile=f"Proposta_{cliente.replace(' ','_')}.pdf"
        )
        if not path: return

        def _f(var):
            try: return float(var.get().replace(",","."))
            except: return 0.0

        try:
            gerar_proposta_pdf(
                caminho_saida=path,
                cabecalho={k: v.get() for k,v in self._hdr_vars.items()},
                itens=self.motor.itens,
                resumo=self.motor.get_resumo(),
                mao_de_obra=_f(self._mo_var),
                frete=_f(self._frete_var),
                pintura=_f(self._pint_var),
            )
            messagebox.showinfo("Sucesso", f"PDF gerado com sucesso!\n{path}")
            os.startfile(path) if os.name == "nt" else None
        except Exception as e:
            messagebox.showerror("Erro ao gerar PDF", str(e))
