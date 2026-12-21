#!/usr/bin/env bash
# language: bash, file: setup.sh
# Cinder 716 / Cryzex716 — menu d'installateurs.

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

if [ ! -x "$SCRIPT_DIR/setup.sh" ]; then
    if [ "$1" != "--force" ]; then
        echo "Failed: I need permission to execute it."
        echo "Run: chmod +x setup.sh && ./setup.sh"
        exit 1
    fi
fi

have() { command -v "$1" >/dev/null 2>&1; }

ensure_venv() {
    if [ ! -d "$SCRIPT_DIR/venv" ]; then
        echo "  Creation du venv..."
        python3 -m venv "$SCRIPT_DIR/venv"
    fi
    # shellcheck disable=SC1091
    source "$SCRIPT_DIR/venv/bin/activate"
}

pip_install() {
    python3 -m pip install --upgrade pip >/dev/null 2>&1 || true
    python3 -m pip install "$@"
}

find_icon() {
    for cand in cinder.ico Cinder.ico cinder.png Cinder.png cinder.svg Cinder.svg; do
        if [ -f "$SCRIPT_DIR/$cand" ]; then
            echo "$SCRIPT_DIR/$cand"
            return
        fi
    done
    echo "utilities-terminal"
}

detect_term() {
    if have gnome-terminal; then echo "gnome-terminal -- bash -c"
    elif have xfce4-terminal; then echo "xfce4-terminal -e"
    elif have konsole; then echo "konsole -e"
    else echo "xterm -e"; fi
}

desktop_dir() {
    local d="${HOME}/Desktop"
    if [ -d "${HOME}/Bureau" ] && [ ! -d "${HOME}/Desktop" ]; then
        d="${HOME}/Bureau"
    fi
    if have xdg-user-dir; then
        local x
        x="$(xdg-user-dir DESKTOP 2>/dev/null || true)"
        if [ -n "$x" ] && [ -d "$x" ]; then d="$x"; fi
    fi
    echo "$d"
}

make_desktop() {
    local name="$1" comment="$2" cmd="$3" icon="$4"
    local ddir apps term file
    ddir="$(desktop_dir)"
    apps="${HOME}/.local/share/applications"
    mkdir -p "$ddir" "$apps"
    term="$(detect_term)"
    file="$ddir/${name}.desktop"
    cat > "$file" <<EOF
[Desktop Entry]
Type=Application
Name=$name
Comment=$comment
Exec=$term "$cmd"
Path=$SCRIPT_DIR
Icon=$icon
Terminal=false
Categories=Network;Security;
StartupNotify=true
EOF
    chmod +x "$file" 2>/dev/null || true
    if have gio; then gio set "$file" metadata::trusted true 2>/dev/null || true; fi
    cp -f "$file" "$apps/${name}.desktop"
    chmod +x "$apps/${name}.desktop" 2>/dev/null || true
    echo "  Bureau : $file"
}

refresh_desktop() {
    if have update-desktop-database; then
        update-desktop-database "${HOME}/.local/share/applications" 2>/dev/null || true
    fi
    if have xfdesktop; then
        xfdesktop --reload 2>/dev/null || true
    fi
}

link_launcher() {
    local bin="${HOME}/.local/bin"
    mkdir -p "$bin"
    if [ -f "$SCRIPT_DIR/cinder716" ]; then
        chmod +x "$SCRIPT_DIR/cinder716" 2>/dev/null || true
        ln -sf "$SCRIPT_DIR/cinder716" "$bin/cinder716"
        echo "  Lanceur : $bin/cinder716"
    fi
    case ":$PATH:" in
        *":$bin:"*) ;;
        *) echo "  Attention : $bin n'est pas dans le PATH." ;;
    esac
}

# ---------------------------------------------------------------------------
# 0 — Cinder 716
# ---------------------------------------------------------------------------

install_cinder716() {
    echo ""
    echo "=== [0] CINDER 716 — installation complete ==="

    if ! have python3; then
        echo "Failed: python3 introuvable."
        return 1
    fi
    if ! python3 -c "import venv" >/dev/null 2>&1; then
        echo "Failed: module venv absent. sudo apt install -y python3-venv"
        return 1
    fi

    ensure_venv

    if [ -f requirements.txt ]; then
        pip_install -r requirements.txt
    else
        pip_install "aiohttp>=3.9.0"
    fi

    if ! python3 -c "import aiohttp" >/dev/null 2>&1; then
        echo "Failed: aiohttp non installe."
        return 1
    fi

    chmod +x Cinder716.py 2>/dev/null || true
    link_launcher

    make_desktop "Cinder716" "Cinder 716 — banc de charge, mode terminal" \
        "cd '$SCRIPT_DIR' && source venv/bin/activate && python3 Cinder716.py --cli; exec bash" \
        "$(find_icon)"

    if [ -f design.py ]; then
        if ! python3 -c "import PySide6" >/dev/null 2>&1; then
            pip_install "PySide6>=6.6.0" || true
        fi
        if python3 -c "import PySide6" >/dev/null 2>&1; then
            make_desktop "Cinder716-Design" "Cinder 716 — panneau graphique PySide6" \
                "cd '$SCRIPT_DIR' && source venv/bin/activate && python3 design.py; exec bash" \
                "$(find_icon)"
        else
            echo "  PySide6 non installe — design.py non lie."
        fi
    fi

    if [ -f test_environment.py ]; then
        python3 test_environment.py || true
    fi

    refresh_desktop

    echo ""
    echo "OK. Cinder 716 installe."
    echo "  CLI    : cinder716"
    echo "  Design : cinder716 --design"
}

