#!/usr/bin/env python3
"""Instalador del Cerebro SINAPSIS.

Arma (o actualiza) el cerebro del dueño en ~/sinapsis a partir de la plantilla de este kit.
Idempotente: se puede correr las veces que haga falta.
  - Lo de SINAPSIS (conocimiento/, .claude/commands/, la constitución) se renueva, con respaldo.
  - Lo del dueño (marca/, ideas/, guiones/, aprendizajes/, HOT.md, el bloque Perfil) NUNCA se toca.
  - La llave personal va solo a .mcp.json y nunca se imprime.

Uso:  py -3 instalar.py --llave est_XXXX        (primera vez)
      py -3 instalar.py                          (actualizar)
Opciones: --destino RUTA   --host HOST_DEL_ESTUDIO
"""
import argparse, datetime, filecmp, json, os, re, shutil, subprocess, sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
PLANTILLA = KIT / "cerebro"
HOST_DEF = "estudio.TU-DOMINIO.com"
DE_SINAPSIS = ["conocimiento", ".claude/commands", ".claude/skills"]   # se renuevan (archivo por archivo: no borra skills propias del dueño)
DEL_DUENO = ["marca", "ideas", "guiones", "crudos", "editados", "publicaciones", "aprendizajes"]
SOLO_SI_FALTA = ["HOT.md", ".gitignore"]
INI, FIN = "<!-- PERFIL:INICIO", "<!-- PERFIL:FIN -->"

avisos, errores, hechos = [], [], []


def respaldar(destino, rel, stamp):
    src = destino / rel
    if src.exists():
        dst = destino / ".sinapsis" / "respaldos" / stamp / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def renovar_carpeta(destino, rel, stamp, raiz=None, hacia=None):
    raiz = raiz or PLANTILLA
    origen = raiz / rel
    if not origen.exists():
        return
    n = 0
    for f in origen.rglob("*"):
        if f.is_dir():
            continue
        r = f.relative_to(origen)
        r = Path(hacia or rel) / r
        d = destino / r
        if d.exists() and filecmp.cmp(f, d, shallow=False):
            continue
        respaldar(destino, r, stamp)
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, d)
        n += 1
    hechos.append(f"{hacia or rel}: {n} archivo(s) nuevo(s) o actualizado(s)")


def paquetes_de_nivel(destino, stamp):
    """Paquetes por nivel: repos hermanos del kit que el GitHub del cliente pudo bajar."""
    f = KIT / "paquetes.txt"
    if not f.exists():
        return
    for p in [l.strip() for l in f.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]:
        raiz = KIT.parent / p
        if not raiz.exists():
            continue
        renovar_carpeta(destino, "conocimiento", stamp, raiz=raiz, hacia=f"conocimiento/{p}")
        renovar_carpeta(destino, ".claude/commands", stamp, raiz=raiz)
        renovar_carpeta(destino, "motor", stamp, raiz=raiz, hacia=f".sinapsis/{p}")
        hechos.append(f"paquete {p} al día")


def hook_autoactualizar(destino):
    """Deja puesto el chequeo de versión al abrir Claude, sin pisar otros ajustes del dueño."""
    d = destino / ".claude" / "settings.json"
    try:
        cfg = json.loads(d.read_text(encoding="utf-8")) if d.exists() else {}
    except ValueError:
        avisos.append(".claude/settings.json no se pudo leer: no se puso la actualización automática")
        return
    script = destino / ".sinapsis" / "actualizar_auto.py"
    cmd = f'"{sys.executable}" "{script}"'
    inicio = cfg.setdefault("hooks", {}).setdefault("SessionStart", [])
    inicio[:] = [g for g in inicio if "actualizar_auto.py" not in json.dumps(g)]
    inicio.append({"hooks": [{"type": "command", "command": cmd, "timeout": 120}]})
    d.parent.mkdir(parents=True, exist_ok=True)
    d.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    hechos.append("actualización automática al abrir Claude: activa")


def constitucion(destino, stamp):
    nueva = (PLANTILLA / "CLAUDE.md").read_text(encoding="utf-8")
    d = destino / "CLAUDE.md"
    if not d.exists():
        d.write_text(nueva, encoding="utf-8")
        hechos.append("CLAUDE.md creado")
        return
    vieja = d.read_text(encoding="utf-8")
    m = re.search(re.escape(INI) + r".*?" + re.escape(FIN), vieja, re.S)
    if m:
        nueva = re.sub(re.escape(INI) + r".*?" + re.escape(FIN), lambda _: m.group(0), nueva, flags=re.S)
    else:
        avisos.append("CLAUDE.md no tenía bloque Perfil: se respaldó el anterior; corré /empezar para completarlo")
    if nueva != vieja:
        respaldar(destino, Path("CLAUDE.md"), stamp)
        d.write_text(nueva, encoding="utf-8")
        hechos.append("CLAUDE.md actualizado (tu Perfil quedó igual)")


