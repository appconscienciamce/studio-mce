"""PEDÍ CAMBIOS CON REVISIÓN (Tu Editor Consciente, 2026-12-20; pedido de MCE el 19/12 llevado a la base).

Antes: lo que la persona escribía o dictaba iba directo a una versión nueva. Ahora hay un paso en el medio: la IA convierte
lo dicho en una LISTA de cambios concretos (borrador), la persona tilda, destilda o corrige cada uno, y recién ahí se aplica
con el POST /cambios de siempre (la versión anterior queda guardada).

Endpoints:  POST /api/trabajos/{tid}/cambios/borrador {pedido}  -> {cambios:[{que, detalle}], no_se_puede:[...], resumen}
            POST /api/trabajos/{tid}/cambios/audio  (cuerpo = audio grabado o de WhatsApp) -> {texto}
"""
import asyncio, os, secrets

from starlette.responses import JSONResponse

S = None                       # el módulo servidor (lo pone servidor.py al importar)
MAX_AUDIO = 25 * 1024 ** 2     # ~10 minutos de nota de voz

# lo que cada estilo puede cambiar (para que la IA no prometa lo que el estilo no hace)
PUEDE = ("título o frase de arriba; palabras resaltadas en los subtítulos; qué imágenes aparecen, cuándo y con qué estilo; "
         "el tono de los textos; la música de fondo solo si la persona ya eligió una. No puede: cortar o mover partes del video "
         "(eso se hace en «Revisá el corte»), cambiar la voz ni agregar cosas que la persona no dijo.")


async def borrador(req):
    t = S.propio(req)
    if not t or t.get("estado") != "listo":
        return JSONResponse({"error": "Este video todavía no está listo."}, 400)
    try:
        pedido = ((await req.json()).get("pedido") or "").strip()[:1200]
    except Exception:
        pedido = ""
    if len(pedido) < 3:
        return JSONResponse({"error": "Escribí o dictá qué querés cambiar."}, 400)
    if not S.formatos_ia:
        return JSONResponse({"error": "La IA no está disponible en este servidor."}, 503)
    d = S.TRAB / t["id"]
    tx = S.transcripcion(d) or S.transcripcion(S.TRAB / (t.get("origen") or t["id"]))
    sis = ("Sos el asistente de edición de Tu Editor Consciente. La persona pide cambios sobre un video ya editado, hablando "
           "como le hablaría a su editor. Convertís lo que dijo en una lista corta de cambios CONCRETOS y separados, en español "
           "rioplatense con voseo, sin exclamaciones. No inventes pedidos que no hizo. Respondé SOLO un JSON.")
    ped = (f"Estilo del video: {t.get('formato_nombre')}. Título actual: {t.get('titulo') or '(lo eligió la IA)'}.\n"
           + (f"Indicaciones que ya tenía: {t['indicaciones']}\n" if t.get("indicaciones") else "")
           + (f"Lo que dice en el video (resumen): {tx[:2500]}\n" if tx else "")
           + f"Qué se puede cambiar en este estilo: {PUEDE}\n\nLo que pidió la persona: «{pedido}»\n\n"
           'Devolvé {"cambios": [{"que": "Título | Imágenes | Palabras resaltadas | Textos | Música | Otro", '
           '"detalle": "el cambio concreto, en una frase que se pueda aplicar tal cual"}], '
           '"no_se_puede": ["lo que pidió y este estilo no hace, explicado en una frase y dónde se hace"], '
           '"resumen": "lo que entendiste, en una línea"}')
    try:
        r = await asyncio.to_thread(S.formatos_ia.llm, sis, ped, str(d / "registro.txt"), "")
    except Exception:
        return JSONResponse({"error": "No pude entender el pedido ahora. Probá de nuevo en un momento."}, 502)
    cambios = [{"que": str(c.get("que") or "Otro")[:30], "detalle": str(c.get("detalle") or "").strip()[:300]}
               for c in (r.get("cambios") or []) if isinstance(c, dict) and str(c.get("detalle") or "").strip()][:8]
    if not cambios:
        cambios = [{"que": "Otro", "detalle": pedido[:300]}]
    return JSONResponse({"cambios": cambios, "no_se_puede": [str(x)[:240] for x in (r.get("no_se_puede") or [])][:4],
                         "resumen": str(r.get("resumen") or "")[:300]})


async def audio(req):
    """una nota de voz (grabada en la app o un audio de WhatsApp) -> texto, para revisarlo antes de pedir los cambios"""
    t = S.propio(req)
    if not t:
        return JSONResponse({"error": "no"}, 404)
    d = S.TRAB / t["id"]
    f = d / f"_pedido_{secrets.token_hex(3)}.audio"
    n = 0
    with open(f, "wb") as out:
        async for trozo in req.stream():
            n += len(trozo)
            if n > MAX_AUDIO:
                out.close(); f.unlink(missing_ok=True)
                return JSONResponse({"error": "El audio es muy largo (máximo 10 minutos)."}, 413)
            out.write(trozo)
    if n < 2000:
        f.unlink(missing_ok=True)
        return JSONResponse({"error": "El audio llegó vacío."}, 400)
    salida = f.with_suffix(".txt")
    code = f"""
import subprocess, numpy as np
from faster_whisper import WhisperModel
raw = subprocess.run(["ffmpeg","-v","error","-protocol_whitelist", "file", "-i",{str(f)!r},"-ac","1","-ar","16000","-f","s16le","-"], capture_output=True).stdout
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
seg, _ = m.transcribe(np.frombuffer(raw, np.int16).astype(np.float32)/32768, language="es", beam_size=1, vad_filter=True)
open({str(salida)!r}, "w", encoding="utf-8").write(" ".join(s.text.strip() for s in seg).strip())
"""
    try:
        p = await asyncio.to_thread(lambda: __import__("subprocess").run([S.PY, "-c", code], capture_output=True, text=True, timeout=600))
        texto = salida.read_text(encoding="utf-8").strip() if salida.exists() else ""
        if p.returncode and not texto:
            raise RuntimeError(p.stderr[-300:])
    except Exception:
        return JSONResponse({"error": "No pude escuchar el audio. Probá de nuevo o escribilo."}, 502)
    finally:
        f.unlink(missing_ok=True); salida.unlink(missing_ok=True)
    if not texto:
        return JSONResponse({"error": "No se escucha nada en el audio."}, 400)
    return JSONResponse({"texto": texto[:1200]})
