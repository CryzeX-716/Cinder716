#!/usr/bin/env bash
# language: bash, file: setup.sh
# Cinder 716 — installation du venv, des dependances, de l'icone et du lanceur.
# Cible autorisee uniquement.

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "============================================================"
echo " CINDER 716 — INSTALLATION"
echo "============================================================"
echo ""

# ---------------------------------------------------------------------------
# 1. Permissions du script lui-meme
# ---------------------------------------------------------------------------
if [ ! -x "$SCRIPT_DIR/setup.sh" ]; then
    if [ "$1" != "--force" ]; then
        echo "Failed: I need permission to execute it."
        echo "Run: chmod +x setup.sh && ./setup.sh"
        exit 1
    fi
fi
echo "[1/8] Permissions setup.sh : OK"

# ---------------------------------------------------------------------------
# 2. Permission du script principal
# ---------------------------------------------------------------------------
if [ ! -f "$SCRIPT_DIR/Cinder716.py" ]; then
    echo "Failed: Cinder716.py introuvable."
    exit 1
fi
if [ ! -x "$SCRIPT_DIR/Cinder716.py" ]; then
    chmod +x "$SCRIPT_DIR/Cinder716.py" 2>/dev/null || true
fi
echo "[2/8] Cinder716.py : OK"

# ---------------------------------------------------------------------------
# 3. Python et module venv
# ---------------------------------------------------------------------------
if ! command -v python3 >/dev/null 2>&1; then
    echo "Failed: python3 introuvable."
    exit 1
fi
PY_VER="$(python3 --version 2>&1)"
echo "[3/8] Python : $PY_VER"

if ! python3 -c "import venv" >/dev/null 2>&1; then
    echo "Failed: module venv absent. sudo apt install -y python3-venv"
    exit 1
fi
echo "[3/8] Module venv : OK"

# ---------------------------------------------------------------------------
# 4. requirements.txt
# ---------------------------------------------------------------------------
if [ ! -f "$SCRIPT_DIR/requirements.txt" ]; then
    echo "Failed: requirements.txt manquant."
    exit 1
fi
echo "[4/8] requirements.txt : OK"

# ---------------------------------------------------------------------------
# 5. venv et dependances
# ---------------------------------------------------------------------------
if [ ! -d "$SCRIPT_DIR/venv" ]; then
    echo "[5/8] Creation du venv..."
    python3 -m venv "$SCRIPT_DIR/venv"
else
    echo "[5/8] venv deja present."
fi

# shellcheck disable=SC1091
source "$SCRIPT_DIR/venv/bin/activate"

python3 -m pip install --upgrade pip >/dev/null 2>&1 || true
python3 -m pip install -r "$SCRIPT_DIR/requirements.txt"

if ! python3 -c "import aiohttp" >/dev/null 2>&1; then
    echo "Failed: aiohttp non installe apres pip install."
    exit 1
fi
AIO_VER="$(python3 -c "import aiohttp; print(aiohttp.__version__)" 2>/dev/null || echo "?")"
echo "[5/8] aiohttp $AIO_VER : OK"

# ---------------------------------------------------------------------------
# 6. Icone
# ---------------------------------------------------------------------------
echo "[6/8] Recherche de l'icone..."
ICON_PATH=""
for cand in cinder.ico Cinder.ico cinder.png Cinder.png cinder.svg Cinder.svg; do
    if [ -f "$SCRIPT_DIR/$cand" ]; then
        ICON_PATH="$SCRIPT_DIR/$cand"
        echo "  Icone : $ICON_PATH"
        break
    fi
done
if [ -z "$ICON_PATH" ]; then
    echo "  Aucune icone dans $SCRIPT_DIR."
    echo "  Fallback : utilities-terminal."
    ICON_PATH="utilities-terminal"
fi

# ---------------------------------------------------------------------------
# 7. Entree de bureau (GNOME + XFCE)
# ---------------------------------------------------------------------------
echo "[7/8] Entree de bureau..."

TERM_CMD=""
if command -v gnome-terminal >/dev/null 2>&1; then
    TERM_CMD="gnome-terminal -- bash -c"
