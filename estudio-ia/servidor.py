"""Estudio de edicion IA - servidor de llaves y skills.

Cada alumno conecta SU Claude con este servidor usando SU llave.
Este servidor solo entrega texto (instrucciones de las skills): no corre IA ni renderiza.
La llave se revisa en CADA pedido, asi que cortar una llave corta el acceso al instante.
"""
import datetime
import json
import os
import pathlib
import secrets

import uvicorn
from mcp.server.mcpserver import Context, MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

BASE = pathlib.Path(os.environ.get("ESTUDIO_BASE", "/opt/estudio-ia"))
LLAVES = BASE / "datos" / "llaves.json"        # quien tiene acceso (lo edita llaves.py)
USO = BASE / "datos" / "uso.jsonl"             # registro de uso por alumno
BANDEJA = BASE / "datos" / "bandeja.jsonl"     # propuestas de mejora de los alumnos
SKILLS = BASE / "skills"                       # SKILL MADRE: solo lectura para el servicio
PLANES = {"basico": ["basico"], "completo": ["basico", "completo"]}
HOST_PUBLICO = os.environ.get("ESTUDIO_HOST", "estudio.TU-DOMINIO.com")


def ahora():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def leer_llaves():
    try:
        return json.loads(LLAVES.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def extraer_llave(headers):
    auth = headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return headers.get("x-llave", "").strip()


def validar(llave):
    """Devuelve (datos_del_alumno, None) o (None, motivo)."""
    if not llave:
        return None, "Falta la llave de acceso."
    for guardada, datos in leer_llaves().items():
        if secrets.compare_digest(guardada, llave):
            if not datos.get("activa", False):
                return None, "Acceso suspendido. Escribile a tu mentor para reactivarlo."
            vence = datos.get("vence")
            if vence and datetime.date.today().isoformat() > vence:
                return None, f"Tu acceso vencio el {vence}. Escribile a tu mentor para renovarlo."
            return datos, None
    return None, "Llave invalida."


def registrar(archivo, fila):
    archivo.parent.mkdir(parents=True, exist_ok=True)
    with archivo.open("a", encoding="utf-8") as f:
        f.write(json.dumps(fila, ensure_ascii=False) + "\n")


def aviso_vencimiento(a):
    if not a.get("vence"):
        return ""
    dias = (datetime.date.fromisoformat(a["vence"]) - datetime.date.today()).days
    if dias <= 7:
        cuando = "HOY" if dias == 0 else f"en {dias} dia(s), el {a['vence']}"
        return (f"\n\nAVISO PARA EL ALUMNO (decirselo al principio de la respuesta): tu acceso al Estudio vence {cuando}. "
                "Para no perderlo, renova tu mentoria con tu mentor.")
    return ""


def alumno_de(ctx: Context):
    datos, motivo = validar(extraer_llave({k.lower(): v for k, v in (ctx.headers or {}).items()}))
    if not datos:
        raise PermissionError(motivo)
    return datos


def skills_del_plan(plan):
    disponibles = {}
    for carpeta in PLANES.get(plan, []):
        for archivo in sorted((SKILLS / carpeta).glob("*.md")):
            primera = archivo.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
            disponibles[archivo.stem] = (archivo, primera, carpeta)
    return disponibles


estudio = MCPServer(
    name="estudio-edicion",
    title="Estudio de edicion de video",
    instructions=(
        "Este es el Estudio de edicion de video de la mentoria. Al empezar una sesion: llama a mi_acceso "
        "(si trae un AVISO, decíselo al alumno) y a cargar_skill('novedades') para contarle lo nuevo en una linea. "
        "ANTES de editar cualquier video, llama a listar_skills y despues a cargar_skill con la skill que corresponde "
        "(si el motor no esta instalado o esta desactualizado: 'instalar-estudio'; para editar: 'edicion-basica'; "
        "para sus colores y nombre: 'mi-marca'), y segui esas instrucciones al pie de la letra. Las instrucciones "
        "cambian y mejoran: cargalas de nuevo en cada sesion, no las copies a archivos. Si el alumno propone una idea "
        "o un estilo nuevo, o algo falla dos veces, usa proponer_mejora."
    ),
)


@estudio.tool()
def mi_acceso(ctx: Context) -> str:
    """Muestra el plan del alumno (basico o completo) y hasta cuando tiene acceso."""
    a = alumno_de(ctx)
    registrar(USO, {"t": ahora(), "alumno": a["alumno"], "accion": "mi_acceso"})
    return json.dumps({"alumno": a["alumno"], "plan": a["plan"], "vence": a.get("vence") or "sin vencimiento",
                       "version_motor": version_motor()},
                      ensure_ascii=False) + aviso_vencimiento(a)


@estudio.tool()
def listar_skills(ctx: Context) -> str:
    """Lista las skills y estilos de edicion disponibles para el plan del alumno."""
    a = alumno_de(ctx)
    registrar(USO, {"t": ahora(), "alumno": a["alumno"], "accion": "listar_skills"})
    lista = [{"skill": n, "que_hace": t, "nivel": c} for n, (_, t, c) in skills_del_plan(a["plan"]).items()]
    return json.dumps({"plan": a["plan"], "skills": lista}, ensure_ascii=False) + aviso_vencimiento(a)


@estudio.tool()
def cargar_skill(nombre: str, ctx: Context) -> str:
    """Devuelve las instrucciones completas de una skill. Seguirlas al pie de la letra."""
    a = alumno_de(ctx)
    disponibles = skills_del_plan(a["plan"])
    if nombre not in disponibles:
        todas = skills_del_plan("completo")
        if nombre in todas:
            return (f"La skill '{nombre}' es del plan completo y tu plan es {a['plan']}. "
                    "Decile al alumno que puede pasarse al plan completo con su mentor.")
        return f"No existe la skill '{nombre}'. Usa listar_skills para ver las disponibles."
    registrar(USO, {"t": ahora(), "alumno": a["alumno"], "accion": "cargar_skill", "skill": nombre})
    return disponibles[nombre][0].read_text(encoding="utf-8")


@estudio.tool()
def proponer_mejora(tipo: str, descripcion: str, ctx: Context, ejemplo: str = "") -> str:
    """Manda una propuesta del alumno a la bandeja del mentor.

    tipo: 'mejora' (algo de una skill que podria andar mejor), 'estilo' (un estilo nuevo, con la
    receta armada) o 'problema' (algo que fallo). descripcion: que propone y por que.
    ejemplo: link a un reel de referencia o la receta del estilo, si hay.
    """
    a = alumno_de(ctx)
    registrar(BANDEJA, {"t": ahora(), "alumno": a["alumno"], "plan": a["plan"], "tipo": tipo,
                        "descripcion": descripcion, "ejemplo": ejemplo, "estado": "pendiente"})
    return "Listo, tu propuesta llego a la bandeja del mentor. Si se aprueba, se suma al estudio para todos."


DESCARGAS = BASE / "descargas"   # estudio-motor.zip + VERSION (los arma armar_paquete.sh)


def version_motor():
    try:
        return (DESCARGAS / "VERSION").read_text().strip()
    except FileNotFoundError:
        return "sin publicar"


@estudio.tool()
def motor_de_edicion(ctx: Context) -> str:
    """Datos para instalar o actualizar el motor de edicion en la PC o VPS del alumno: version vigente y como bajarlo.
    Comparar con el archivo VERSION de la carpeta local del motor; si es distinta, actualizar."""
    a = alumno_de(ctx)
    registrar(USO, {"t": ahora(), "alumno": a["alumno"], "accion": "motor_de_edicion"})
    return json.dumps({
        "version": version_motor(),
        "descarga": f"https://{HOST_PUBLICO}/motor/estudio-motor.zip",
        "como": "GET con el mismo encabezado 'Authorization: Bearer <llave>' que usa esta conexion. "
                "Descomprimir en la carpeta EstudioEdicion del usuario (sin borrar .venv ni proyectos) y seguir la skill instalar-estudio.",
    }, ensure_ascii=False)


@estudio.custom_route("/motor/estudio-motor.zip", methods=["GET"])
async def bajar_motor(request):
    from starlette.responses import FileResponse
    datos, _ = validar(extraer_llave(request.headers))
    registrar(USO, {"t": ahora(), "alumno": datos["alumno"], "accion": "bajo_motor", "version": version_motor()})
    return FileResponse(DESCARGAS / "estudio-motor.zip", filename="estudio-motor.zip")


class RevisarLlave(BaseHTTPMiddleware):
    """Nadie sin llave valida llega ni a ver la lista de herramientas."""

    async def dispatch(self, request, call_next):
        if request.url.path == "/salud":
            return JSONResponse({"ok": True})
        datos, motivo = validar(extraer_llave(request.headers))
        if not datos:
            return JSONResponse({"error": motivo}, status_code=401)
        return await call_next(request)


app = estudio.streamable_http_app(
    stateless_http=True,
    json_response=True,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=[HOST_PUBLICO, "127.0.0.1:8770", "localhost:8770"],
        allowed_origins=[f"https://{HOST_PUBLICO}"],
    ),
)
app.add_middleware(RevisarLlave)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8770, proxy_headers=True, forwarded_allow_ips="127.0.0.1")
