#!/bin/bash
# InvestIA Backend — Start Script (Linux/macOS)
set -e

echo "=========================================="
echo "  InvestIA Backend — Setup & Run"
echo "=========================================="

cd "$(dirname "$0")"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "[1/3] Criando ambiente virtual..."
    python3 -m venv venv
fi

# Activate
echo "[2/3] Ativando ambiente virtual..."
source venv/bin/activate

# Install dependencies
echo "[3/3] Instalando dependências..."
pip install -r requirements.txt --quiet

echo ""
echo "✅ Tudo pronto! Iniciando servidor..."
echo "   URL: http://localhost:5000"
echo "   Health: http://localhost:5000/api/health"
echo ""

python app.py
