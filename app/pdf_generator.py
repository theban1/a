"""
Gerador de Proposta Comercial em PDF
Usando ReportLab
"""

import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, HRFlowable, KeepTogether
)
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.graphics import renderPDF


# ── Paleta ────────────────────────────────────────────────────────────────
AZUL_ESCURO  = colors.HexColor("#0D1B2A")
AZUL_MEDIO   = colors.HexColor("#1B3A5C")
AZUL_CLARO   = colors.HexColor("#2E6DA4")
CINZA_CLARO  = colors.HexColor("#F2F4F7")
CINZA_MEDIO  = colors.HexColor("#D0D5DD")
LARANJA      = colors.HexColor("#E87C2A")
BRANCO       = colors.white
PRETO        = colors.HexColor("#101828")
TEXTO_SUB    = colors.HexColor("#475467")


def formatar_brl(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar_proposta_pdf(
    caminho_saida: str,
    cabecalho: dict,
    itens: list[dict],
    resumo: dict,
    mao_de_obra: float = 0.0,
    frete: float = 0.0,
    pintura: float = 0.0,
):
    """
    Gera PDF completo da proposta comercial.

    cabecalho: {cliente, obra, ac, data}
    itens:     lista de dicts com {descricao, tipo, peso_kg, custo_material, ...}
    resumo:    dict do MotorCalculo.get_resumo()
    """
    doc = SimpleDocTemplate(
        caminho_saida,
        pagesize=A4,
        leftMargin=18*mm,
        rightMargin=18*mm,
        topMargin=15*mm,
        bottomMargin=20*mm,
    )

    estilos = getSampleStyleSheet()
    story   = []

    # ── Estilos customizados ──────────────────────────────────────────────
    s_titulo = ParagraphStyle("titulo",
        fontName="Helvetica-Bold", fontSize=20, textColor=BRANCO,
        alignment=TA_LEFT, spaceAfter=2)
    s_sub = ParagraphStyle("sub",
        fontName="Helvetica", fontSize=9, textColor=colors.HexColor("#A8BFCF"),
        alignment=TA_LEFT)
    s_label = ParagraphStyle("label",
        fontName="Helvetica", fontSize=8, textColor=TEXTO_SUB,
        spaceAfter=1)
    s_valor = ParagraphStyle("valor",
        fontName="Helvetica-Bold", fontSize=10, textColor=PRETO)
    s_sec = ParagraphStyle("sec",
        fontName="Helvetica-Bold", fontSize=11, textColor=AZUL_MEDIO,
        spaceBefore=8, spaceAfter=4)
    s_total_lbl = ParagraphStyle("total_lbl",
        fontName="Helvetica-Bold", fontSize=10, textColor=BRANCO,
        alignment=TA_LEFT)
    s_total_val = ParagraphStyle("total_val",
        fontName="Helvetica-Bold", fontSize=14, textColor=LARANJA,
        alignment=TA_RIGHT)
    s_foot = ParagraphStyle("foot",
        fontName="Helvetica", fontSize=7.5, textColor=TEXTO_SUB,
        alignment=TA_CENTER)
    s_obs = ParagraphStyle("obs",
        fontName="Helvetica", fontSize=8.5, textColor=TEXTO_SUB,
        leading=13)

    W = A4[0] - 36*mm   # largura útil

    # ══ HEADER BANNER ════════════════════════════════════════════════════
    header_data = [[
        Paragraph("PROPOSTA COMERCIAL", s_titulo),
        Paragraph("Estruturas Metálicas de Alta Performance", s_sub),
    ]]
    header_tbl = Table(header_data, colWidths=[W])
    header_tbl.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,-1), AZUL_ESCURO),
        ("TOPPADDING",  (0,0), (-1,-1), 14),
        ("BOTTOMPADDING",(0,0),(-1,-1), 14),
        ("LEFTPADDING", (0,0), (-1,-1), 16),
        ("RIGHTPADDING",(0,0), (-1,-1), 16),
        ("BOX",         (0,0), (-1,-1), 0, AZUL_ESCURO),
        ("LINEBEFORE",  (0,0), (0,-1), 5, LARANJA),
    ]))
    story.append(header_tbl)
    story.append(Spacer(1, 5*mm))

    # ══ CABEÇALHO DA PROPOSTA ════════════════════════════════════════════
    num_prop = datetime.now().strftime("PROP-%Y%m%d-%H%M")
    data_fmt  = cabecalho.get("data", datetime.now().strftime("%d/%m/%Y"))

    cab_data = [
        [
            Paragraph("CLIENTE", s_label),
            Paragraph("OBRA / PROJETO", s_label),
            Paragraph("A/C", s_label),
            Paragraph("DATA", s_label),
        ],
        [
            Paragraph(cabecalho.get("cliente", "—"), s_valor),
            Paragraph(cabecalho.get("obra",    "—"), s_valor),
            Paragraph(cabecalho.get("ac",      "—"), s_valor),
            Paragraph(data_fmt,                       s_valor),
        ],
        [
            Paragraph("Nº DA PROPOSTA", s_label),
            Paragraph("VALIDADE", s_label),
            Paragraph("PESO TOTAL (kg)", s_label),
            Paragraph("CUSTO/kg FINAL", s_label),
        ],
        [
            Paragraph(num_prop, s_valor),
            Paragraph("30 dias", s_valor),
            Paragraph(f"{resumo['peso_total_kg']:,.1f} kg", s_valor),
            Paragraph(formatar_brl(resumo['custo_por_kg']), s_valor),
        ],
    ]
    c1 = W * 0.30
    c2 = W * 0.30
    c3 = W * 0.20
    c4 = W * 0.20
    cab_tbl = Table(cab_data, colWidths=[c1, c2, c3, c4])
    cab_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,-1), CINZA_CLARO),
        ("GRID",         (0,0), (-1,-1), 0.5, CINZA_MEDIO),
        ("TOPPADDING",   (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0), (-1,-1), 5),
        ("LEFTPADDING",  (0,0), (-1,-1), 8),
        ("BACKGROUND",   (0,0), (-1,0), colors.HexColor("#E8EDF2")),
        ("BACKGROUND",   (0,2), (-1,2), colors.HexColor("#E8EDF2")),
    ]))
    story.append(cab_tbl)
    story.append(Spacer(1, 6*mm))

    # ══ TABELA DE ITENS ══════════════════════════════════════════════════
    story.append(Paragraph("MEMORIAL DESCRITIVO DE MATERIAIS", s_sec))

    col_desc  = W * 0.36
    col_tipo  = W * 0.12
    col_qtd   = W * 0.14
    col_peso  = W * 0.14
    col_custo = W * 0.24

    s_th = ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=8,
                           textColor=BRANCO, alignment=TA_CENTER)
    s_td = ParagraphStyle("td", fontName="Helvetica", fontSize=8,
                           textColor=PRETO, alignment=TA_CENTER)
    s_td_l = ParagraphStyle("td_l", fontName="Helvetica", fontSize=8,
                             textColor=PRETO, alignment=TA_LEFT)

    itens_data = [[
        Paragraph("DESCRIÇÃO",      s_th),
        Paragraph("TIPO",           s_th),
        Paragraph("QUANTIDADE",     s_th),
        Paragraph("PESO (kg)",      s_th),
        Paragraph("CUSTO MATERIAL", s_th),
    ]]

    for i, item in enumerate(itens):
        tipo = item.get("tipo", "—")
        if tipo == "Perfil":
            qtd_str = f"{item.get('metros_calculados', item.get('metros_inseridos', 0)):.2f} m"
        elif tipo == "Chapa":
            qtd_str = f"{item.get('m2_inseridos', 0):.2f} m²"
        else:
            qtd_str = f"{item.get('unidades', 0):.0f} un"

        bg = BRANCO if i % 2 == 0 else CINZA_CLARO
        itens_data.append([
            Paragraph(item.get("descricao", "—"), s_td_l),
            Paragraph(tipo,                        s_td),
            Paragraph(qtd_str,                     s_td),
            Paragraph(f"{item.get('peso_kg', 0):,.2f}", s_td),
            Paragraph(formatar_brl(item.get("custo_material", 0)), s_td),
        ])

    # Linha de subtotal materiais
    itens_data.append([
        Paragraph("SUBTOTAL MATERIAIS", ParagraphStyle("stl", fontName="Helvetica-Bold",
                   fontSize=8, textColor=AZUL_MEDIO, alignment=TA_RIGHT)),
        Paragraph("", s_td),
        Paragraph("", s_td),
        Paragraph(f"{resumo['peso_total_kg']:,.2f}", ParagraphStyle("stv",
                   fontName="Helvetica-Bold", fontSize=8, textColor=AZUL_MEDIO, alignment=TA_CENTER)),
        Paragraph(formatar_brl(resumo["custo_materiais"]), ParagraphStyle("stv2",
                   fontName="Helvetica-Bold", fontSize=8, textColor=AZUL_MEDIO, alignment=TA_CENTER)),
    ])

    itens_tbl = Table(itens_data, colWidths=[col_desc, col_tipo, col_qtd, col_peso, col_custo])
    n = len(itens_data)
    itens_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0),     AZUL_MEDIO),
        ("BACKGROUND",   (0,n-1),(-1,n-1),  colors.HexColor("#E4EDF7")),
        ("GRID",         (0,0), (-1,-1),     0.4, CINZA_MEDIO),
        ("TOPPADDING",   (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0), (-1,-1), 4),
        ("LEFTPADDING",  (0,0), (0,-1),  6),
        ("RIGHTPADDING", (-1,0),(-1,-1), 6),
        # linhas alternadas
        *[("BACKGROUND", (0,i),(−1,i), CINZA_CLARO)
          for i in range(2, n-1, 2)],
    ]))
    story.append(itens_tbl)
    story.append(Spacer(1, 6*mm))

    # ══ COMPOSIÇÃO DE CUSTOS ═════════════════════════════════════════════
    story.append(Paragraph("COMPOSIÇÃO DE CUSTOS", s_sec))

    s_cl = ParagraphStyle("cl", fontName="Helvetica",      fontSize=9,
                           textColor=PRETO,    alignment=TA_LEFT)
    s_cv = ParagraphStyle("cv", fontName="Helvetica",      fontSize=9,
                           textColor=PRETO,    alignment=TA_RIGHT)
    s_cb = ParagraphStyle("cb", fontName="Helvetica-Bold", fontSize=9,
                           textColor=PRETO,    alignment=TA_LEFT)
    s_cbv= ParagraphStyle("cbv",fontName="Helvetica-Bold", fontSize=9,
                           textColor=PRETO,    alignment=TA_RIGHT)

    linhas_custo = [
        ("Materiais (perfis, chapas, fixação)", resumo["custo_materiais"],    False),
        ("Mão de Obra",                          mao_de_obra,                  False),
        ("Frete / Logística",                    frete,                        False),
        ("Pintura e Tratamento",                 pintura,                      False),
        (f"Insumos (10% sobre materiais)",       resumo["custo_insumos"],      False),
        ("CUSTO BASE TOTAL",                     resumo["custo_base_total"],   True),
        (f"BDI — 65% (Multiplicador 1,65×)",    resumo["valor_final_bdi"] - resumo["custo_base_total"], False),
    ]

    custo_data = [[Paragraph("COMPONENTE", s_th), Paragraph("VALOR", s_th)]]
    for desc, val, bold in linhas_custo:
        st_l = s_cb if bold else s_cl
        st_v = s_cbv if bold else s_cv
        bg   = colors.HexColor("#DDE6F0") if bold else BRANCO
        custo_data.append([
            Paragraph(desc,                st_l),
            Paragraph(formatar_brl(val),   st_v),
        ])

    custo_tbl = Table(custo_data, colWidths=[W*0.70, W*0.30])
    custo_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0),   AZUL_MEDIO),
        ("GRID",          (0,0), (-1,-1),  0.4, CINZA_MEDIO),
        ("TOPPADDING",    (0,0), (-1,-1),  4),
        ("BOTTOMPADDING", (0,0), (-1,-1),  4),
        ("LEFTPADDING",   (0,0), (0,-1),   8),
        ("RIGHTPADDING",  (-1,0),(-1,-1),  8),
        ("BACKGROUND",    (0,6), (-1,6),   colors.HexColor("#DDE6F0")),
        ("LINEABOVE",     (0,6), (-1,6),   1, AZUL_CLARO),
    ]))
    story.append(custo_tbl)
    story.append(Spacer(1, 4*mm))

    # ══ VALOR FINAL ══════════════════════════════════════════════════════
    vf_data = [[
        Paragraph("VALOR FINAL DA PROPOSTA", s_total_lbl),
        Paragraph(formatar_brl(resumo["valor_final_bdi"]), s_total_val),
    ]]
    vf_tbl = Table(vf_data, colWidths=[W*0.55, W*0.45])
    vf_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), AZUL_ESCURO),
        ("TOPPADDING",    (0,0), (-1,-1), 12),
        ("BOTTOMPADDING", (0,0), (-1,-1), 12),
        ("LEFTPADDING",   (0,0), (0,-1),  14),
        ("RIGHTPADDING",  (-1,0),(-1,-1), 14),
        ("LINEBEFORE",    (0,0), (0,-1),  5, LARANJA),
    ]))
    story.append(vf_tbl)
    story.append(Spacer(1, 8*mm))

    # ══ OBSERVAÇÕES / CONDIÇÕES ══════════════════════════════════════════
    story.append(HRFlowable(width=W, thickness=0.5, color=CINZA_MEDIO))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph("CONDIÇÕES GERAIS", s_sec))

    obs_texto = (
        "1. Esta proposta tem validade de <b>30 (trinta) dias</b> a partir da data de emissão.<br/>"
        "2. Os preços são baseados nos custos de materiais vigentes na data da proposta. Variações "
        "superiores a 5% nos insumos poderão ensejar revisão dos valores.<br/>"
        "3. O prazo de execução será definido em contrato após aprovação desta proposta.<br/>"
        "4. O BDI (Benefícios e Despesas Indiretas) de 65% contempla: administração central, "
        "riscos e contingências, tributos e lucro operacional.<br/>"
        "5. Forma de pagamento: a combinar conforme contrato.<br/>"
        "6. Este documento não constitui contrato. A proposta só terá validade jurídica após "
        "assinatura de instrumento contratual por ambas as partes."
    )
    story.append(Paragraph(obs_texto, s_obs))
    story.append(Spacer(1, 10*mm))

    # Assinaturas
    ass_data = [[
        Paragraph("_______________________________<br/>Responsável Técnico<br/>CREA nº: __________", s_foot),
        Paragraph("_______________________________<br/>Aprovação do Cliente<br/>Data: ___/___/______", s_foot),
    ]]
    ass_tbl = Table(ass_data, colWidths=[W*0.50, W*0.50])
    ass_tbl.setStyle(TableStyle([
        ("TOPPADDING",  (0,0),(-1,-1), 8),
        ("ALIGN",       (0,0),(-1,-1), "CENTER"),
    ]))
    story.append(ass_tbl)
    story.append(Spacer(1, 6*mm))

    # ══ RODAPÉ ════════════════════════════════════════════════════════════
    story.append(HRFlowable(width=W, thickness=0.5, color=CINZA_MEDIO))
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph(
        f"Documento gerado automaticamente em {datetime.now().strftime('%d/%m/%Y às %H:%M')} "
        f"| Sistema de Orçamentos — Estruturas Metálicas",
        s_foot
    ))

    doc.build(story)
    return caminho_saida
