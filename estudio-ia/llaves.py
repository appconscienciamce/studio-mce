"""Administrar las llaves de los alumnos (solo lo usa el mentor, en el VPS).

  llaves.py nueva  "Nombre Alumno" basico|completo [AAAA-MM-DD]   -> crea llave (vencimiento opcional)
  llaves.py cortar "Nombre Alumno"                                -> corta el acceso al instante
  llaves.py activar "Nombre Alumno"                               -> lo vuelve a habilitar
  llaves.py plan   "Nombre Alumno" basico|completo                -> cambia de plan
  llaves.py vence  "Nombre Alumno" AAAA-MM-DD|nunca               -> cambia el vencimiento
  llaves.py lista                                                 -> quien tiene acceso y cuanto usa
  llaves.py bandeja                                               -> propuestas pendientes
  llaves.py resumen [dias]                                        -> uso por alumno (quien no usa) + bandeja agrupada
  llaves.py kit    "Nombre Alumno" [dominio]                      -> carpeta EstudioEdicion lista para mandarle (zip con su llave)
"""
import collections
import re
import json
import pathlib
import secrets
import sys

BASE = pathlib.Path("/opt/estudio-ia/datos")
LLAVES = BASE / "llaves.json"


def cargar():
    return json.loads(LLAVES.read_text(encoding="utf-8")) if LLAVES.exists() else {}


def guardar(d):
    tmp = LLAVES.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(LLAVES)


def buscar(d, nombre):
    hits = [k for k, v in d.items() if v["alumno"].lower() == nombre.lower()]
    if not hits:
        sys.exit(f"No encontre a '{nombre}'.")
    return hits[0]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd, args, d = sys.argv[1], sys.argv[2:], cargar()
    if cmd == "nueva":
        nombre, plan = args[0], args[1]
        assert plan in ("basico", "completo"), "plan: basico o completo"
        if any(v["alumno"].lower() == nombre.lower() for v in d.values()):
            sys.exit(f"'{nombre}' ya tiene llave.")
        llave = "est_" + secrets.token_urlsafe(24)
        d[llave] = {"alumno": nombre, "plan": plan, "activa": True,
                    "vence": args[2] if len(args) > 2 else None}
        guardar(d)
        print(f"Llave de {nombre} ({plan}):\n{llave}")
    elif cmd in ("cortar", "activar"):
        k = buscar(d, args[0])
        d[k]["activa"] = cmd == "activar"
        guardar(d)
        print(f"{d[k]['alumno']}: {'ACTIVO' if d[k]['activa'] else 'CORTADO'}")
    elif cmd == "plan":
        k = buscar(d, args[0]); d[k]["plan"] = args[1]; guardar(d)
        print(f"{d[k]['alumno']}: plan {args[1]}")
    elif cmd == "vence":
        k = buscar(d, args[0]); d[k]["vence"] = None if args[1] == "nunca" else args[1]; guardar(d)
        print(f"{d[k]['alumno']}: vence {args[1]}")
    elif cmd == "lista":
        uso = collections.Counter()
        if (BASE / "uso.jsonl").exists():
            for linea in (BASE / "uso.jsonl").read_text(encoding="utf-8").splitlines():
                f = json.loads(linea)
                if f.get("accion") == "cargar_skill":
                    uso[f["alumno"]] += 1
        for v in d.values():
            estado = "activo " if v["activa"] else "CORTADO"
            print(f"{estado}  {v['alumno']:<25} {v['plan']:<9} vence {v['vence'] or 'nunca':<11} skills cargadas: {uso[v['alumno']]}")
    elif cmd == "kit":
        import zipfile
        k = buscar(d, args[0]); v = d[k]
        host = args[1] if len(args) > 1 else "estudio.TU-DOMINIO.com"
        mcp = {"mcpServers": {"estudio": {"type": "http", "url": f"https://{host}/mcp",
                                          "headers": {"Authorization": f"Bearer {k}"}}}}
        guia = (f"# Estudio de edicion de video\n\nEsta carpeta es el Estudio de edicion de {v['alumno']}.\n\n"
                "Al empezar CUALQUIER conversacion aca:\n"
                "1. Usa las herramientas del servidor `estudio` (mi_acceso, cargar_skill('novedades'), listar_skills).\n"
                "2. Si el motor no esta instalado en esta carpeta (no existe `VERSION`), carga la skill `instalar-estudio` y seguila.\n"
                "3. Para editar un video, carga `edicion-basica` (y despues la completa que corresponda).\n\n"
                "Habla en espanol, simple y sin tecnicismos: el alumno no es programador.\n"
                "Nunca muestres ni copies la llave de `.mcp.json`. Nunca copies las skills a archivos.\n")
        sal = BASE / "kits"; sal.mkdir(exist_ok=True)
        z = sal / f"EstudioEdicion-{re.sub(r'[^A-Za-z0-9]+', '-', v['alumno']).strip('-')}.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
            f.writestr("EstudioEdicion/.mcp.json", json.dumps(mcp, indent=2))
            f.writestr("EstudioEdicion/CLAUDE.md", guia)
            f.writestr("EstudioEdicion/LEEME.txt", "Abri esta carpeta con Claude (pestana Code) y escribi: hola\n"
                                                   "Cuando te pregunte si confias en el servidor 'estudio', decile que si.\n")
        print(f"kit de {v['alumno']}: {z}")
    elif cmd == "resumen":
        import datetime
        dias = int(args[0]) if args else 7
        desde = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=dias)).isoformat()
        filas = [json.loads(l) for l in (BASE / "uso.jsonl").read_text(encoding="utf-8").splitlines()] if (BASE / "uso.jsonl").exists() else []
        ultimo, sesiones = {}, collections.Counter()
        for f in filas:
            ultimo[f["alumno"]] = max(ultimo.get(f["alumno"], ""), f["t"])
            if f["t"] >= desde and f.get("accion") == "cargar_skill" and f.get("skill", "").startswith("edicion"):
                sesiones[f["alumno"]] += 1
        print(f"== USO (ultimos {dias} dias) ==")
        for v in sorted(d.values(), key=lambda x: -sesiones[x["alumno"]]):
            u = ultimo.get(v["alumno"], "nunca")[:10]
            alerta = "  <- SIN USO: escribile" if v["activa"] and sesiones[v["alumno"]] == 0 else ""
            print(f"  {v['alumno']:<25} ediciones: {sesiones[v['alumno']]:<3} ultimo uso: {u}{'' if v['activa'] else '  (CORTADO)'}{alerta}")
        p = BASE / "bandeja.jsonl"
        pend = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []
        pend = [f for f in pend if f["estado"] == "pendiente"]
        print(f"\n== BANDEJA: {len(pend)} pendientes ==")
        for tipo in ("problema", "mejora", "estilo"):
            grupo = [f for f in pend if f["tipo"] == tipo]
            if grupo:
                print(f"  {tipo.upper()} ({len(grupo)})")
                for f in grupo:
                    print(f"    [{f['t'][:10]}] {f['alumno']}: {f['descripcion'][:160]}")
    elif cmd == "bandeja":
        p = BASE / "bandeja.jsonl"
        filas = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []
        for f in filas:
            if f["estado"] == "pendiente":
                print(f"[{f['t'][:10]}] {f['alumno']} · {f['tipo']}: {f['descripcion']}  {f['ejemplo']}")
        if not filas:
            print("Bandeja vacia.")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
