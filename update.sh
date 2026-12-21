#!/usr/bin/env bash
# language: bash, file: update.sh
# Cinder 716 — mise a jour du depot et des dependances.

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "============================================================"
echo " CINDER 716 — MISE A JOUR"
echo "============================================================"
echo ""

# --- Verification des permissions ---------------------------------------
if [ ! -x "update.sh" ] && [ "$(basename "$0")" = "update.sh" ]; then
    if [ "$1" != "--force" ]; then
        echo "Failed: I need permission to execute it."
        echo "Run: chmod +x update.sh && ./update.sh"
        exit 1
    fi
fi

# --- Verification de git ------------------------------------------------
if ! command -v git >/dev/null 2>&1; then
    echo "Failed: git introuvable."
    exit 1
fi
echo "[1/5] git : OK"

if [ ! -d ".git" ]; then
    echo "Failed: ce dossier n'est pas un depot git."
    exit 1
fi
echo "[2/5] depot git : OK"

# --- Recuperation des changements ---------------------------------------
echo "[3/5] git pull..."
if ! git pull --ff-only; then
    echo "Failed: git pull a echoue."
    echo "Le depot local a peut-etre des commits divergents."
    echo "Verifie avec: git status && git log --oneline -5"
    exit 1
fi
echo "[3/5] git pull : OK"

# --- Verification du venv -----------------------------------------------
if [ ! -d "venv" ]; then
    echo "Failed: venv absent. Lance d'abord ./setup.sh"
    exit 1
fi
# shellcheck disable=SC1091
source venv/bin/activate
echo "[4/5] venv : OK"

# --- Reinstallation des dependances -------------------------------------
if [ -f "requirements.txt" ]; then
    echo "[5/5] Installation des dependances..."
    python3 -m pip install --upgrade pip >/dev/null 2>&1 || true
    python3 -m pip install -r requirements.txt
    if ! python3 -c "import aiohttp" >/dev/null 2>&1; then
        echo "Failed: aiohttp non installe apres pip install."
        exit 1
    fi
    AIO_VER="$(python3 -c "import aiohttp; print(aiohttp.__version__)" 2>/dev/null || echo "?")"
    echo "[5/5] aiohttp $AIO_VER : OK"
else
    echo "[5/5] requirements.txt absent, etape sautee."
fi

echo ""
echo "============================================================"
echo " MISE A JOUR TERMINEE"
echo "============================================================"
echo ""
echo "Lance avec :"
echo "  source venv/bin/activate && python3 Cinder716.py"
echo ""
