"""
Motor de Cálculo - Regras de Negócio
Orçamentos de Estruturas Metálicas
"""

import math
import numpy as np


# ── Constantes de Negócio ─────────────────────────────────────────────────
INSUMOS_RATE   = 0.10   # 10% sobre materiais
BDI_MULTIPLIER = 1.65   # 65% sobre total de despesas diretas
BARRA_PADRAO   = 6.0    # metros — comprimento comercial padrão


def arredondar_para_barra(metros: float) -> float:
    """Arredonda para o múltiplo de 6m mais próximo (superior)."""
    if metros <= 0:
        return 0.0
    return math.ceil(metros / BARRA_PADRAO) * BARRA_PADRAO


def calcular_item_perfil(perfil: dict, quantidade_m: float) -> dict:
    """
    Calcula peso e custo de um item de perfil (entrada em metros).
    Aplica arredondamento para 6m se perfil não for sob medida.
    """
    if perfil.get("arredondar_6m", 1):
        metros_calc = arredondar_para_barra(quantidade_m)
    else:
        metros_calc = quantidade_m

    peso_total   = metros_calc * perfil["peso_kg_m"]
    custo_total  = peso_total  * perfil["custo_kg"]

    return {
        "metros_inseridos": quantidade_m,
        "metros_calculados": metros_calc,
        "peso_kg": peso_total,
        "custo_material": custo_total,
    }


def calcular_item_chapa(chapa: dict, quantidade_m2: float) -> dict:
    """
    Calcula peso e custo de um item de chapa (entrada em m²).
    """
    peso_total  = quantidade_m2 * chapa["peso_kg_m2"]
    custo_total = peso_total * chapa["custo_kg"]

    return {
        "m2_inseridos": quantidade_m2,
        "peso_kg": peso_total,
        "custo_material": custo_total,
    }


def calcular_item_fixacao(fixacao: dict, quantidade_un: float) -> dict:
    """Calcula custo de item de fixação (entrada em unidades)."""
    return {
        "unidades": quantidade_un,
        "peso_kg": 0.0,  # fixação não contribui para peso estrutural
        "custo_material": quantidade_un * fixacao["custo_unitario"],
    }


class MotorCalculo:
    """
    Agrega todos os itens do orçamento e calcula os totais financeiros.
    """

    def __init__(self):
        self.itens: list[dict] = []
        self.mao_de_obra: float   = 0.0
        self.frete:       float   = 0.0
        self.pintura:     float   = 0.0

    def set_despesas_diretas(self, mao_de_obra=0.0, frete=0.0, pintura=0.0):
        self.mao_de_obra = mao_de_obra
        self.frete       = frete
        self.pintura     = pintura

    def adicionar_item(self, descricao: str, tipo: str, calc: dict):
        self.itens.append({
            "descricao": descricao,
            "tipo": tipo,
            **calc,
        })

    def remover_item(self, index: int):
        if 0 <= index < len(self.itens):
            self.itens.pop(index)

    def limpar(self):
        self.itens.clear()
        self.mao_de_obra = 0.0
        self.frete       = 0.0
        self.pintura     = 0.0

    # ── Totalizadores ────────────────────────────────────────────────────
    @property
    def peso_total_kg(self) -> float:
        return sum(i.get("peso_kg", 0) for i in self.itens)

    @property
    def custo_materiais(self) -> float:
        return sum(i.get("custo_material", 0) for i in self.itens)

    @property
    def custo_insumos(self) -> float:
        """Rigorosamente 10% sobre o custo bruto dos materiais."""
        return self.custo_materiais * INSUMOS_RATE

    @property
    def custo_base_total(self) -> float:
        """Materiais + MO + Frete + Pintura + Insumos."""
        return (
            self.custo_materiais
            + self.mao_de_obra
            + self.frete
            + self.pintura
            + self.custo_insumos
        )

    @property
    def valor_final_bdi(self) -> float:
        """Rigorosamente 1.65 × custo_base_total."""
        return self.custo_base_total * BDI_MULTIPLIER

    @property
    def custo_por_kg(self) -> float:
        if self.peso_total_kg > 0:
            return self.valor_final_bdi / self.peso_total_kg
        return 0.0

    def get_resumo(self) -> dict:
        return {
            "peso_total_kg":    self.peso_total_kg,
            "custo_materiais":  self.custo_materiais,
            "mao_de_obra":      self.mao_de_obra,
            "frete":            self.frete,
            "pintura":          self.pintura,
            "custo_insumos":    self.custo_insumos,
            "custo_base_total": self.custo_base_total,
            "valor_final_bdi":  self.valor_final_bdi,
            "custo_por_kg":     self.custo_por_kg,
        }


# ── Regressão: Curva de Escala ─────────────────────────────────────────────
class AnaliseEscala:
    """
    Ajusta uma curva de potência (lei de escala) ao histórico de obras:
      valor_kg = a * peso^b
    Permite avaliar se o orçamento atual está acima/abaixo da curva histórica.
    """

    def __init__(self):
        self._a: float | None = None
        self._b: float | None = None
        self._r2: float = 0.0

    def treinar(self, historico: list[dict]):
        """
        historico: lista de dicts com 'peso_total_kg' e 'valor_total'.
        Ajuste em log-log → regressão linear.
        """
        dados = [(h["peso_total_kg"], h["valor_total"])
                 for h in historico
                 if h["peso_total_kg"] > 0 and h["valor_total"] > 0]

        if len(dados) < 2:
            self._a = None
            return

        pesos   = np.array([d[0] for d in dados], dtype=float)
        valores = np.array([d[1] for d in dados], dtype=float)

        log_p = np.log(pesos)
        log_v = np.log(valores / pesos)   # custo/kg em função da escala

        # Regressão linear: log(custo/kg) = log(a) + b*log(peso)
        coeffs  = np.polyfit(log_p, log_v, 1)
        self._b = coeffs[0]
        self._a = math.exp(coeffs[1])

        # R²
        log_v_pred = np.polyval(coeffs, log_p)
        ss_res = np.sum((log_v - log_v_pred) ** 2)
        ss_tot = np.sum((log_v - np.mean(log_v)) ** 2)
        self._r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0

    def prever_custo_kg(self, peso_kg: float) -> float | None:
        if self._a is None or peso_kg <= 0:
            return None
        return self._a * (peso_kg ** self._b)

    def percentil_atual(self, peso_kg: float, custo_kg_atual: float) -> float:
        """
        Retorna 0.0-1.0 indicando posição relativa ao intervalo ±40% da curva.
        0.5 = exatamente na curva | 0.0 = 40% abaixo | 1.0 = 40% acima.
        """
        referencia = self.prever_custo_kg(peso_kg)
        if referencia is None or referencia <= 0:
            return 0.5

        delta   = (custo_kg_atual - referencia) / referencia
        # Mapeia [-0.40, +0.40] → [0.0, 1.0]
        pct     = (delta + 0.40) / 0.80
        return max(0.0, min(1.0, pct))

    @property
    def r2(self) -> float:
        return self._r2

    @property
    def treinado(self) -> bool:
        return self._a is not None
