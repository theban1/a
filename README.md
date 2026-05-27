# SteelBudget Pro — Estruturas Metálicas

Sistema de orçamentos e precificação para engenharia de estruturas metálicas.

## ⚡ Gerar o .EXE (Windows)

### Pré-requisito
- Python 3.10 ou superior instalado: https://python.org/downloads
  - Durante a instalação, marque **"Add Python to PATH"**

### Passos

1. Extraia (ou clone) esta pasta em qualquer local do seu PC
2. Dê **duplo clique** em `build_exe.bat`
3. Aguarde ~3 minutos (instala dependências + compila)
4. O arquivo `dist\SteelBudgetPro.exe` será gerado e a pasta abrirá automaticamente

### Distribuição
- Copie apenas o `SteelBudgetPro.exe` para onde quiser
- O banco de dados `orcamentos.db` é criado automaticamente na mesma pasta do .exe

---

## 🖥️ Rodar sem compilar (modo desenvolvimento)

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Rodar
python main.py
```

---

## Estrutura do Projeto

```
steel_budget/
├── main.py                    # Ponto de entrada
├── requirements.txt
├── build_exe.bat              # Script de build Windows
├── app/
│   ├── database.py            # SQLite — CRUD + mock data
│   ├── engine.py              # Motor de cálculo + regressão
│   ├── pdf_generator.py       # Geração de PDF (ReportLab)
│   └── ui/
│       ├── app_window.py      # Janela principal + sidebar
│       ├── workspace_screen.py # Tela 1 — Orçamentos
│       └── database_screen.py  # Tela 2 — Banco de Dados
└── data/
    └── orcamentos.db          # Criado automaticamente
```

## Regras de Negócio Implementadas

| Regra | Implementação |
|-------|--------------|
| Perfis lineares — entrada em metros | `calcular_item_perfil()` |
| Arredondamento para múltiplo de 6m | `arredondar_para_barra()` — exceto UE |
| Chapas — entrada em m² | `calcular_item_chapa()` |
| Insumos = 10% dos materiais | `MotorCalculo.custo_insumos` |
| BDI = 1,65× custo base total | `MotorCalculo.valor_final_bdi` |
| Termômetro de escala (regressão) | `AnaliseEscala` — lei de potência |