def llave_mcp(destino, llave, host):
    d = destino / ".mcp.json"
    if llave:
        if not re.fullmatch(r"est_[A-Za-z0-9_\-]{10,}", llave.strip()):
            errores.append("la llave no tiene el formato esperado (empieza con est_). Revisala con SINAPSIS")
            return
        cfg = {"mcpServers": {"estudio": {"type": "http", "url": f"https://{host}/mcp",
                                          "headers": {"Authorization": f"Bearer {llave.strip()}"}}}}
        d.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        try:
            os.chmod(d, 0o600)
        except OSError:
            pass
        hechos.append(".mcp.json con tu llave guardado (no se muestra)")
    elif d.exists():
        hechos.append(".mcp.json ya existía: se dejó igual")
    else:
        errores.append("falta la llave: corré  instalar.py --llave est_...  (te la da SINAPSIS)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llave")
    ap.add_argument("--destino", default=str(Path.home() / "sinapsis"))
    ap.add_argument("--host", default=HOST_DEF)
    ap.add_argument("--silencioso", action="store_true")
    a = ap.parse_args()
    destino = Path(a.destino).expanduser()
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

    if sys.version_info < (3, 8):
        errores.append("hace falta Python 3.8 o más nuevo")
    if not shutil.which("git"):
        avisos.append("no encontré git: /actualizar y /guardar lo necesitan")
    if not PLANTILLA.exists():
        errores.append(f"no encuentro la plantilla en {PLANTILLA}: ¿corriste esto desde la carpeta del kit?")
    if errores:
        return veredicto(destino, a.silencioso)

    destino.mkdir(parents=True, exist_ok=True)
    constitucion(destino, stamp)
    for rel in DE_SINAPSIS:
        renovar_carpeta(destino, rel, stamp)
    paquetes_de_nivel(destino, stamp)
    for rel in DEL_DUENO:
        (destino / rel).mkdir(exist_ok=True)
    for rel in SOLO_SI_FALTA:
        if not (destino / rel).exists():
            shutil.copy2(PLANTILLA / rel, destino / rel)
            hechos.append(f"{rel} creado")
    llave_mcp(destino, a.llave, a.host)

    s = destino / ".sinapsis"
    s.mkdir(exist_ok=True)
    (s / "kit.txt").write_text(str(KIT), encoding="utf-8")
    shutil.copy2(KIT / "diagnostico.py", s / "diagnostico.py")
    shutil.copy2(KIT / "ENTREVISTA-CREADOR.md", s / "ENTREVISTA-CREADOR.md")
    shutil.copy2(KIT / "actualizar_auto.py", s / "actualizar_auto.py")
    if (KIT / "panel").exists():
        (s / "panel").mkdir(exist_ok=True)
        for f in (KIT / "panel").iterdir():
            if f.is_file():
                shutil.copy2(f, s / "panel" / f.name)
        hechos.append("panel al día (.sinapsis/panel)")
    if (KIT / "NOVEDADES.md").exists():
        bloques = (KIT / "NOVEDADES.md").read_text(encoding="utf-8").split(chr(10) + "## ")
        (s / "novedades.txt").write_text(bloques[1] if len(bloques) > 1 else "", encoding="utf-8")
    hook_autoactualizar(destino)
    version = (KIT / "VERSION").read_text(encoding="utf-8").strip() if (KIT / "VERSION").exists() else "?"
    (s / "version.txt").write_text(version, encoding="utf-8")
    hechos.append(f"versión del ecosistema: {version}")

    if shutil.which("git") and not (destino / ".git").exists():
        subprocess.run(["git", "init", "-q", str(destino)], check=False)
        hechos.append("memoria con historial (git) iniciada")
    return veredicto(destino, a.silencioso)


def veredicto(destino, silencioso=False):
    if silencioso and not errores:
        return 0
    print("\n=== Cerebro SINAPSIS · instalación ===")
    for h in hechos:
        print("  ·", h)
    for x in avisos:
        print("  [aviso]", x)
    for x in errores:
        print("  [error]", x)
    if errores:
        print("\nVEREDICTO: [error] — no sigas; resolvé lo de arriba y volvé a correrlo.")
        return 1
    print(f"\nVEREDICTO: [ok{' con avisos' if avisos else ''}] — tu cerebro está en {destino}")
    print("Próximo paso: cerrá este chat, abrí VS Code en esa carpeta y escribí /empezar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
