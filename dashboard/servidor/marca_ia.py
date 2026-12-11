"""SINAPSIS · Tu marca: arma los pedidos a Claude. Desde 2026-12-08 cada alumno usa SU llave de Claude en SU navegador:
el servidor solo arma el pedido ("preparar") y transcribe videos (CPU, sin tokens). Solo el admin puede usar la IA del servidor (ApiMart).
Lo llama el hook /opt/sinapsis/pb_hooks/marca.pb.js. Siempre imprime UNA línea JSON al final.

  python3 marca_ia.py preparar USERID PEDIDO.json  devuelve {sistema, mensajes, json, max_tokens} para que lo ejecute el navegador
  python3 marca_ia.py ia USERID PEDIDO.json        (solo admin) asistente / guion / adn / ideas con la IA del servidor
  python3 marca_ia.py desarmar USERID FICHAID      baja el video, lo transcribe y arma la ficha (en segundo plano)

Topes diarios por alumno (el admin no tiene tope): LIMITES abajo.
"""
import json, os, re, subprocess, sys, tempfile, time, urllib.request, urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
PB = "http://127.0.0.1:8790"
STORAGE = "/opt/sinapsis/pb_data/storage"
MODELO = os.environ.get("MARCA_LLM", "claude-sonnet-5-5")
LIMITES = {"asistente": 60, "guion": 60, "adn": 6, "ideas": 20, "desarmar": 12}
sys.path.insert(0, "/opt/creativos/metodo-6c-scripts")

def env():
    d = {}
    for l in open(os.path.join(AQUI, ".env"), encoding="utf-8"):
        if "=" in l and not l.startswith("#"):
            k, v = l.strip().split("=", 1); d[k] = v
    return d

_TOK = None
def pb(method, path, body=None):
    global _TOK
    if not _TOK:
        e = env()
        _TOK = pb_raw("POST", "/api/collections/_superusers/auth-with-password", {"identity": e["PB_EMAIL"], "password": e["PB_PASS"]})["token"]
    return pb_raw(method, path, body, _TOK)

def pb_raw(method, path, body=None, tok=None):
    r = urllib.request.Request(PB + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                               headers={"Content-Type": "application/json", **({"Authorization": tok} if tok else {})})
    with urllib.request.urlopen(r, timeout=30) as x:
        return json.loads(x.read() or b"{}")

def lista(col, filtro, sort="-updated", n=200):
    q = urllib.parse.urlencode({"filter": filtro, "sort": sort, "perPage": n})
    return pb("GET", f"/api/collections/{col}/records?{q}").get("items", [])

def salir(obj):
    print(json.dumps(obj, ensure_ascii=False)); sys.exit(0)

# ---------------- acceso y topes ----------------
def usuario(uid):
    return pb("GET", f"/api/collections/users/records/{uid}")

def tiene_acceso(u):
    if u.get("es_admin") or (u.get("rango") or 0) >= 2:
        return True
    cursos = u.get("cursos") or []
    if not cursos:
        return False
    hs = lista("cursos", 'tipo = "Herramienta"', "orden", 100)
    return any(c["id"] in cursos and "marca" in (c.get("titulo") or "").lower() for c in hs)

def gastar(u, tipo):
    """Suma 1 al uso del día. Devuelve False si ya llegó al tope."""
    if u.get("es_admin"):
        return True
    dia = time.strftime("%Y-%m-%d")
    f = f'user = "{u["id"]}" && dia = "{dia}" && tipo = "{tipo}"'
    ya = lista("marca_uso", f, "-created", 1)
    if ya:
        if ya[0]["n"] >= LIMITES.get(tipo, 20):
            return False
        pb("PATCH", f"/api/collections/marca_uso/records/{ya[0]['id']}", {"n": ya[0]["n"] + 1})
    else:
        pb("POST", "/api/collections/marca_uso/records", {"user": u["id"], "dia": dia, "tipo": tipo, "n": 1})
    return True

