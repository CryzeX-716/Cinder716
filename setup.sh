#!/usr/bin/env bash
# language: bash, file: setup.sh
# Cinder 716 — installation du venv, des dependances, et de l'entree de bureau.

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "============================================================"
echo " CINDER 716 — INSTALLATION"
echo "============================================================"
echo ""

# --- Verification des permissions ---------------------------------------
if [ ! -x "setup.sh" ] && [ "$(basename "$0")" = "setup.sh" ]; then
    if [ "$1" != "--force" ]; then
        echo "Failed: I need permission to execute it."
        echo "Run: chmod +x setup.sh && ./setup.sh"
        exit 1
    fi
fi

if [ ! -x "Cinder716.py" ]; then
    chmod +x "Cinder716.py" 2>/dev/null || true
fi

# --- Verification de python3 --------------------------------------------
if ! command -v python3 >/dev/null 2>&1; then
    echo "Failed: python3 introuvable. Installe python3."
    exit 1
fi

PY_VER="$(python3 --version 2>&1)"
echo "[1/6] Python detecte : $PY_VER"

# --- Verification de python3-venv ---------------------------------------
if ! python3 -c "import venv" >/dev/null 2>&1; then
    echo "Failed: module venv absent. Installe python3-venv :"
    echo "  sudo apt update && sudo apt install -y python3-venv"
    exit 1
fi
echo "[2/6] Module venv : OK"

# --- Verification de requirements.txt -----------------------------------
if [ ! -f "requirements.txt" ]; then
    echo "Failed: requirements.txt manquant."
    exit 1
fi
echo "[3/6] requirements.txt : OK"

# --- Creation du venv ----------------------------------------------------
if [ ! -d "venv" ]; then
    echo "[4/6] Creation du venv..."
    python3 -m venv venv
else
    echo "[4/6] venv deja present."
fi

# shellcheck disable=SC1091
source venv/bin/activate

# --- Installation des dependances ---------------------------------------
echo "[5/6] Installation des dependances..."
python3 -m pip install --upgrade pip >/dev/null 2>&1 || true
python3 -m pip install -r requirements.txt

# --- Verification de l'import -------------------------------------------
if ! python3 -c "import aiohttp" >/dev/null 2>&1; then
    echo "Failed: aiohttp non installe apres pip install."
    exit 1
fi
AIO_VER="$(python3 -c "import aiohttp; print(aiohttp.__version__)" 2>/dev/null || echo "?")"
echo "[5/6] aiohttp $AIO_VER : OK"

# --- Entree de bureau ----------------------------------------------------
echo "[6/6] Creation de l'entree de bureau..."
DESKTOP_DIR="${HOME}/Desktop"
[ -d "$DESKTOP_DIR" ] || DESKTOP_DIR="${HOME}/Bureau"
mkdir -p "$DESKTOP_DIR"

ICON_PATH="$SCRIPT_DIR/cinder.ico"
if [ ! -f "$ICON_PATH" ]; then
    ICON_PATH="utilities-terminal"
fi

DESKTOP_FILE="$DESKTOP_DIR/Cinder716.desktop"
cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=Cinder 716
Comment=Cinder 716 — banc de charge multi-services
Exec=gnome-terminal -- bash -c "cd '$SCRIPT_DIR' && source venv/bin/activate && python3 Cinder716.py --gui; exec bash"
Path=$SCRIPT_DIR
Icon=$ICON_PATH
Terminal=false
Categories=Network;Security;
EOF

chmod +x "$DESKTOP_FILE" 2>/dev/null || true
echo "[6/6] Entree de bureau : $DESKTOP_FILE"

echo ""
echo "============================================================"
echo " INSTALLATION TERMINEE"
echo "============================================================"
echo ""
echo "Pour lancer :"
echo "  - Depuis le bureau : double-clique sur Cinder 716"
echo "  - Depuis le terminal : source venv/bin/activate && python3 Cinder716.py"
echo "  - En mode terminal seul : python3 Cinder716.py --cli"
echo ""
