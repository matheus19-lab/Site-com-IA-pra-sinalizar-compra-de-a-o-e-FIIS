@echo off
echo ==========================================
echo   InvestIA Backend - Setup ^& Run
echo ==========================================

cd /d "%~dp0"

IF NOT EXIST venv (
    echo [1/3] Criando ambiente virtual...
    python -m venv venv
)

echo [2/3] Ativando ambiente virtual...
call venv\Scripts\activate

echo [3/3] Instalando dependencias...
pip install -r requirements.txt --quiet

echo.
echo Tudo pronto! Iniciando servidor...
echo URL: http://localhost:5000
echo.

python app.py
pause