# ---------------- Claude ----------------
def llm(sistema, mensajes, max_tokens=3000, temperatura=0.6, intentos=3):
    """ApiMart a veces devuelve una respuesta vacía: se reintenta solo."""
    ultimo = None
    for i in range(intentos):
        try:
            txt = _llm(sistema, mensajes, max_tokens, temperatura)
            if txt:
                return txt
            ultimo = RuntimeError("la IA devolvió una respuesta vacía")
        except Exception as e:
            ultimo = e
        time.sleep(2 + 3 * i)
    raise ultimo

def llm_json(sistema, mensajes, max_tokens=5000, temperatura=0.4):
    """Pide JSON; si viene roto, primero se lo hace corregir a la IA y, si no, se vuelve a pedir."""
    ultimo = None
    for i in range(2):
        txt = ""
        try:
            txt = llm(sistema, mensajes, max_tokens, temperatura)
            return json_de(txt)
        except (RuntimeError, ValueError) as e:
            ultimo = e
        if txt:
            try:
                arreglado = llm("Corregís JSON. Devolvés SOLO el JSON corregido y válido, sin cambiar el contenido. "
                                "Las comillas dobles dentro de los textos se reemplazan por « ».",
                                [{"role": "user", "content": txt[:20000]}], max_tokens, 0)
                return json_de(arreglado)
            except (RuntimeError, ValueError) as e:
                ultimo = e
    raise ultimo

