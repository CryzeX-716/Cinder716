#!/usr/bin/env python3
# language: Python 3, file: test_environment.py
# Cinder 716 — verification de l'environnement local.
# Aucun appel reseau sortant. Aucune collecte. Aucune transmission.

import importlib
import os
import platform
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append({"name": name, "ok": bool(ok), "detail": str(detail)})
    mark = "OK  " if ok else "FAIL"
    line = f"[{mark}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)


def check_python():
    v = sys.version_info
    ok = (v.major, v.minor) >= (3, 8)
    check("python_version", ok, f"{v.major}.{v.minor}.{v.micro}")


def check_executable():
    check("python_executable", True, sys.executable)


def check_venv():
    in_venv = (hasattr(sys, "real_prefix")
               or getattr(sys, "base_prefix", sys.prefix) != sys.prefix)
    check("in_venv", in_venv,
          "venv actif" if in_venv else "hors venv — source venv/bin/activate")


def check_platform():
    check("platform", True, platform.platform())
    check("system", True, platform.system())
    check("release", True, platform.release())
    check("machine", True, platform.machine())


def check_distro():
    if platform.system() != "Linux":
        check("distro", True, "non-Linux, ignore")
        return
    name = "unknown"
    try:
        with open("/etc/os-release", "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("PRETTY_NAME="):
                    name = line.split("=", 1)[1].strip().strip('"')
                    break
    except Exception:
        pass
    check("distro", name != "unknown", name)


def check_module(name, import_name=None, required=True):
    import_name = import_name or name
    try:
        mod = importlib.import_module(import_name)
        version = getattr(mod, "__version__", "n/a")
        check(f"module_{name}", True, f"{version}")
        return True
    except Exception as e:
        check(f"module_{name}", not required, f"{type(e).__name__}: {e}")
        return False


def check_tools():
    for tool in ("git", "python3", "pip"):
        path = shutil.which(tool)
        check(f"tool_{tool}", path is not None, path or "absent")


def check_files():
    required = ["Cinder716.py", "requirements.txt", "setup.sh"]
    for name in required:
        p = HERE / name
        check(f"file_{name}", p.exists(), str(p) if p.exists() else "absent")
    optional = ["README.md", ".gitignore", "LICENSE", "update.sh", "cinder.ico"]
    for name in optional:
        p = HERE / name
        check(f"file_{name}", True,
              "present" if p.exists() else "absent (optionnel)")


def check_git():
    git_dir = HERE / ".git"
    check("git_repo", git_dir.exists(),
          "depot git" if git_dir.exists() else "pas un depot git")


def check_local_resolution():
    try:
        hostname = platform.node()
        try:
            socket.gethostbyname(hostname)
            check("local_hostname_resolution", True, "resolvable")
        except Exception:
            check("local_hostname_resolution", True, "non resolvable (normal)")
    except Exception as e:
        check("local_hostname_resolution", True, f"ignore: {type(e).__name__}")


def check_display():
    if platform.system() == "Linux":
        display = os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")
        check("display", display is not None,
              display if display else "pas de DISPLAY (GUI indisponible)")
    else:
        check("display", True, "n/a")


def check_permissions():
    script = HERE / "Cinder716.py"
    if not script.exists():
        check("cinder716_executable", False, "script absent")
        return
    if os.name == "nt":
        check("cinder716_executable", True, "Windows")
        return
    mode = script.stat().st_mode
    check("cinder716_executable", bool(mode & 0o111),
          "executable" if (mode & 0o111) else "chmod +x Cinder716.py")


def main():
    print("=" * 60)
    print(" CINDER 716 — TEST ENVIRONNEMENT")
    print("=" * 60)
    print("")

    check_python()
    check_executable()
    check_venv()
    check_platform()
    check_distro()
    check_module("aiohttp")
    check_module("tkinter", "tkinter", required=False)
    check_tools()
    check_files()
    check_git()
    check_local_resolution()
    check_display()
    check_permissions()

    print("")
    print("=" * 60)
    failed = [r for r in RESULTS if not r["ok"]]
    if failed:
        print(f" RESULTAT: {len(failed)} echec(s) sur {len(RESULTS)}")
        for r in failed:
            print(f"   - {r['name']}: {r['detail']}")
        sys.exit(1)
    else:
        print(f" RESULTAT: OK ({len(RESULTS)} verifications)")
        sys.exit(0)


if __name__ == "__main__":
    main()