elif command -v xfce4-terminal >/dev/null 2>&1; then
    TERM_CMD="xfce4-terminal -e"
elif command -v konsole >/dev/null 2>&1; then
    TERM_CMD="konsole -e"
else
    TERM_CMD="xterm -e"
fi
echo "  Terminal : $TERM_CMD"

DESKTOP_DIR="${HOME}/Desktop"
[ -d "$DESKTOP_DIR" ] || DESKTOP_DIR="${HOME}/Bureau"
mkdir -p "$DESKTOP_DIR"

DESKTOP_FILE="$DESKTOP_DIR/Cinder716.desktop"

RUN_CMD="cd '$SCRIPT_DIR' && source venv/bin/activate && python3 Cinder716.py --gui; exec bash"

cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=Cinder 716
Comment=Cinder 716 — banc de charge multi-services
Exec=$TERM_CMD "$RUN_CMD"
Path=$SCRIPT_DIR
Icon=$ICON_PATH
Terminal=false
Categories=Network;Security;
StartupNotify=true
EOF

chmod +x "$DESKTOP_FILE" 2>/dev/null || true

if command -v gio >/dev/null 2>&1; then
    gio set "$DESKTOP_FILE" metadata::trusted true 2>/dev/null || true
fi

APPS_DIR="${HOME}/.local/share/applications"
mkdir -p "$APPS_DIR"
cp -f "$DESKTOP_FILE" "$APPS_DIR/Cinder716.desktop"
chmod +x "$APPS_DIR/Cinder716.desktop" 2>/dev/null || true

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPS_DIR" 2>/dev/null || true
fi

if command -v xfdesktop >/dev/null 2>&1; then
    xfdesktop --reload 2>/dev/null || true
fi

echo "  Bureau : $DESKTOP_FILE"
echo "  Menu   : $APPS_DIR/Cinder716.desktop"

# ---------------------------------------------------------------------------
# 8. Lanceur terminal cinder716
# ---------------------------------------------------------------------------
echo "[8/8] Lanceur cinder716..."

BIN_DIR="${HOME}/.local/bin"
mkdir -p "$BIN_DIR"

LAUNCHER_SRC="$SCRIPT_DIR/cinder716"
LAUNCHER_DST="$BIN_DIR/cinder716"

if [ -f "$LAUNCHER_SRC" ]; then
    chmod +x "$LAUNCHER_SRC" 2>/dev/null || true
    ln -sf "$LAUNCHER_SRC" "$LAUNCHER_DST"
    echo "  Lien : $LAUNCHER_DST -> $LAUNCHER_SRC"
else
    echo "  cinder716 absent du depot — creation d'un lanceur minimal."
    cat > "$LAUNCHER_DST" <<EOF
#!/usr/bin/env bash
set -e
cd "$SCRIPT_DIR"
if [ -f venv/bin/activate ]; then
    source venv/bin/activate
fi
exec python3 Cinder716.py --cli "\$@"
EOF
    chmod +x "$LAUNCHER_DST" 2>/dev/null || true
    echo "  Lanceur : $LAUNCHER_DST"
fi

case ":$PATH:" in
    *":$BIN_DIR:"*) ;;
    *)
        echo "  Attention : $BIN_DIR n'est pas dans le PATH."
        echo "  Ajoute : export PATH=\"\$HOME/.local/bin:\$PATH\" dans ~/.zshrc"
        ;;
esac

# ---------------------------------------------------------------------------
# Fin
# ---------------------------------------------------------------------------
echo ""
echo "============================================================"
echo " INSTALLATION TERMINEE"
echo "============================================================"
echo ""
echo "Lancement :"
echo "  - Bureau            : double-clic sur Cinder 716"
echo "  - Terminal (CLI)    : cinder716 -i 127.0.0.1 -p 8000 -r 100"
echo "  - Terminal (GUI)    : source venv/bin/activate && python3 Cinder716.py --gui"
echo "  - Verification      : python3 test_environment.py"
echo ""
echo "Si le bureau affiche 'fichier non verifie' (GNOME) :"
echo "  gio set ~/Desktop/Cinder716.desktop metadata::trusted true"
echo ""