# ---------------------------------------------------------------------------
# 1 — Cryzex716
# ---------------------------------------------------------------------------

install_cryzex716() {
    echo ""
    echo "=== [1] CRYZEX716 — installation ==="

    local script=""
    for cand in cryzex716.py Cryzex716.py; do
        if [ -f "$SCRIPT_DIR/$cand" ]; then
            script="$SCRIPT_DIR/$cand"
            break
        fi
    done

    if [ -z "$script" ]; then
        echo "Failed: cryzex716.py introuvable dans $SCRIPT_DIR"
        echo "  Depose ton script a la racine du depot sous le nom cryzex716.py"
        return 1
    fi

    if ! have python3; then
        echo "Failed: python3 introuvable."
        return 1
    fi
    if ! python3 -c "import venv" >/dev/null 2>&1; then
        echo "Failed: module venv absent. sudo apt install -y python3-venv"
        return 1
    fi

    ensure_venv

    if [ -f cryzex_requirements.txt ]; then
        pip_install -r cryzex_requirements.txt
    elif [ -f requirements.txt ]; then
        pip_install -r requirements.txt
    else
        pip_install "aiohttp>=3.9.0"
    fi

    chmod +x "$script" 2>/dev/null || true

    local base
    base="$(basename "$script")"

    make_desktop "Cryzex716" "Cryzex716 — banc DoS personnel" \
        "cd '$SCRIPT_DIR' && source venv/bin/activate && python3 '$base'; exec bash" \
        "$(find_icon)"

    refresh_desktop

    echo ""
    echo "OK. Cryzex716 installe."
    echo "  Script : $script"
    echo "  Lance  : cd $SCRIPT_DIR && source venv/bin/activate && python3 $base"
}

# ---------------------------------------------------------------------------
# 5 / 6
# ---------------------------------------------------------------------------

update_install() {
    echo ""
    echo "=== [5] Mise a jour ==="
    if [ ! -d .git ]; then
        echo "Failed: pas un depot git."
        return 1
    fi
    git pull --ff-only || { echo "Failed: git pull."; return 1; }
    ensure_venv
    if [ -f requirements.txt ]; then pip_install -r requirements.txt; fi
    link_launcher
    echo "OK."
}

uninstall_all() {
    echo ""
    echo "=== [6] Desinstallation ==="
    local ddir apps
    ddir="$(desktop_dir)"
    apps="${HOME}/.local/share/applications"
    rm -f "$ddir/Cinder716.desktop" "$ddir/Cinder716-Design.desktop" "$ddir/Cryzex716.desktop"
    rm -f "${HOME}/Desktop/Cinder716.desktop" "${HOME}/Desktop/Cinder716-Design.desktop" "${HOME}/Desktop/Cryzex716.desktop"
    rm -f "${HOME}/Bureau/Cinder716.desktop" "${HOME}/Bureau/Cinder716-Design.desktop" "${HOME}/Bureau/Cryzex716.desktop"
    rm -f "$apps/Cinder716.desktop" "$apps/Cinder716-Design.desktop" "$apps/Cryzex716.desktop"
    rm -f "${HOME}/.local/bin/cinder716"
    rm -f "${HOME}/cinder716_report.json" "${HOME}/cinder716_history.json"
    rm -f "${HOME}/cryzex716_report.json" "${HOME}/cryzex716_history.json"
    echo "  Bureau, menu et lanceur retires."
    echo "  Pour retirer le dossier complet : rm -rf $SCRIPT_DIR"
    refresh_desktop
}

# ---------------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------------

show_menu() {
    echo ""
    echo "============================================================"
    echo " CINDER 716 / CRYZEX716 — INSTALLATEURS"
    echo "============================================================"
    echo ""
    echo "  0) Cinder 716"
    echo "  1) Cryzex716"
    echo "  5) Mettre a jour"
    echo "  6) Desinstaller"
    echo "  q) Quitter"
    echo ""
}

main_menu() {
    while true; do
        show_menu
        printf "Choix [0/1/5/6/q]: "
        read -r choice
        case "$choice" in
            0) install_cinder716 ;;
            1) install_cryzex716 ;;
            5) update_install ;;
            6) uninstall_all ;;
            q|Q) echo "Quitter."; return 0 ;;
            *) echo "Choix invalide." ;;
        esac
        echo ""
        printf "Entree pour revenir au menu..."
        read -r _ || true
    done
}

if [ "$1" = "--cinder716" ]; then
    install_cinder716
    exit 0
fi
if [ "$1" = "--cryzex716" ]; then
    install_cryzex716
    exit 0
fi
if [ "$1" = "--uninstall" ]; then
    uninstall_all
    exit 0
fi

main_menu
