@echo off
chcp 65001 >nul
title SteelBudget Pro — Build EXE
color 0B

echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║       SteelBudget Pro — Gerador de Executável        ║
echo  ║            Estruturas Metálicas v1.0                  ║
echo  ╚══════════════════════════════════════════════════════╝
echo.

:: ── Verifica Python ────────────────────────────────────────────────────
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERRO] Python nao encontrado. Instale Python 3.10+ em python.org
    pause & exit /b 1
)
echo  [OK] Python encontrado.

:: ── Cria e ativa venv ──────────────────────────────────────────────────
if not exist "venv\" (
    echo  [..] Criando ambiente virtual...
    python -m venv venv
)
call venv\Scripts\activate.bat
echo  [OK] Ambiente virtual ativo.

:: ── Instala dependências ───────────────────────────────────────────────
echo  [..] Instalando dependencias (pode levar alguns minutos)...
pip install --upgrade pip -q
pip install customtkinter reportlab numpy pyinstaller -q
if errorlevel 1 (
    echo  [ERRO] Falha ao instalar dependencias.
    pause & exit /b 1
)
echo  [OK] Dependencias instaladas.

:: ── Ícone (opcional) ──────────────────────────────────────────────────
set ICON_FLAG=
if exist "icon.ico" set ICON_FLAG=--icon=icon.ico

:: ── PyInstaller ────────────────────────────────────────────────────────
echo  [..] Compilando executavel com PyInstaller...
python -m PyInstaller ^
    --onefile ^
    --windowed ^
    --name "SteelBudgetPro" ^
    --add-data "app;app" ^
    %ICON_FLAG% ^
    --hidden-import customtkinter ^
    --hidden-import reportlab ^
    --hidden-import numpy ^
    --hidden-import scipy ^
    --collect-all customtkinter ^
    --collect-data reportlab ^
    --noconfirm ^
    main.py

if errorlevel 1 (
    echo.
    echo  [ERRO] Falha na compilacao. Verifique a mensagem acima.
    pause & exit /b 1
)

:: ── Resultado ─────────────────────────────────────────────────────────
echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║                   BUILD CONCLUÍDO!                   ║
echo  ╚══════════════════════════════════════════════════════╝
echo.
echo  Executavel gerado em:
echo    dist\SteelBudgetPro.exe
echo.
echo  Para distribuir: copie apenas o arquivo .exe.
echo  O banco de dados (orcamentos.db) sera criado automaticamente
echo  na mesma pasta onde o .exe for executado.
echo.

:: Abre a pasta dist automaticamente
if exist "dist\SteelBudgetPro.exe" (
    explorer dist
)

pause