def _llm(sistema, mensajes, max_tokens, temperatura):
    import apimart
    cuerpo = {"model": MODELO, "max_tokens": max_tokens, "temperature": temperatura, "stream": False,
              "messages": [{"role": "system", "content": sistema}] + mensajes}
    req = urllib.request.Request(apimart.BASE + "/chat/completions", method="POST", data=json.dumps(cuerpo).encode(),
                                 headers={"Authorization": "Bearer " + apimart._clave(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=240) as r:
        crudo = r.read().decode("utf-8", errors="ignore")
    if crudo.lstrip().startswith("data:"):
        txt = ""
        for l in crudo.splitlines():
            l = l.strip()
            if not l.startswith("data:") or l.endswith("[DONE]"):
                continue
            try:
                ch = json.loads(l[5:].strip())["choices"][0]
                txt += (ch.get("delta") or {}).get("content") or (ch.get("message") or {}).get("content") or ""
            except Exception:
                pass
        return txt.strip()
    return json.loads(crudo)["choices"][0]["message"]["content"].strip()

def json_de(txt):
    m = re.search(r"\{.*\}", txt, re.S)
    if not m:
        raise RuntimeError("la IA no devolvió el formato esperado")
    return json.loads(m.group(0), strict=False)

# ---------------- contexto del alumno ----------------
CAMPOS_ADN = [
    ("negocio", "Descripción del negocio"), ("persona", "Persona de marca"), ("avatar", "Avatar del cliente ideal"),
    ("oferta", "Oferta principal"), ("audiencia", "Audiencia objetivo"), ("plataformas", "Estrategia de plataformas"),
    ("mercado", "Estado del mercado"), ("diferenciador", "Diferenciador"), ("creencias", "Creencias del mercado"),
    ("quemados", "Temas quemados"), ("tendencias", "Tendencias actuales"), ("porque", "Por qué te eligen"),
    ("lenguaje", "Lenguaje del nicho"), ("herramientas", "Herramientas del nicho"), ("filtro", "Palabras filtro (a quién NO le habla)"),
    ("mecanismos", "Mecanismo único / nuevos mecanismos"), ("referentes", "Referentes"), ("cta", "Palabras clave y recursos que regala"),
]

def contexto(u, con_piezas=True):
    perfil = u.get("perfil") or {}
    adn = perfil.get("adn") or {}
    partes = [f"NOMBRE: {u.get('name') or ''}"]
    if perfil.get("negocio"):
        partes.append("DATOS DEL ONBOARDING: " + json.dumps(perfil["negocio"], ensure_ascii=False))
    a = "\n".join(f"- {t}: {adn[k]}" for k, t in CAMPOS_ADN if (adn.get(k) or "").strip())
    partes.append("ADN DE MARCA:\n" + (a or "(todavía vacío)"))
    comps = lista("marca_competidores", f'user = "{u["id"]}"', "-updated", 30)
    if comps:
        partes.append("COMPETIDORES:\n" + "\n".join(f"- {c['nombre']} ({c.get('usuario') or ''}): {c.get('nota_marca') or ''} {c.get('nota_contenido') or ''}".strip() for c in comps))
    if con_piezas:
        ps = lista("marca_piezas", f'user = "{u["id"]}"', "-updated", 40)
        if ps:
            def m(p):
                mt = p.get("metricas") or {}
                return f"- [{p.get('estado')}] {p['titulo']} ({p.get('tipo') or ''}, gancho {p.get('gancho') or '-'}) vistas {mt.get('vistas', '-')}, coment. {mt.get('comentarios', '-')}, conversaciones {mt.get('conversaciones', '-')}"
            partes.append("SUS PIEZAS (mesa de trabajo):\n" + "\n".join(m(p) for p in ps))
        fs = [f for f in lista("marca_fichas", f'user = "{u["id"]}" && estado = "lista"', "-updated", 12) if f.get("analisis")]
        if fs:
            partes.append("FICHAS DE COMPETENCIA YA DESARMADAS:\n" + "\n".join(
                f"- {(f['analisis'].get('gancho') or {}).get('texto', '')[:160]} | concepto: {str(f['analisis'].get('concepto_ganador', ''))[:200]} | CTA: {(f['analisis'].get('cta') or {}).get('texto', '')[:100]}" for f in fs))
    return "\n\n".join(partes)

ESTILO = ("Escribí en español claro y cercano, con voseo rioplatense suave, sin jerga técnica innecesaria. "
          "Sé concreto: ejemplos, frases listas para usar, pasos. Nada de promesas de resultados garantizados. "
          "Nunca inventes números del alumno: si no hay datos, decilo y proponé cómo medirlo.")

SIS_ASISTENTE = ("Sos el asistente de contenido de SINAPSIS: un estratega de marca personal y contenido corto (reels, historias, carruseles, YouTube) "
                 "que conoce TODO el ADN de marca del alumno, sus piezas y la competencia que desarmó. " + ESTILO +
                 " Cuando des guiones usá el formato GANCHO / VALOR (pasos) / CTA con 'Comentá PALABRA y te mando ...'.")

ACCIONES_GUION = {
    "hook": "Mejorá SOLO el gancho (primeras 1-2 líneas). Dame 5 ganchos alternativos de tipos distintos (negativo, curiosidad, promesa, transformación, historia), y después el guion completo con el mejor.",
    "conversacional": "Reescribí el guion en tono más conversacional, como si se lo contara a un amigo, manteniendo la estructura.",
    "cta": "Sumá o mejorá el CTA final: 'Comentá PALABRA y te mando RECURSO', con un recurso que tenga sentido con el tema y el ADN.",
    "corto": "Acortá el guion a ~60 segundos de lectura (unas 150 palabras) sin perder el gancho ni el CTA.",
    "retencion": "Reescribí para retener: el gancho promete una secuencia, cada paso deja abierto el siguiente, el último paso abre a algo más grande antes del CTA.",
    "desde_cero": "Escribí el guion completo desde cero con el título/idea de la pieza.",
}

def armar(u, p):
    """Arma el pedido a Claude (sin llamarlo). Devuelve dict o sale con motivo."""
    tipo = p.get("tipo") or "asistente"
    if tipo == "ficha":
        return armar_ficha(u, p)
    if tipo == "adaptacion":
        return armar_adaptacion(u, p)
    if tipo not in LIMITES or tipo == "desarmar":
        salir({"ok": False, "motivo": "Pedido desconocido."})
    ctx = contexto(u, con_piezas=(tipo != "adn"))
    if tipo == "asistente":
        hist = [m for m in (p.get("mensajes") or []) if (m.get("texto") or "").strip()][-16:]
        msgs = [{"role": "user" if m.get("rol") == "yo" else "assistant", "content": m["texto"][:6000]} for m in hist]
        if not msgs or msgs[-1]["role"] != "user":
            salir({"ok": False, "motivo": "Escribí tu pregunta."})
        return {"tipo": tipo, "sistema": SIS_ASISTENTE + "\n\nCONTEXTO DEL ALUMNO:\n" + ctx, "mensajes": msgs, "json": False, "max_tokens": 3000, "temp": 0.6}
    if tipo == "guion":
        acc = ACCIONES_GUION.get(p.get("accion") or "", None)
        libre = (p.get("pedido") or "").strip()[:2000]
        if not acc and not libre:
            salir({"ok": False, "motivo": "Elegí qué hacer con el guion."})
        pedido = (f"PIEZA: {p.get('titulo') or ''} ({p.get('tipo_pieza') or 'Reel'})\nGUION ACTUAL:\n{(p.get('guion') or '(vacío)')[:12000]}\n\n"
                  f"TAREA: {acc or libre}\nDevolvé solo el texto final (sin explicaciones antes ni después), listo para pegar.")
        return {"tipo": tipo, "sistema": SIS_ASISTENTE + "\n\nCONTEXTO DEL ALUMNO:\n" + ctx, "mensajes": [{"role": "user", "content": pedido}], "json": False, "max_tokens": 3000, "temp": 0.6}
    if tipo == "ideas":
        pedido = ("Dame 6 ideas de reels nuevas para esta marca, basadas en su ADN, en lo que mejor le funcionó y en lo replicable de la competencia. "
                  'Devolvé SOLO JSON: {"ideas":[{"titulo":"...","gancho":"tipo de gancho (Negativo|Curiosidad|Promesa|Transformación|Historia|Polémica|Pregunta|Lista)",'
                  '"guion":"GANCHO: ...\\n\\nVALOR:\\n...\\n\\nCTA: Comentá PALABRA y te mando ...","palabra":"PALABRA","por_que":"una línea"}]}')
        return {"tipo": tipo, "sistema": SIS_ASISTENTE + "\n\nCONTEXTO DEL ALUMNO:\n" + ctx, "mensajes": [{"role": "user", "content": pedido}], "json": True, "max_tokens": 5000, "temp": 0.8}
    if tipo == "adn":
        texto = (p.get("texto") or "").strip()[:15000]
        if len(texto) < 40:
            salir({"ok": False, "motivo": "Contame un poco más (al menos un par de oraciones)."})
        claves = ", ".join(f'"{k}"' for k, _ in CAMPOS_ADN)
        guia = "\n".join(f"- {k}: {t}" for k, t in CAMPOS_ADN)
        pedido = (f"Con lo que cuenta el alumno, completá su ADN de marca. Campos:\n{guia}\n\n"
                  "Escribí cada campo en primera persona del alumno, concreto, 1-4 oraciones (listas separadas por comas donde aplique). "
                  "Si algo no se puede deducir, dejalo como cadena vacía (no inventes logros, cifras ni clientes). "
                  f"Devolvé SOLO JSON válido (sin comillas dobles dentro de los textos; para citar usá « ») con estas claves: {claves}.\n\nLO QUE CONTÓ:\n{texto}\n\nLO QUE YA TENÍA:\n{ctx}")
        return {"tipo": tipo, "sistema": "Sos estratega de marca personal. " + ESTILO, "mensajes": [{"role": "user", "content": pedido}], "json": True, "max_tokens": 5000, "temp": 0.4, "claves": [k for k, _ in CAMPOS_ADN]}

def cmd_preparar(uid, ruta):
    u = usuario(uid)
    if not tiene_acceso(u):
        salir({"ok": False, "motivo": "Tu plan todavía no incluye Tu marca."})
    spec = armar(u, json.load(open(ruta, encoding="utf-8")))
    spec.pop("temp", None)
    salir({"ok": True, **spec})

def cmd_ia(uid, ruta):
    """IA del servidor (cuenta de Alex): SOLO para el admin. Los alumnos usan su propia llave desde el navegador."""
    u = usuario(uid)
    if not u.get("es_admin"):
        salir({"ok": False, "llave": True, "motivo": "Conectá tu llave de Claude para usar la IA."})
    spec = armar(u, json.load(open(ruta, encoding="utf-8")))
    tipo = spec["tipo"]
    if not spec["json"]:
        salir({"ok": True, "texto": llm(spec["sistema"], spec["mensajes"], spec["max_tokens"], spec["temp"])})
    r = llm_json(spec["sistema"], spec["mensajes"], spec["max_tokens"], spec["temp"])
    if tipo == "ideas":
        salir({"ok": True, "ideas": r.get("ideas", [])[:8]})
    if tipo == "adn":
        salir({"ok": True, "adn": {k: str(r.get(k) or "") for k, _ in CAMPOS_ADN}})
    salir({"ok": True, "json": r})

# ---------------- desarme de un reel ----------------
SIS_FICHA = ("Sos analista de contenido corto. Desarmás un reel de la competencia para que el alumno replique la ESTRUCTURA (nunca el texto ni la marca ajena) "
             "adaptada a SU ADN de marca. " + ESTILO)

PEDIDO_FICHA = """Datos del reel:
LINK: {link}
MÉTRICAS: vistas {vistas}, likes {likes}, comentarios {comentarios}
DURACIÓN: {dur}
CAPTION / TEXTO QUE PEGÓ EL ALUMNO:
{texto}
TRANSCRIPCIÓN:
{trans}

Devolvé SOLO JSON con esta forma:
{{"tipo_contenido":"Autoridad|Reputación|Conexión|Educativo|Venta|Entretenimiento",
"gancho":{{"tipo":"Negativo|Curiosidad|Promesa|Transformación|Historia|Polémica|Pregunta|Lista","texto":"frase exacta del gancho"}},
"tema":"tema y nicho",
"estructura":["paso 1 ...","paso 2 ..."],
"cta":{{"tipo":"Comentar|Seguir|Guardar|Compartir|Link|DM|Ninguno","texto":"frase del CTA"}},
"promesa":"promesa central en una línea",
"concepto_ganador":"en una línea, el concepto que hace que funcione",
"preguntas":{{"novedoso":"¿es nuevo para el nicho? sí/no + por qué","retiene":"¿invita a ver hasta el final? + por qué","guardable":"¿se guarda o comparte? + por qué","capas":"¿tiene varias capas de valor o un solo pico? + por qué"}},
"potencial_viral":"bajo|medio|alto + una línea",
"por_que_funciona":"2-4 oraciones",
"replicables":["elemento replicable", "..."],
"fortalezas":["..."],
"oportunidades":["qué se podría hacer mejor"],
"estilo_visual":"formato, ritmo, recursos visuales, energía, música (lo que se pueda deducir)",
"molde":"la frase molde del gancho con huecos X / Y"
}}
Sé breve: estructura de 4 a 7 pasos de una línea; cada lista de 3 a 5 ítems cortos. Si la transcripción está vacía, trabajá con el texto que pegó.
IMPORTANTE: JSON válido. Dentro de los textos NO uses comillas dobles: para citar usá « » o comillas simples."""

def ficha_de(u, fid):
    f = pb("GET", f"/api/collections/marca_fichas/records/{fid}")
    if f["user"] != u["id"]:
        salir({"ok": False, "motivo": "Esa ficha no es tuya."})
    return f

def armar_ficha(u, p):
    f = ficha_de(u, str(p.get("ficha") or ""))
    trans = f.get("transcripcion") or ""
    pedido = PEDIDO_FICHA.format(link=f.get("link") or "-", vistas=f.get("vistas") or "-", likes=f.get("likes") or "-",
                                 comentarios=f.get("comentarios") or "-", dur="-",
                                 texto=(f.get("texto") or "-")[:6000], trans=(trans or "-")[:15000])
    return {"tipo": "ficha", "sistema": SIS_FICHA + "\n\nADN DEL ALUMNO:\n" + contexto(u, con_piezas=False), "mensajes": [{"role": "user", "content": pedido}], "json": True, "max_tokens": 6000, "temp": 0.4}

def armar_adaptacion(u, p):
    r = p.get("analisis") or {}
    pedido2 = ("Este es el desarme de un reel de la competencia:\n" + json.dumps(r, ensure_ascii=False)[:8000] +
               "\n\nEscribí la versión del ALUMNO: el MISMO esqueleto (gancho del mismo tipo, misma estructura y mismo tipo de CTA) "
               "pero con su tema, su avatar, su oferta y su lenguaje (ADN abajo). Nada copiado del texto original. "
               'Devolvé SOLO JSON válido: {"titulo":"...","palabra":"PALABRA","guion":"GANCHO: ...\\n\\nVALOR:\\n1) ...\\n\\nCTA: Comentá PALABRA y te mando ..."}')
    return {"tipo": "adaptacion", "sistema": SIS_FICHA + "\n\nADN DEL ALUMNO:\n" + contexto(u, con_piezas=False), "mensajes": [{"role": "user", "content": pedido2}], "json": True, "max_tokens": 3000, "temp": 0.6}

def transcribir(video):
    py = "/opt/creativos/venv/bin/python"
    # el audio se saca con ffmpeg (el av de la venv no acepta los archivos directo) y entra como PCM
    code = ("import sys,json,subprocess,numpy as np\nfrom faster_whisper import WhisperModel\n"
            "raw=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vn','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout\n"
            "a=np.frombuffer(raw,np.int16).astype(np.float32)/32768\n"
            "m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)\n"
            "s,info=m.transcribe(a,vad_filter=True)\n"
            "print(json.dumps({'t':' '.join(x.text.strip() for x in s),'d':round(len(a)/16000)}))")
    out = subprocess.run([py, "-c", code, video], capture_output=True, text=True, timeout=900)
    lineas = out.stdout.strip().splitlines()
    if not lineas:
        raise RuntimeError("no se pudo transcribir el audio: " + out.stderr.strip()[-200:])
    j = json.loads(lineas[-1])
    return j["t"], j["d"]

def cmd_desarmar(uid, fid, solo_transcribir=False):
    u = usuario(uid)
    f = pb("GET", f"/api/collections/marca_fichas/records/{fid}")
    if f["user"] != uid:
        salir({"ok": False})
    def marcar(**k):
        pb("PATCH", f"/api/collections/marca_fichas/records/{fid}", k)
    try:
        trans, dur = f.get("transcripcion") or "", None
        tmp = tempfile.mkdtemp(prefix="ficha_")
        video = None
        if f.get("video"):
            video = os.path.join(STORAGE, f["collectionId"], fid, f["video"])
        elif (f.get("link") or "").startswith("http"):
            yt = "/opt/creativos/radar/venv/bin/yt-dlp"
            cook = "/opt/creativos/radar/cookies-ig.txt"
            args = [yt, "-q", "--no-playlist", "-f", "mp4/best", "--max-filesize", "300M", "-o", os.path.join(tmp, "v.%(ext)s")]
            if os.path.exists(cook):
                args += ["--cookies", cook]
            subprocess.run(args + [f["link"]], capture_output=True, text=True, timeout=300)
            vs = [os.path.join(tmp, x) for x in os.listdir(tmp) if x.startswith("v.")]
            video = vs[0] if vs else None
        if video and not trans:
            trans, dur = transcribir(video)
            if trans:
                marcar(transcripcion=trans)
        if not trans and not (f.get("texto") or "").strip():
            marcar(estado="error", error="No pude bajar el video desde el link (Instagram suele bloquearlo). Subí el archivo del video o pegá el texto del reel y probá de nuevo.")
            return
        if solo_transcribir:
            marcar(estado="transcripta", transcripcion=trans or "", error="")
            return
        pedido = PEDIDO_FICHA.format(link=f.get("link") or "-", vistas=f.get("vistas") or "-", likes=f.get("likes") or "-",
                                     comentarios=f.get("comentarios") or "-", dur=f"{dur} s" if dur else "-",
                                     texto=(f.get("texto") or "-")[:6000], trans=(trans or "-")[:15000])
        r = llm_json(SIS_FICHA + "\n\nADN DEL ALUMNO:\n" + contexto(u, con_piezas=False), [{"role": "user", "content": pedido}], 6000, 0.4)
        pedido2 = ("Este es el desarme de un reel de la competencia:\n" + json.dumps(r, ensure_ascii=False)[:8000] +
                   "\n\nEscribí la versión del ALUMNO: el MISMO esqueleto (gancho del mismo tipo, misma estructura y mismo tipo de CTA) "
                   "pero con su tema, su avatar, su oferta y su lenguaje (ADN abajo). Nada copiado del texto original. "
                   'Devolvé SOLO JSON válido: {"titulo":"...","palabra":"PALABRA","guion":"GANCHO: ...\\n\\nVALOR:\\n1) ...\\n\\nCTA: Comentá PALABRA y te mando ..."}')
        try:
            r["adaptacion"] = llm_json(SIS_FICHA + "\n\nADN DEL ALUMNO:\n" + contexto(u, con_piezas=False), [{"role": "user", "content": pedido2}], 3000, 0.6)
        except Exception as e:
            r["adaptacion"] = {"titulo": "", "palabra": "", "guion": "(No se pudo armar tu versión: " + str(e)[:120] + ". Tocá «Volver a analizar».)"}
        if dur:
            r["duracion"] = dur
        marcar(estado="lista", analisis=r, transcripcion=trans or "", error="")
    except Exception as e:
        marcar(estado="error", error="Se trabó el análisis: " + str(e)[:300])

def cmd_desarmar_inicio(uid, fid, modo="navegador"):
    """Lo llama el hook: valida, gasta 1 del tope, marca 'procesando' y lanza el trabajo en segundo plano."""
    u = usuario(uid)
    if not tiene_acceso(u):
        salir({"ok": False, "motivo": "Tu plan todavía no incluye Tu marca."})
    f = pb("GET", f"/api/collections/marca_fichas/records/{fid}")
    if f["user"] != uid:
        salir({"ok": False, "motivo": "Esa ficha no es tuya."})
    if f.get("estado") == "procesando":
        salir({"ok": True, "ya": True})
    if not gastar(u, "desarmar"):
        salir({"ok": False, "motivo": f"Llegaste al tope de hoy ({LIMITES['desarmar']} desarmes). Mañana se renueva."})
    pb("PATCH", f"/api/collections/marca_fichas/records/{fid}", {"estado": "procesando", "error": ""})
    log = open(os.path.join(AQUI, "desarmes.log"), "a")
    servidor = modo == "servidor" and u.get("es_admin")   # solo el admin puede gastar la IA del servidor
    subprocess.Popen([sys.executable, os.path.abspath(__file__), "desarmar" if servidor else "transcribir", uid, fid], stdout=log, stderr=log,
                     start_new_session=True, cwd=AQUI)
    salir({"ok": True})

if __name__ == "__main__":
    try:
        c = sys.argv[1]
        if c == "ia":
            cmd_ia(sys.argv[2], sys.argv[3])
        elif c == "preparar":
            cmd_preparar(sys.argv[2], sys.argv[3])
        elif c == "desarmar-inicio":
            cmd_desarmar_inicio(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "navegador")
        elif c == "desarmar":
            cmd_desarmar(sys.argv[2], sys.argv[3])
        elif c == "transcribir":
            cmd_desarmar(sys.argv[2], sys.argv[3], solo_transcribir=True)
        else:
            salir({"ok": False, "motivo": "comando desconocido"})
    except SystemExit:
        raise
    except Exception as e:
        salir({"ok": False, "motivo": "Se trabó la IA: " + str(e)[:300]})
