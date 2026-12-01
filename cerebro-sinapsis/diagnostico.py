#!/usr/bin/env python3
"""Diagnóstico del Cerebro SINAPSIS. Correrlo parado en la carpeta del cerebro (o pasarle la ruta)."""
import json, shutil, socket, subprocess, sys
from pathlib import Path

base = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.cwd()
ok = falta = 0


def linea(estado, texto):
    global ok, falta
    print(f"  [{estado}] {texto}")
    if estado == "ok":
        ok += 1
    else:
        falta += 1


print(f"=== Diagnóstico · {base} ===")
linea("ok" if sys.version_info >= (3, 8) else "falla", f"Python {sys.version.split()[0]}")
linea("ok" if shutil.which("git") else "falta", "git instalado")
linea("ok" if (base / "CLAUDE.md").exists() else "falta", "constitución (CLAUDE.md)")
perfil = (base / "CLAUDE.md").read_text(encoding="utf-8") if (base / "CLAUDE.md").exists() else ""
linea("falta" if "pendiente: correr /empezar" in perfil else "ok", "perfil de marca completo (si falta: /empezar)")
for d in ["marca", "ideas", "guiones", "crudos", "editados", "publicaciones", "aprendizajes", "conocimiento"]:
    if not (base / d).is_dir():
        linea("falta", f"carpeta {d}/ (correr el instalador)")
host = None
mcp = base / ".mcp.json"
if mcp.exists():
    try:
        s = json.loads(mcp.read_text(encoding="utf-8"))["mcpServers"]["estudio"]
        host = s["url"].split("//")[1].split("/")[0]
        linea("ok" if s["headers"]["Authorization"].startswith("Bearer est_") else "falla", "llave del Estudio cargada (no se muestra)")
    except Exception:
        linea("falla", ".mcp.json dañado: volver a correr el instalador con --llave")
else:
    linea("falta", "llave del Estudio (.mcp.json)")
if host:
    try:
        socket.create_connection((host, 443), timeout=8).close()
        linea("ok", "conexión con el servidor de SINAPSIS")
    except OSError:
        linea("falla", "no llego al servidor de SINAPSIS (¿internet?)")
kit = base / ".sinapsis" / "kit.txt"
if kit.exists():
    k = Path(kit.read_text(encoding="utf-8").strip())
    linea("ok" if (k / ".git").exists() else "falta", "kit clonado desde GitHub (para /actualizar)")
else:
    linea("falta", "ruta del kit (.sinapsis/kit.txt): correr el instalador")
libre = shutil.disk_usage(base).free / 1e9
linea("ok" if libre >= 6 else "falta", f"espacio libre {libre:.0f} GB (el Estudio necesita ~6 GB)")
print(f"\nResultado: {ok} ok · {falta} para resolver")
sys.exit(0 if falta == 0 else 1)
