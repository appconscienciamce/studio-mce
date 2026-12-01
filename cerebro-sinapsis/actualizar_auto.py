#!/usr/bin/env python3
"""Actualizador automático del Cerebro SINAPSIS.

Lo corren tres cosas, todas con este mismo archivo:
  - Claude, al abrir cada sesión (hook SessionStart, lo deja puesto instalar.py). Chequea como mucho
    cada 6 horas y, si no hay internet o GitHub no responde, no dice nada y deja trabajar.
  - El servidor del cliente, de noche (cron):  python3 ~/sinapsis/.sinapsis/actualizar_auto.py --ahora
  - El botón "Actualizar ahora" del panel y el comando /actualizar:  ... --ahora

Qué hace: baja la versión nueva del kit base y de los paquetes de su nivel (los que su GitHub
puede ver), y vuelve a correr instalar.py, que NUNCA toca lo del dueño y respalda todo antes.
"""
import os, subprocess, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent            # <cerebro>/.sinapsis
CADA = 6 * 3600
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")


def git(*args, cwd=None, timeout=40):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=ENV, timeout=timeout)


def commit(repo):
    r = git("rev-parse", "HEAD", cwd=repo)
    return r.stdout.strip() if r.returncode == 0 else ""


def traer(repo):
    """git pull de un repo ya clonado. Devuelve True si cambió algo."""
    antes = commit(repo)
    r = git("pull", "--ff-only", "-q", cwd=repo)
    return r.returncode == 0 and commit(repo) != antes


def paquetes(kit):
    f = kit / "paquetes.txt"
    if not f.exists():
        return []
    return [l.strip() for l in f.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")]


def origen_base(kit):
    r = git("remote", "get-url", "origin", cwd=kit)
    url = r.stdout.strip()
    return url.rsplit("/", 1)[0] if r.returncode == 0 and "/" in url else ""


def main():
    ahora = "--ahora" in sys.argv
    marca = AQUI / "ultimo_chequeo.txt"
    if not ahora:
        try:
            if time.time() - float(marca.read_text()) < CADA:
                return 0
        except (OSError, ValueError):
            pass
    try:
        marca.write_text(str(time.time()))
    except OSError:
        pass

    try:
        kit = Path((AQUI / "kit.txt").read_text(encoding="utf-8").strip())
    except OSError:
        if ahora:
            print("No encuentro .sinapsis/kit.txt: corré instalar.py desde la carpeta del kit.")
        return 0
    if not (kit / ".git").exists():
        if ahora:
            print(f"La carpeta del kit ({kit}) no es un clon de GitHub: no se puede actualizar sola.")
        return 0

    try:
        cambio = traer(kit)
        base = origen_base(kit)
        for p in paquetes(kit):
            destino = kit.parent / p
            if destino.exists():
                cambio = traer(destino) or cambio
            elif base:
                r = git("clone", "-q", f"{base}/{p}.git", str(destino), timeout=90)
                cambio = cambio or r.returncode == 0      # sin permiso = no es de su nivel, se saltea
    except (subprocess.TimeoutExpired, OSError):
        if ahora:
            print("GitHub no respondió. Probá de nuevo en un rato; tu cerebro sigue funcionando igual.")
        return 0

    if not cambio:
        if ahora:
            v = (AQUI / "version.txt").read_text(encoding="utf-8").strip() if (AQUI / "version.txt").exists() else "?"
            print(f"Ya tenés la última versión ({v}).")
        return 0

    destino_cerebro = AQUI.parent
    r = subprocess.run([sys.executable, str(kit / "instalar.py"), "--destino", str(destino_cerebro), "--silencioso"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print("SINAPSIS: había una actualización pero no se pudo instalar. Decíselo al dueño y corré /diagnostico.")
        print(r.stdout[-1500:])
        return 0
    if ahora and os.path.exists("/etc/systemd/system/sinapsis-panel.service"):
        subprocess.run(["sudo", "-n", "systemctl", "restart", "sinapsis-panel"], capture_output=True)
    v = (AQUI / "version.txt").read_text(encoding="utf-8").strip()
    nov = AQUI / "novedades.txt"
    print(f"SINAPSIS se actualizó a la versión {v}. Contale al dueño en una o dos líneas, en simple, qué trae:")
    if nov.exists():
        print(nov.read_text(encoding="utf-8").strip()[:1500])
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:                       # nunca frenar la sesión del dueño
        if "--ahora" in sys.argv:
            print(f"No se pudo actualizar: {e}")
        sys.exit(0)
