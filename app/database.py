"""
Gerenciador de Banco de Dados SQLite
Tabelas: perfis, chapas, fixacao, historico_obras
"""

import sqlite3
import os
from datetime import datetime


DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "orcamentos.db")


class DatabaseManager:
    def __init__(self):
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        self.db_path = DB_PATH

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self):
        conn = self.get_connection()
        c = conn.cursor()

        c.execute("""
            CREATE TABLE IF NOT EXISTS perfis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                tipo TEXT NOT NULL,
                peso_kg_m REAL NOT NULL,
                custo_kg REAL NOT NULL,
                arredondar_6m INTEGER DEFAULT 1
            )
        """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS chapas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                espessura TEXT NOT NULL,
                peso_kg_m2 REAL NOT NULL,
                custo_kg REAL NOT NULL
            )
        """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS fixacao (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                especificacao TEXT NOT NULL,
                custo_unitario REAL NOT NULL
            )
        """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS historico_obras (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_obra TEXT NOT NULL,
                peso_total_kg REAL NOT NULL,
                valor_total REAL NOT NULL,
                data TEXT NOT NULL
            )
        """)

        conn.commit()
        conn.close()

    def seed_mock_data(self):
        conn = self.get_connection()
        c = conn.cursor()

        # Só insere se tabelas estiverem vazias
        c.execute("SELECT COUNT(*) FROM perfis")
        if c.fetchone()[0] == 0:
            perfis = [
                # (nome, tipo, peso_kg_m, custo_kg, arredondar_6m)
                ("Metalon 20x20x2mm",  "Metalon", 0.89,  8.50, 1),
                ("Metalon 30x30x2mm",  "Metalon", 1.36,  8.50, 1),
                ("Metalon 40x40x2mm",  "Metalon", 1.84,  8.50, 1),
                ("Metalon 50x50x3mm",  "Metalon", 3.54,  8.20, 1),
                ("Metalon 60x40x3mm",  "Metalon", 3.54,  8.20, 1),
                ("Metalon 80x40x3mm",  "Metalon", 4.45,  8.20, 1),
                ("Metalon 100x50x3mm", "Metalon", 5.63,  8.00, 1),
                ("W 150x13",           "W",       13.00, 9.20, 1),
                ("W 200x19",           "W",       19.00, 9.20, 1),
                ("W 250x25",           "W",       25.10, 9.00, 1),
                ("W 310x38",           "W",       38.70, 9.00, 1),
                ("HP 200x53",          "HP",      53.50, 9.50, 1),
                ("HP 250x62",          "HP",      62.00, 9.50, 1),
                ("U 76x5mm",           "U",       5.94,  8.80, 1),
                ("U 100x6mm",          "U",       8.34,  8.80, 1),
                ("UE 75x40x5mm",       "UE",      5.40,  8.80, 0),
                ("UE 100x50x5mm",      "UE",      7.90,  8.60, 0),
                ("UE 150x65x7mm",      "UE",      14.00, 8.60, 0),
            ]
            c.executemany(
                "INSERT INTO perfis (nome, tipo, peso_kg_m, custo_kg, arredondar_6m) VALUES (?,?,?,?,?)",
                perfis
            )

        c.execute("SELECT COUNT(*) FROM chapas")
        if c.fetchone()[0] == 0:
            chapas = [
                # (espessura, peso_kg_m2, custo_kg)
                ("Chapa 3/16\" (4,76mm)",  37.30, 9.00),
                ("Chapa 1/4\" (6,35mm)",   49.90, 8.80),
                ("Chapa 5/16\" (7,94mm)",  62.30, 8.80),
                ("Chapa 3/8\" (9,53mm)",   74.80, 8.60),
                ("Chapa 1/2\" (12,7mm)",   99.70, 8.40),
                ("Chapa 5/8\" (15,87mm)",  124.6, 8.40),
                ("Chapa 3/4\" (19,05mm)",  149.5, 8.20),
                ("Chapa 1\" (25,4mm)",     199.4, 8.00),
            ]
            c.executemany(
                "INSERT INTO chapas (espessura, peso_kg_m2, custo_kg) VALUES (?,?,?)",
                chapas
            )

        c.execute("SELECT COUNT(*) FROM fixacao")
        if c.fetchone()[0] == 0:
            fixacao = [
                ("Parafuso M12x30 A325",       1.85),
                ("Parafuso M16x40 A325",        2.90),
                ("Parafuso M20x50 A325",        4.50),
                ("Parafuso M24x60 A325",        7.20),
                ("Porca M12",                   0.65),
                ("Porca M16",                   0.90),
                ("Porca M20",                   1.40),
                ("Arruela Lisa 1\" SAE",         0.35),
                ("Arruela de Pressão M16",       0.28),
                ("Eletrodo E6013 3,25mm (kg)",  18.00),
                ("Eletrodo E7018 3,25mm (kg)",  22.00),
                ("Rebite Pop 4,8x12mm",          0.18),
                ("Chumbador M12x150mm",          4.20),
                ("Chumbador M16x200mm",          7.80),
            ]
            c.executemany(
                "INSERT INTO fixacao (especificacao, custo_unitario) VALUES (?,?)",
                fixacao
            )

        c.execute("SELECT COUNT(*) FROM historico_obras")
        if c.fetchone()[0] == 0:
            historico = [
                ("Galpão Industrial - Campinas",    8500.0,  145000.0, "2022-03-15"),
                ("Cobertura Estacionamento - SP",   12300.0, 198000.0, "2022-07-22"),
                ("Passarela Pedestre - RJ",          3200.0,  68000.0,  "2022-11-10"),
                ("Estrutura Mezanino - Guarulhos",   5700.0,  95000.0,  "2023-02-18"),
                ("Galpão Logístico - Jundiaí",      22000.0, 340000.0, "2023-05-30"),
                ("Torre Silos - Ribeirão Preto",     6800.0,  118000.0, "2023-08-14"),
                ("Cobertura Quadra - São Bernardo",  4100.0,  72000.0,  "2023-11-25"),
                ("Hangar Aeronaves - Bauru",        35000.0, 510000.0, "2024-01-08"),
                ("Estrutura Solar - Sorocaba",       9200.0,  152000.0, "2024-04-19"),
                ("Galpão Frigorífico - Limeira",    18500.0, 289000.0, "2024-07-03"),
                ("Ponte Rolante - Santo André",      7300.0,  128000.0, "2024-09-21"),
                ("Módulos Prefabricados - Campinas", 11000.0, 178000.0, "2024-12-05"),
            ]
            c.executemany(
                "INSERT INTO historico_obras (nome_obra, peso_total_kg, valor_total, data) VALUES (?,?,?,?)",
                historico
            )

        conn.commit()
        conn.close()

    # ── PERFIS ──────────────────────────────────────────────────────────────
    def get_perfis(self):
        conn = self.get_connection()
        rows = conn.execute("SELECT * FROM perfis ORDER BY tipo, nome").fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def add_perfil(self, nome, tipo, peso_kg_m, custo_kg, arredondar_6m):
        conn = self.get_connection()
        conn.execute(
            "INSERT INTO perfis (nome, tipo, peso_kg_m, custo_kg, arredondar_6m) VALUES (?,?,?,?,?)",
            (nome, tipo, peso_kg_m, custo_kg, arredondar_6m)
        )
        conn.commit(); conn.close()

    def update_perfil(self, id_, nome, tipo, peso_kg_m, custo_kg, arredondar_6m):
        conn = self.get_connection()
        conn.execute(
            "UPDATE perfis SET nome=?, tipo=?, peso_kg_m=?, custo_kg=?, arredondar_6m=? WHERE id=?",
            (nome, tipo, peso_kg_m, custo_kg, arredondar_6m, id_)
        )
        conn.commit(); conn.close()

    def delete_perfil(self, id_):
        conn = self.get_connection()
        conn.execute("DELETE FROM perfis WHERE id=?", (id_,))
        conn.commit(); conn.close()

    # ── CHAPAS ───────────────────────────────────────────────────────────────
    def get_chapas(self):
        conn = self.get_connection()
        rows = conn.execute("SELECT * FROM chapas ORDER BY peso_kg_m2").fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def add_chapa(self, espessura, peso_kg_m2, custo_kg):
        conn = self.get_connection()
        conn.execute(
            "INSERT INTO chapas (espessura, peso_kg_m2, custo_kg) VALUES (?,?,?)",
            (espessura, peso_kg_m2, custo_kg)
        )
        conn.commit(); conn.close()

    def update_chapa(self, id_, espessura, peso_kg_m2, custo_kg):
        conn = self.get_connection()
        conn.execute(
            "UPDATE chapas SET espessura=?, peso_kg_m2=?, custo_kg=? WHERE id=?",
            (espessura, peso_kg_m2, custo_kg, id_)
        )
        conn.commit(); conn.close()

    def delete_chapa(self, id_):
        conn = self.get_connection()
        conn.execute("DELETE FROM chapas WHERE id=?", (id_,))
        conn.commit(); conn.close()

    # ── FIXAÇÃO ───────────────────────────────────────────────────────────
    def get_fixacao(self):
        conn = self.get_connection()
        rows = conn.execute("SELECT * FROM fixacao ORDER BY especificacao").fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def add_fixacao(self, especificacao, custo_unitario):
        conn = self.get_connection()
        conn.execute(
            "INSERT INTO fixacao (especificacao, custo_unitario) VALUES (?,?)",
            (especificacao, custo_unitario)
        )
        conn.commit(); conn.close()

    def update_fixacao(self, id_, especificacao, custo_unitario):
        conn = self.get_connection()
        conn.execute(
            "UPDATE fixacao SET especificacao=?, custo_unitario=? WHERE id=?",
            (especificacao, custo_unitario, id_)
        )
        conn.commit(); conn.close()

    def delete_fixacao(self, id_):
        conn = self.get_connection()
        conn.execute("DELETE FROM fixacao WHERE id=?", (id_,))
        conn.commit(); conn.close()

    # ── HISTÓRICO ────────────────────────────────────────────────────────
    def get_historico(self):
        conn = self.get_connection()
        rows = conn.execute("SELECT * FROM historico_obras ORDER BY data DESC").fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def add_historico(self, nome_obra, peso_total_kg, valor_total, data=None):
        if data is None:
            data = datetime.now().strftime("%Y-%m-%d")
        conn = self.get_connection()
        conn.execute(
            "INSERT INTO historico_obras (nome_obra, peso_total_kg, valor_total, data) VALUES (?,?,?,?)",
            (nome_obra, peso_total_kg, valor_total, data)
        )
        conn.commit(); conn.close()

    def update_historico(self, id_, nome_obra, peso_total_kg, valor_total, data):
        conn = self.get_connection()
        conn.execute(
            "UPDATE historico_obras SET nome_obra=?, peso_total_kg=?, valor_total=?, data=? WHERE id=?",
            (nome_obra, peso_total_kg, valor_total, data, id_)
        )
        conn.commit(); conn.close()

    def delete_historico(self, id_):
        conn = self.get_connection()
        conn.execute("DELETE FROM historico_obras WHERE id=?", (id_,))
        conn.commit(); conn.close()
