#!/usr/bin/env python3
"""piloto.py — motor del piloto de anuncios de SINAPSIS (código propio, solo biblioteca estándar).

Lee las reglas del dueño (anuncios/reglas/<nombre>.md), mira los números en Meta y decide:
  - PAUSAR lo que no trae el evento (si las reglas dicen pausar_solo: si, lo hace; si no, lo propone).
  - PROPONER ESCALAR lo que funciona. Subir presupuesto NUNCA lo hace solo: queda como propuesta
    hasta que el dueño la aprueba (botón del panel, Telegram o `aprobar`).
  - FRENAR si se pasa el techo diario o el costo por venta de la semana.

USO (desde la carpeta del cerebro, ej. ~/sinapsis):
  python3 piloto.py conectar                      # guarda token, cuenta, página y píxel (se piden por pantalla)
  python3 piloto.py reglas                        # muestra las reglas leídas y las cuentas que salen de ellas
  python3 piloto.py revisar [--nombre X]          # SIMULACRO: dice qué haría, no toca nada
  python3 piloto.py revisar --aplicar             # pausa lo que corresponde (si pausar_solo: si) y deja propuestas
  python3 piloto.py cargar <carpeta> [--nombre X]          # SIMULACRO de la carga (botón "Anunciar")
  python3 piloto.py cargar <carpeta> --aplicar [--prender]  # sube y arma conjunto + anuncio por archivo
  python3 piloto.py deshacer <archivo> --aplicar            # borra de Meta lo que cargó el piloto
  python3 piloto.py propuestas                    # lista lo que espera tu sí
  python3 piloto.py aprobar <n> | rechazar <n>    # ejecuta o descarta una propuesta
  python3 piloto.py venta <nombre> <monto> [nota] # anota una venta cerrada fuera de la web (llamada, chat)
  python3 piloto.py cuentas                       # cuentas, píxeles, páginas e Instagram que ve tu token
  python3 piloto.py asignar <nombre> --cuenta act_.. --pixel .. --pagina .. [--instagram ..]

Archivos (todos dentro del cerebro del dueño, nunca los pisa una actualización):
  anuncios/reglas/*.md       reglas (las arma /configurar-anuncios)
  anuncios/ventas.md         ventas anotadas a mano
  anuncios/propuestas.json   lo que espera aprobación
  anuncios/registro.md       todo lo que hizo el piloto, con fecha
  .sinapsis/meta.json        conexión con Meta (permiso 600, nunca se imprime)
  .sinapsis/meta-activos.json  cuentas, páginas y píxeles que ve tu token (lo arma `cuentas`)

Varias cuentas: un solo token alcanza. `cuentas` lista todo lo que ve y `asignar <producto>` le fija a cada
producto su cuenta, página, píxel e Instagram (quedan escritos en sus reglas: cuenta:, pagina:, pixel:, instagram:).

Cuidado con Meta: espacia las llamadas, lee el uso que informa Meta en cada respuesta y, si Meta frena
(códigos de límite), se detiene y no reintenta hasta que pase el tiempo indicado.
"""
import argparse, datetime as dt, getpass, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

VERSION_API = os.environ.get("META_API_VERSION", "v26.0")
BASE = Path(os.environ.get("SINAPSIS_CEREBRO", Path.cwd()))
ANUNCIOS = BASE / "anuncios"
CONEXION = BASE / ".sinapsis" / "meta.json"
ACTIVOS = BASE / ".sinapsis" / "meta-activos.json"
FRENO = BASE / ".sinapsis" / "meta-freno.json"
ESPACIO_S = 2.0
CODIGOS_LIMITE = {4, 17, 32, 613, 80000, 80003, 80004, 80014}

# Evento de las reglas -> tipos de acción de Meta, en orden de preferencia (se toma el primero presente,
# no se suman: Meta repite la misma compra con varios nombres).
EVENTOS = {
    "compra": ["offsite_conversion.fb_pixel_purchase", "purchase", "onsite_web_purchase", "omni_purchase"],
    "aplicacion": ["offsite_conversion.fb_pixel_lead", "lead", "onsite_conversion.lead_grouped"],
    "llamada_agendada": ["offsite_conversion.fb_pixel_schedule", "schedule",
                         "offsite_conversion.fb_pixel_lead", "lead"],
    "conversacion": ["onsite_conversion.messaging_conversation_started_7d"],
    "visita": ["landing_page_view"],
    "video_visto": ["video_thruplay_watched_actions"],
}


# ───────────────────────────── conexión con Meta ─────────────────────────────

def conexion():
    try:
        return json.loads(CONEXION.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise SystemExit("Falta conectar Meta: corré  python3 piloto.py conectar")


def conexion_de(r):
    """La conexión para un producto: el token común + la cuenta, página, píxel e Instagram de sus reglas
    (si las reglas no los traen, se usan los de la conexión general)."""
    c = dict(conexion())
    for k in ("cuenta", "pagina", "pixel", "instagram"):
        if r.get(k):
            c[k] = str(r[k]).strip()
    if c.get("cuenta") and not c["cuenta"].startswith("act_"):
        c["cuenta"] = "act_" + c["cuenta"]
    return c


def descubrir():
    """Todo lo que ve el token: cuentas publicitarias (con sus píxeles) y páginas (con su Instagram).
    Solo lectura. Lo guarda en .sinapsis/meta-activos.json para que el panel no le pregunte a Meta cada vez."""
    cuentas = []
    for a in graph("GET", "me/adaccounts", {"fields": "name,account_status,currency", "limit": 200}).get("data", []):
        try:
            px = graph("GET", f"{a['id']}/adspixels", {"fields": "name,last_fired_time", "limit": 50}).get("data", [])
        except SystemExit:
            px = []
        cuentas.append({"id": a["id"], "nombre": a.get("name"), "activa": a.get("account_status") == 1,
                        "moneda": a.get("currency"),
                        "pixeles": [{"id": x["id"], "nombre": x.get("name"),
                                     "ultimo": (x.get("last_fired_time") or "")[:10]} for x in px]})
    paginas = []
    for p in graph("GET", "me/accounts", {"fields": "name,instagram_business_account{username}",
                                          "limit": 200}).get("data", []):
        ig = p.get("instagram_business_account") or {}
        paginas.append({"id": p["id"], "nombre": p.get("name"), "instagram": ig.get("id"),
                        "instagram_usuario": ig.get("username")})
    datos = {"fecha": dt.datetime.now().isoformat(timespec="minutes"), "cuentas": cuentas, "paginas": paginas}
    ACTIVOS.parent.mkdir(parents=True, exist_ok=True)
    ACTIVOS.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    return datos


def activos():
    try:
        return json.loads(ACTIVOS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"cuentas": [], "paginas": []}


def asignar(nombre, valores):
    """Escribe cuenta/pagina/pixel/instagram dentro del bloque ```reglas``` del producto (sin tocar el resto)."""
    f = ANUNCIOS / "reglas" / f"{Path(nombre).name}.md"
    if not f.exists():
        raise SystemExit(f"No encuentro las reglas de «{nombre}».")
    texto = f.read_text(encoding="utf-8")
    m = re.search(r"(```reglas\s*\n)(.*?)(```)", texto, re.S)
    if not m:
        raise SystemExit(f"Las reglas de «{nombre}» no tienen el bloque ```reglas```.")
    bloque = m.group(2)
    hechos = []
    for k in ("cuenta", "pagina", "pixel", "instagram"):
        if k not in valores:
            continue
        v = re.sub(r"[^0-9A-Za-z_]", "", str(valores[k] or ""))
        if k == "cuenta" and v and not v.startswith("act_"):
            v = "act_" + v
        linea = f"{k + ':':<21}{v}"
        patron = re.compile(rf"(?m)^{k}:.*$")
        bloque = patron.sub(lambda _m: linea, bloque, count=1) if patron.search(bloque) else bloque.rstrip("\n") + "\n" + linea + "\n"
        hechos.append(f"{k} {v or '(vacío)'}")
    f.write_text(texto[:m.start(2)] + bloque + texto[m.end(2):], encoding="utf-8")
    anotar(f"ASIGNADO {nombre}: " + ", ".join(hechos))


_ultimo = [0.0]


def graph(metodo, ruta, params=None, aplicar=True):
    """Única puerta a Meta. Respeta el freno guardado en disco y el espaciado entre llamadas."""
    try:
        hasta = json.loads(FRENO.read_text())["hasta"]
        if time.time() < hasta:
            raise SystemExit(f"Meta pidió esperar: el piloto vuelve a llamar después de "
                             f"{dt.datetime.fromtimestamp(hasta):%H:%M}. No se reintenta antes.")
    except (OSError, ValueError, KeyError):
        pass
    if metodo != "GET" and not aplicar:
        return {"simulacro": True}
    espera = ESPACIO_S - (time.time() - _ultimo[0])
    if espera > 0:
        time.sleep(espera)
    c = conexion()
    p = dict(params or {})
    p["access_token"] = c["token"]
    url = f"https://graph.facebook.com/{VERSION_API}/{ruta.lstrip('/')}"
    datos = None
    if metodo in ("GET", "DELETE"):
        url += "?" + urllib.parse.urlencode(p)
    else:
        datos = urllib.parse.urlencode(p).encode()
    req = urllib.request.Request(url, data=datos, method=metodo)
    _ultimo[0] = time.time()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            _mirar_uso(r.headers)
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        cuerpo = {}
        try:
            cuerpo = json.loads(e.read().decode()).get("error", {})
        except ValueError:
            pass
        _mirar_uso(e.headers)
        if cuerpo.get("code") in CODIGOS_LIMITE or cuerpo.get("error_subcode") in (2446079,):
            _frenar(3600, cuerpo.get("message", "límite de Meta"))
        raise SystemExit(f"Meta respondió error {cuerpo.get('code')}: {cuerpo.get('message', e)}")


def graph_archivo(ruta, campos, nombre_campo, archivo, aplicar=True):
    """POST multipart (subir video o imagen) por la misma puerta y con el mismo freno."""
    if not aplicar:
        return {"simulacro": True}
    try:
        hasta = json.loads(FRENO.read_text())["hasta"]
        if time.time() < hasta:
            raise SystemExit("Meta pidió esperar: no se sube nada hasta que pase el freno.")
    except (OSError, ValueError, KeyError):
        pass
    c = conexion()
    campos = dict(campos, access_token=c["token"])
    limite = "----sinapsis" + str(int(time.time() * 1000))
    partes = []
    for k, v in campos.items():
        partes.append(f'--{limite}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    partes.append(f'--{limite}\r\nContent-Disposition: form-data; name="{nombre_campo}"; '
                  f'filename="{Path(archivo).name}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode())
    partes.append(Path(archivo).read_bytes())
    partes.append(f"\r\n--{limite}--\r\n".encode())
    req = urllib.request.Request(f"https://graph.facebook.com/{VERSION_API}/{ruta}", data=b"".join(partes),
                                 method="POST", headers={"Content-Type": f"multipart/form-data; boundary={limite}"})
    _ultimo[0] = time.time()
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            _mirar_uso(r.headers)
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read().decode()).get("error", {})
        except ValueError:
            err = {}
        if err.get("code") in CODIGOS_LIMITE:
            _frenar(3600, err.get("message", "límite de Meta"))
        raise SystemExit(f"Meta no aceptó el archivo {Path(archivo).name}: {err.get('message', e)}")


def _mirar_uso(headers):
    """Si Meta informa uso alto o tiempo de espera, se frena antes de que bloquee."""
    try:
        uso = json.loads(headers.get("X-Business-Use-Case-Usage") or "{}")
    except ValueError:
        return
    for filas in uso.values():
        for f in filas:
            pct = max(f.get("call_count", 0), f.get("total_cputime", 0), f.get("total_time", 0))
            espera_min = f.get("estimated_time_to_regain_access", 0)
            if espera_min:
                _frenar(espera_min * 60 + 60, "Meta informó tiempo de espera")
            elif pct >= 80:
                _frenar(900, f"uso de la API al {pct}%")


def _frenar(segundos, motivo):
    FRENO.parent.mkdir(parents=True, exist_ok=True)
    FRENO.write_text(json.dumps({"hasta": time.time() + segundos, "motivo": motivo}))
    anotar(f"FRENO de Meta por {segundos // 60} min: {motivo}")


def guardar_conexion(datos):
    """Guarda la conexión (la usan `conectar` y el panel). Conserva lo que ya había si un campo viene vacío."""
    try:
        previo = json.loads(CONEXION.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        previo = {}
    for k, v in datos.items():
        v = (v or "").strip()
        if v:
            previo[k] = v
    if previo.get("cuenta") and not previo["cuenta"].startswith("act_"):
        previo["cuenta"] = "act_" + previo["cuenta"]
    CONEXION.parent.mkdir(parents=True, exist_ok=True)
    CONEXION.write_text(json.dumps(previo), encoding="utf-8")
    try:
        os.chmod(CONEXION, 0o600)
    except OSError:
        pass


def comprobar():
    """Prueba cada dato en Meta y devuelve [(ok, texto)] en simple. No imprime el token."""
    c = conexion()
    res = []

    def probar(etiqueta, ruta, campos, describir):
        try:
            d = graph("GET", ruta, {"fields": campos})
            res.append((True, f"{etiqueta}: {describir(d)}"))
            return d
        except SystemExit as e:
            res.append((False, f"{etiqueta}: no se pudo leer ({str(e)[:140]})"))
            return None

    if not c.get("token"):
        return [(False, "Falta el token.")]
    if not probar("Token", "me", "name", lambda d: f"válido (usuario «{d.get('name')}»)"):
        return res
    try:
        a = descubrir()
        res.append((True, f"Tu token ve {len(a['cuentas'])} cuenta(s) publicitaria(s) y {len(a['paginas'])} página(s)."))
    except SystemExit as e:
        res.append((False, f"No pude listar tus cuentas ({str(e)[:140]})."))
    try:
        reglas = leer_reglas()
    except SystemExit:
        reglas = []
    for r in reglas:
        n = r.get("nombre")
        rc = conexion_de(r)
        if not rc.get("cuenta"):
            res.append((False, f"{n}: falta elegir la cuenta publicitaria."))
            continue
        d = probar(f"{n} · cuenta", rc["cuenta"], "name,account_status,currency,funding_source",
                   lambda d: f"«{d.get('name')}» en {d.get('currency')}")
        if d and d.get("account_status") != 1:
            res.append((False, f"{n}: la cuenta no está activa en Meta."))
        if d and not d.get("funding_source"):
            res.append((False, f"{n}: la cuenta no tiene medio de pago."))
        if rc.get("pixel"):
            probar(f"{n} · píxel", rc["pixel"], "name,last_fired_time",
                   lambda d: f"«{d.get('name')}»" + (f", último evento {d['last_fired_time'][:10]}"
                                                     if d.get("last_fired_time") else ", todavía sin eventos"))
        else:
            res.append((False, f"{n}: falta elegir el píxel."))
        if rc.get("pagina"):
            probar(f"{n} · página", rc["pagina"], "name", lambda d: f"«{d.get('name')}»")
        else:
            res.append((False, f"{n}: falta elegir la página."))
    if reglas or not c.get("cuenta"):
        return res
    cu = probar("Cuenta publicitaria", c.get("cuenta", "act_0"), "name,account_status,currency,funding_source",
                lambda d: f"«{d.get('name')}» en {d.get('currency')}")
    if cu:
        if cu.get("account_status") != 1:
            res.append((False, "La cuenta publicitaria no está activa en Meta (revisá si tiene un bloqueo o deuda)."))
        if not cu.get("funding_source"):
            res.append((False, "La cuenta no tiene medio de pago: los anuncios se crean pero no se muestran."))
    if c.get("pagina"):
        probar("Página", c["pagina"], "name", lambda d: f"«{d.get('name')}»")
    else:
        res.append((False, "Falta el número de la página."))
    if c.get("pixel"):
        probar("Píxel", c["pixel"], "name,last_fired_time",
               lambda d: f"«{d.get('name')}»" + (f", último evento {d['last_fired_time'][:10]}"
                                                 if d.get("last_fired_time") else ", todavía sin eventos"))
    else:
        res.append((False, "Falta el píxel: sin él no se pueden medir compras ni formularios."))
    if c.get("instagram"):
        probar("Instagram", c["instagram"], "username", lambda d: f"@{d.get('username')}")
    return res


def cmd_conectar(_a):
    print("Conexión con Meta (guía: conocimiento/pack-anuncios/04-conectar-meta.md).")
    print("Los datos quedan solo en este equipo. Enter deja el valor que ya estaba.")
    guardar_conexion({
        "token": getpass.getpass("Token del usuario del sistema (no se ve al pegarlo): "),
        "cuenta": input("Cuenta publicitaria: "),
        "pagina": input("Página: "),
        "pixel": input("Píxel: "),
        "instagram": input("Instagram (opcional): "),
        "telegram_token": getpass.getpass("Telegram, token del bot (opcional, no se ve): "),
        "telegram_chat": input("Telegram, número de chat (opcional): "),
    })
    malos = 0
    for ok, texto in comprobar():
        print(("  OK   " if ok else "  FALTA ") + texto)
        malos += not ok
    print("\nListo: conectado." if not malos else "\nRevisá lo marcado con FALTA (la guía tiene la tabla de problemas).")


# ───────────────────────────── reglas ─────────────────────────────

def leer_reglas(nombre=None):
    carpeta = ANUNCIOS / "reglas"
    archivos = sorted(carpeta.glob("*.md")) if carpeta.exists() else []
    if nombre:
        archivos = [f for f in archivos if f.stem == nombre]
    if not archivos:
        raise SystemExit("No hay reglas todavía: corré /configurar-anuncios en Claude.")
    todas = []
    for f in archivos:
        m = re.search(r"```reglas\s*\n(.*?)```", f.read_text(encoding="utf-8"), re.S)
        if not m:
            continue
        r = {}
        for linea in m.group(1).splitlines():
            linea = linea.split("#", 1)[0].strip()
            if ":" not in linea:
                continue
            k, v = (x.strip() for x in linea.split(":", 1))
            v = v.strip('"')
            r[k] = (v if k in TEXTO else _numero(v)) if v else None
        r["_archivo"] = f.name
        todas.append(completar(r))
    return todas


TEXTO = {"cuenta", "pagina", "pixel", "instagram", "nombre", "objetivo", "objetivo_meta", "modelo", "evento", "campana", "tipo", "paises",
         "verificar_evento_antes_de_prender", "pausar_solo", "escalar_solo"}


def _numero(v):
    try:
        return float(v.replace(",", "."))
    except ValueError:
        return v


def completar(r):
    """Cuentas que salen de las reglas. Lo vacío se calcula; nada se inventa sin decirlo."""
    ticket = r.get("ticket_promedio_usd") or r.get("precio_usd") or 0
    com = (r.get("comisiones_pct") or 0) / 100
    cierre = 1.0 if r.get("modelo") == "venta-directa" else (r.get("cierre_pct") or 10) / 100
    margen = r.get("margen_deseado") or 2
    if not r.get("costo_maximo_evento_usd") and ticket and r.get("modelo") != "calentamiento":
        r["costo_maximo_evento_usd"] = round(ticket * (1 - com) * cierre / margen, 2)
        r["_calculado"] = True
    r["_cierre"] = cierre
    r["_costo_venta_freno"] = round(ticket * (r.get("freno_semanal") or 3), 2) if ticket else None
    r["escalar_solo"] = "no"                       # fijo: la plata la aprueba el dueño
    return r


def cmd_reglas(a):
    for r in leer_reglas(a.nombre):
        print(f"\n== {r.get('nombre')} ({r['_archivo']}) · objetivo {r.get('objetivo')} · mide {r.get('evento')}")
        print(f"   campaña {r.get('campana')} · USD {r.get('presupuesto_conjunto_usd')} por conjunto · "
              f"{r.get('conjuntos_nuevos_por_dia')} nuevos por día")
        print(f"   costo máximo por {r.get('evento')}: USD {r.get('costo_maximo_evento_usd')}"
              f"{' (calculado)' if r.get('_calculado') else ''}")
        print(f"   pausa: {r.get('pausar_sin_evento_horas')} h o USD {r.get('pausar_sin_evento_gasto_usd')} sin "
              f"{r.get('evento')} · solo: {r.get('pausar_solo')}")
        print(f"   escala: {r.get('escalar_eventos_minimos')} eventos a ≤ USD {r.get('escalar_costo_hasta_usd')} en "
              f"{r.get('escalar_ventana_dias')} días, +{r.get('escalar_subida_pct')} % con tu OK")
        print(f"   techo diario USD {r.get('techo_diario_usd')} · freno si la venta cuesta > USD {r['_costo_venta_freno']}")


def fecha_meta(t):
    return dt.datetime.strptime(t, "%Y-%m-%dT%H:%M:%S%z")


# ───────────────────────────── números ─────────────────────────────

def contar(fila, evento):
    if evento == "video_visto":
        return sum(float(x.get("value", 0)) for x in fila.get("video_thruplay_watched_actions") or [])
    for tipo in EVENTOS.get(evento, []):
        for x in fila.get("actions") or []:
            if x.get("action_type") == tipo:
                return float(x.get("value", 0))
    return 0.0


def insights(campana, periodo=None, desde=None):
    p = {"level": "adset", "fields": "adset_id,adset_name,spend,actions,video_thruplay_watched_actions",
         "limit": 500}
    if desde:
        p["time_range"] = json.dumps({"since": desde, "until": dt.date.today().isoformat()})
    else:
        p["date_preset"] = periodo
    return {f["adset_id"]: f for f in graph("GET", f"{campana}/insights", p).get("data", [])}


def ventas_anotadas(nombre, dias=7):
    f = ANUNCIOS / "ventas.md"
    if not f.exists():
        return 0, 0.0
    limite = dt.date.today() - dt.timedelta(days=dias)
    n, total = 0, 0.0
    for linea in f.read_text(encoding="utf-8").splitlines():
        m = re.match(r"- (\d{4}-\d{2}-\d{2}) \| ([^|]+) \| ([\d.]+)", linea)
        if m and m.group(2).strip() == nombre and dt.date.fromisoformat(m.group(1)) >= limite:
            n += 1
            total += float(m.group(3))
    return n, total


# ───────────────────────────── decisiones ─────────────────────────────

def decidir(r, conjuntos, total, ventana, semana, hoy_gasto, ahora=None):
    """Devuelve la lista de decisiones. Función pura: se puede probar sin Meta."""
    ahora = ahora or dt.datetime.now(dt.timezone.utc)
    ev = r.get("evento")
    maximo = r.get("costo_maximo_evento_usd")
    dec = []

    techo = r.get("techo_diario_usd")
    if techo and hoy_gasto >= techo:
        dec.append({"tipo": "aviso", "texto": f"Hoy ya se gastaron USD {hoy_gasto:.2f}: llegaste al techo de USD {techo}. "
                    "No entra nada nuevo hasta mañana."})

    gasto7 = sum(float(f.get("spend", 0)) for f in semana.values())
    if r.get("modelo") == "venta-directa":
        ventas7 = sum(contar(f, "compra") for f in semana.values())
    elif r.get("modelo") == "calentamiento":
        ventas7 = None
    else:
        ventas7 = ventas_anotadas(r.get("nombre"))[0]
    freno = r.get("_costo_venta_freno")
    if ventas7 is not None and freno and gasto7 > freno:
        cpv = gasto7 / ventas7 if ventas7 else None
        if cpv is None or cpv > freno:
            dec.append({"tipo": "freno", "texto": (f"En 7 días se gastaron USD {gasto7:.2f} y "
                        + (f"cada venta costó USD {cpv:.2f}" if cpv else "no hubo ventas")
                        + f", más que el freno de USD {freno}. No cargues creativos nuevos hasta revisar oferta y página.")})

    for c in conjuntos:
        if c.get("effective_status") != "ACTIVE":
            continue
        cid = c["id"]
        f_total = total.get(cid, {})
        gasto = float(f_total.get("spend", 0))
        eventos = contar(f_total, ev)
        creado = fecha_meta(c["created_time"])
        horas = (ahora - creado).total_seconds() / 3600
        nombre = c.get("name", cid)
        lim_h, lim_g = r.get("pausar_sin_evento_horas"), r.get("pausar_sin_evento_gasto_usd")

        if eventos == 0 and ((lim_h and horas >= lim_h) or (lim_g and gasto >= lim_g)):
            dec.append({"tipo": "pausar", "conjunto": cid, "nombre": nombre,
                        "texto": f"«{nombre}»: {horas:.0f} h y USD {gasto:.2f} sin {ev}."})
            continue
        veces = r.get("pausar_costo_veces_maximo")
        if eventos and maximo and veces and gasto / eventos > maximo * veces:
            dec.append({"tipo": "pausar", "conjunto": cid, "nombre": nombre,
                        "texto": f"«{nombre}»: cada {ev} cuesta USD {gasto / eventos:.2f}, más de {veces:g} veces "
                                 f"el máximo (USD {maximo})."})
            continue

        f_v = ventana.get(cid, {})
        ev_v, gasto_v = contar(f_v, ev), float(f_v.get("spend", 0))
        minimo, hasta = r.get("escalar_eventos_minimos"), r.get("escalar_costo_hasta_usd") or maximo
        if minimo and ev_v >= minimo and hasta and gasto_v / ev_v <= hasta:
            actual = int(c.get("daily_budget") or 0) / 100
            if actual:
                nuevo = round(actual * (1 + (r.get("escalar_subida_pct") or 20) / 100), 2)
                if techo and nuevo - actual + hoy_gasto > techo:
                    dec.append({"tipo": "aviso", "texto": f"«{nombre}» rinde, pero subirlo pasaría el techo diario."})
                    continue
                dec.append({"tipo": "escalar", "conjunto": cid, "nombre": nombre, "de": actual, "a": nuevo,
                            "texto": f"«{nombre}»: {ev_v:g} {ev} a USD {gasto_v / ev_v:.2f} c/u en "
                                     f"{r.get('escalar_ventana_dias'):g} días. Propuesta: USD {actual:g} → {nuevo:g} por día."})
    return dec


def cmd_revisar(a):
    con = conexion()
    propuestas = cargar_propuestas()
    resumen = []
    for r in leer_reglas(a.nombre):
        camp = r.get("campana")
        if not camp or not re.fullmatch(r"\d{6,}", camp):
            print(f"[{r.get('nombre')}] en 'campana' tiene que ir el NÚMERO de la campaña (lo ves en el "
                  "Administrador de anuncios): se saltea.")
            continue
        conjuntos = graph("GET", f"{camp}/adsets", {"fields": "id,name,effective_status,daily_budget,created_time",
                                                    "limit": 500}).get("data", [])
        total = insights(camp, "maximum")
        dias = int(r.get("escalar_ventana_dias") or 3)
        ventana = insights(camp, desde=(dt.date.today() - dt.timedelta(days=dias - 1)).isoformat())
        semana = insights(camp, "last_7d")
        hoy = sum(float(f.get("spend", 0)) for f in insights(camp, "today").values())
        dec = decidir(r, conjuntos, total, ventana, semana, hoy)
        print(f"\n== {r.get('nombre')} · {len(conjuntos)} conjuntos · gasto de hoy USD {hoy:.2f}")
        if not dec:
            print("   Todo dentro de las reglas: nada que hacer.")
        for d in dec:
            if d["tipo"] == "pausar":
                hacer = a.aplicar and r.get("pausar_solo") == "si"
                if hacer:
                    graph("POST", d["conjunto"], {"status": "PAUSED"})
                    anotar(f"PAUSADO {d['texto']}")
                    aprender(f"NO FUNCIONÓ {d['texto']}")
                    print(f"   PAUSADO   {d['texto']}")
                else:
                    print(f"   {'PROPUESTA' if a.aplicar else 'PAUSARÍA '} {d['texto']}")
                    if a.aplicar:
                        propuestas.append(nueva_propuesta(d, r))
            elif d["tipo"] == "escalar":
                print(f"   {'PROPUESTA' if a.aplicar else 'PROPONDRÍA'} {d['texto']}")
                if a.aplicar and not any(p["conjunto"] == d["conjunto"] and p["estado"] == "espera"
                                         for p in propuestas):
                    propuestas.append(nueva_propuesta(d, r))
                    aprender(f"FUNCIONA {d['texto'].split('. Propuesta')[0]}")
            else:
                print(f"   {d['tipo'].upper():9} {d['texto']}")
                if a.aplicar:
                    anotar(f"{d['tipo'].upper()} {d['texto']}")
            resumen.append(d["texto"])
    if a.aplicar:
        guardar_propuestas(propuestas)
        esperan = [p for p in propuestas if p["estado"] == "espera"]
        if esperan or resumen:
            avisar("Piloto de anuncios\n" + "\n".join(resumen[:12])
                   + (f"\n\n{len(esperan)} propuesta(s) esperan tu sí: piloto.py propuestas" if esperan else ""))
    else:
        print("\n(simulacro: no se tocó nada. Con --aplicar pausa lo que permitiste y deja las propuestas.)")


# ───────────────────────────── carga de creativos (botón "Anunciar") ─────────────────────────────

VIDEOS = {".mp4", ".mov", ".m4v"}
IMAGENES = {".jpg", ".jpeg", ".png"}
# evento -> cómo optimiza el conjunto cuando no hay uno anterior para copiar
OPTIMIZA = {"compra": ("OFFSITE_CONVERSIONS", "PURCHASE"), "aplicacion": ("OFFSITE_CONVERSIONS", "LEAD"),
            "llamada_agendada": ("OFFSITE_CONVERSIONS", "SCHEDULE")}


def molde(camp, r, con):
    """Copia segmentación, optimización, página y textos del último conjunto de la campaña.
    Si la campaña está vacía, lo arma desde las reglas."""
    previos = graph("GET", f"{camp}/adsets", {"fields": "id,created_time,optimization_goal,billing_event,"
                                             "bid_strategy,promoted_object,targeting", "limit": 50}).get("data", [])
    if previos:
        ult = max(previos, key=lambda x: fecha_meta(x["created_time"]))
        m = {k: ult.get(k) for k in ("optimization_goal", "billing_event", "bid_strategy", "promoted_object", "targeting")}
        m["promoted_object"] = {k: v for k, v in (m.get("promoted_object") or {}).items() if k != "smart_pse_enabled"}
        ads = graph("GET", f"{ult['id']}/ads", {"fields": "creative{object_story_spec}", "limit": 1}).get("data", [])
        oss = (ads[0]["creative"].get("object_story_spec") if ads else None) or {}
        datos = oss.get("video_data") or oss.get("link_data") or {}
        cta = datos.get("call_to_action") or {}
        m.update(pagina=oss.get("page_id"), instagram=oss.get("instagram_user_id"), texto=datos.get("message"),
                 titulo=datos.get("title") or datos.get("name"),
                 link=(cta.get("value") or {}).get("link") or datos.get("link"),
                 cta=cta.get("type") or "LEARN_MORE", de="el último conjunto de la campaña")
    else:
        opt = OPTIMIZA.get(r.get("evento"))
        if not opt:
            raise SystemExit(f"La carga automática todavía no arma campañas para el evento «{r.get('evento')}». "
                             "Cargá el primer conjunto a mano y el piloto copia ese molde.")
        if not con.get("pixel"):
            raise SystemExit("Falta el píxel en la conexión (piloto.py conectar).")
        paises = [x.strip() for x in (r.get("paises") or "").split(",") if x.strip()]
        if not paises:
            raise SystemExit("Faltan los países en las reglas.")
        m = {"optimization_goal": opt[0], "billing_event": "IMPRESSIONS", "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
             "promoted_object": {"pixel_id": con["pixel"], "custom_event_type": opt[1]},
             "targeting": {"geo_locations": {"countries": paises}, "age_min": 18,
                           "targeting_automation": {"advantage_audience": 1}},
             "pagina": con.get("pagina"), "instagram": con.get("instagram"), "cta": "LEARN_MORE",
             "de": "las reglas (campaña sin conjuntos)"}
    if r.get("paises"):
        m["targeting"] = dict(m["targeting"],
                              geo_locations={"countries": [x.strip() for x in r["paises"].split(",") if x.strip()]})
    for k_regla, k in (("link_destino", "link"), ("texto_anuncio", "texto"), ("titulo_anuncio", "titulo")):
        if r.get(k_regla):
            m[k] = r[k_regla]
    if not m.get("link"):
        raise SystemExit("Falta el link de destino: agregá  link_destino:  en las reglas.")
    return m


def con_utm(link, contenido):
    u = urllib.parse.urlsplit(link)
    q = [(k, v) for k, v in urllib.parse.parse_qsl(u.query) if k != "utm_content"] + [("utm_content", contenido)]
    return urllib.parse.urlunsplit(u._replace(query=urllib.parse.urlencode(q)))


def cargados():
    try:
        return json.loads((ANUNCIOS / "cargados.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def guardar_cargados(ya):
    ANUNCIOS.mkdir(parents=True, exist_ok=True)
    (ANUNCIOS / "cargados.json").write_text(json.dumps(ya, indent=2, ensure_ascii=False), encoding="utf-8")


def cmd_cargar(a):
    r = leer_reglas(a.nombre)[0]
    con = conexion_de(r)
    if not con.get("cuenta"):
        raise SystemExit(f"Falta elegir la cuenta publicitaria de «{r.get('nombre')}» (panel → Conectar Meta).")
    camp = r.get("campana") or ""
    if not re.fullmatch(r"\d{6,}", camp):
        raise SystemExit("En 'campana' de las reglas tiene que ir el NÚMERO de la campaña.")
    cuenta = con["cuenta"]
    archivos = sorted(f for f in Path(a.carpeta).iterdir() if f.suffix.lower() in VIDEOS | IMAGENES)
    ya = cargados()
    nuevos = [f for f in archivos if f.name not in ya]
    hoy = dt.date.today().isoformat()
    hechos_hoy = sum(1 for v in ya.values() if v.get("fecha", "").startswith(hoy))
    por_dia = int(r.get("conjuntos_nuevos_por_dia") or 5)
    cupo = por_dia - hechos_hoy
    if a.cuantos:
        cupo = min(cupo, a.cuantos)
    if cupo <= 0:
        print(f"Hoy ya entraron {hechos_hoy} conjuntos: es el máximo de tus reglas. El resto entra mañana.")
        return
    tanda, quedan = nuevos[:cupo], nuevos[cupo:]
    if not tanda:
        print("No hay creativos nuevos en esa carpeta (los ya cargados figuran en anuncios/cargados.json).")
        return
    m = molde(camp, r, con)
    estado = "ACTIVE" if a.prender else "PAUSED"
    presupuesto = int(round((r.get("presupuesto_conjunto_usd") or 5) * 100))
    print(f"== {r.get('nombre')}: {len(tanda)} creativo(s) a la campaña {camp} · USD {presupuesto / 100:g} c/u · "
          f"nacen {'PRENDIDOS' if a.prender else 'en PAUSA'} · molde: {m['de']}")
    if a.prender and r.get("verificar_evento_antes_de_prender") == "si":
        print("   Recordá: tus reglas piden ver un evento de prueba en el píxel antes de prender.")
    for f in tanda:
        nombre = f.stem
        print(f"   · {f.name}  ->  {con_utm(m['link'], nombre)[:90]}")
        if not a.aplicar:
            continue
        link = con_utm(m["link"], nombre)
        if f.suffix.lower() in VIDEOS:
            vid = graph_archivo(f"{cuenta}/advideos", {"name": nombre}, "source", f)["id"]
            for _ in range(90):
                st = graph("GET", vid, {"fields": "status"}).get("status", {}).get("video_status")
                if st == "ready":
                    break
                if st == "error":
                    raise SystemExit(f"Meta no pudo procesar el video {f.name}.")
                time.sleep(10)
            miniaturas = graph("GET", f"{vid}/thumbnails", {}).get("data", [])
            portada = next((t for t in miniaturas if t.get("is_preferred")), miniaturas[0] if miniaturas else {})
            datos = {"video_id": vid, "image_url": portada.get("uri"), "message": m.get("texto") or "",
                     "call_to_action": {"type": m["cta"], "value": {"link": link}}}
            if m.get("titulo"):
                datos["title"] = m["titulo"]
            historia = {"page_id": m["pagina"], "video_data": datos}
        else:
            res = graph_archivo(f"{cuenta}/adimages", {}, "filename", f)
            h = next(iter(res["images"].values()))["hash"]
            datos = {"image_hash": h, "link": link, "message": m.get("texto") or "",
                     "call_to_action": {"type": m["cta"], "value": {"link": link}}}
            if m.get("titulo"):
                datos["name"] = m["titulo"]
            historia = {"page_id": m["pagina"], "link_data": datos}
        if m.get("instagram"):
            historia["instagram_user_id"] = m["instagram"]
        item = {"regla": r.get("nombre"), "fecha": dt.datetime.now().isoformat(timespec="minutes"), "estado": estado}
        item["conjunto"] = graph("POST", f"{cuenta}/adsets", {
            "name": nombre, "campaign_id": camp, "daily_budget": presupuesto, "status": estado,
            "optimization_goal": m["optimization_goal"], "billing_event": m["billing_event"],
            "bid_strategy": m["bid_strategy"], "promoted_object": json.dumps(m["promoted_object"]),
            "targeting": json.dumps(m["targeting"])})["id"]
        ya[f.name] = item
        guardar_cargados(ya)                      # si algo falla después, el conjunto queda registrado
        item["creativo"] = graph("POST", f"{cuenta}/adcreatives", {
            "name": nombre, "object_story_spec": json.dumps(historia)})["id"]
        item["anuncio"] = graph("POST", f"{cuenta}/ads", {
            "name": nombre, "adset_id": item["conjunto"], "status": estado,
            "creative": json.dumps({"creative_id": item["creativo"]})})["id"]
        guardar_cargados(ya)
        anotar(f"CARGADO {f.name} -> conjunto {item['conjunto']} ({estado})")
        print(f"     conjunto {item['conjunto']} · anuncio {item['anuncio']} · {estado}")
    if quedan:
        print(f"   Quedan {len(quedan)} para los próximos días (máximo {por_dia} por día).")
    if not a.aplicar:
        print("\n(simulacro: no se subió nada. Con --aplicar se cargan; con --prender además nacen prendidos.)")


def cmd_deshacer(a):
    """Borra de Meta un conjunto cargado por el piloto (y su anuncio). Para pruebas o errores."""
    ya = cargados()
    item = ya.get(a.archivo)
    if not item:
        raise SystemExit("Ese archivo no figura como cargado por el piloto.")
    if not a.aplicar:
        print(f"Borraría el conjunto {item['conjunto']} y su anuncio {item.get('anuncio')}. Con --aplicar lo hace.")
        return
    if item.get("anuncio"):
        graph("DELETE", item["anuncio"])
    graph("DELETE", item["conjunto"])
    del ya[a.archivo]
    guardar_cargados(ya)
    anotar(f"BORRADO {a.archivo} (conjunto {item['conjunto']})")
    print("Borrado de Meta.")


# ───────────────────────────── propuestas ─────────────────────────────

def cargar_propuestas():
    try:
        return json.loads((ANUNCIOS / "propuestas.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def guardar_propuestas(p):
    ANUNCIOS.mkdir(parents=True, exist_ok=True)
    (ANUNCIOS / "propuestas.json").write_text(json.dumps(p, indent=2, ensure_ascii=False), encoding="utf-8")


def nueva_propuesta(d, r):
    return {"n": int(time.time() * 1000) % 100000, "fecha": dt.datetime.now().isoformat(timespec="minutes"),
            "regla": r.get("nombre"), "estado": "espera", **d}


def cmd_propuestas(_a):
    esperan = [p for p in cargar_propuestas() if p["estado"] == "espera"]
    if not esperan:
        print("No hay nada esperando tu sí.")
    for p in esperan:
        print(f"  [{p['n']}] {p['tipo']:8} {p['texto']}")


def cmd_aprobar(a, rechazar=False):
    props = cargar_propuestas()
    p = next((x for x in props if x["n"] == a.n and x["estado"] == "espera"), None)
    if not p:
        raise SystemExit("No encuentro esa propuesta esperando (mirá: piloto.py propuestas).")
    if rechazar:
        p["estado"] = "rechazada"
        anotar(f"RECHAZADA {p['texto']}")
    else:
        if p["tipo"] == "escalar":
            graph("POST", p["conjunto"], {"daily_budget": int(round(p["a"] * 100))})
        elif p["tipo"] == "pausar":
            graph("POST", p["conjunto"], {"status": "PAUSED"})
            aprender(f"NO FUNCIONÓ {p['texto']}")
        p["estado"] = "aprobada"
        anotar(f"APROBADA por el dueño y hecha: {p['texto']}")
    guardar_propuestas(props)
    print(f"Listo: {p['estado']}.")


# ───────────────────────────── registro y avisos ─────────────────────────────

def aprender(texto):
    """Lo que dicen los anuncios vuelve al embudo: la edición y los guiones leen este archivo."""
    f = BASE / "aprendizajes" / "anuncios.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    nuevo = not f.exists()
    with open(f, "a", encoding="utf-8") as h:
        if nuevo:
            h.write("# Qué dicen los anuncios\n\nLo escribe el piloto. El nombre es la pieza de editados/. "
                    "Leelo antes de editar o escribir un guion.\n\n")
        h.write(f"- {dt.date.today()} · {texto}\n")


def anotar(texto):
    ANUNCIOS.mkdir(parents=True, exist_ok=True)
    with open(ANUNCIOS / "registro.md", "a", encoding="utf-8") as f:
        f.write(f"- {dt.datetime.now():%Y-%m-%d %H:%M} · {texto}\n")


def avisar(texto):
    c = conexion()
    tok, chat = c.get("telegram_token"), c.get("telegram_chat")
    if not (tok and chat):
        return
    datos = urllib.parse.urlencode({"chat_id": chat, "text": texto[:3900]}).encode()
    try:
        urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage", data=datos, timeout=20)
    except OSError:
        pass


def cmd_venta(a):
    ANUNCIOS.mkdir(parents=True, exist_ok=True)
    f = ANUNCIOS / "ventas.md"
    nuevo = not f.exists()
    with open(f, "a", encoding="utf-8") as h:
        if nuevo:
            h.write("# Ventas cerradas fuera de la web\n\nfecha | regla | monto USD | nota\n\n")
        h.write(f"- {dt.date.today()} | {a.nombre} | {a.monto} | {' '.join(a.nota)}\n")
    print("Venta anotada: el piloto la usa para calcular el costo real por venta.")


def cmd_cuentas(_a):
    d = descubrir()
    for c in d["cuentas"]:
        print(f"{c['id']}  {c['nombre']}  ({c['moneda']}{'' if c['activa'] else ', NO activa'})")
        for x in c["pixeles"]:
            print(f"     píxel {x['id']}  {x['nombre']}  último evento {x['ultimo'] or '-'}")
    for p in d["paginas"]:
        print(f"página {p['id']}  {p['nombre']}" + (f"  · Instagram @{p['instagram_usuario']} ({p['instagram']})"
                                                     if p.get("instagram") else ""))


def cmd_asignar(a):
    vals = {k: getattr(a, k) for k in ("cuenta", "pagina", "pixel", "instagram") if getattr(a, k) is not None}
    asignar(a.nombre, vals)
    print(f"Listo: «{a.nombre}» queda con " + ", ".join(f"{k} {v}" for k, v in vals.items() if v))


def main():
    ap = argparse.ArgumentParser(description="Piloto de anuncios de SINAPSIS")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("conectar").set_defaults(fn=cmd_conectar)
    sub.add_parser("cuentas").set_defaults(fn=cmd_cuentas)
    s = sub.add_parser("asignar"); s.add_argument("nombre")
    for k in ("cuenta", "pagina", "pixel", "instagram"):
        s.add_argument("--" + k)
    s.set_defaults(fn=cmd_asignar)
    s = sub.add_parser("reglas"); s.add_argument("--nombre"); s.set_defaults(fn=cmd_reglas)
    s = sub.add_parser("revisar"); s.add_argument("--nombre"); s.add_argument("--aplicar", action="store_true")
    s.set_defaults(fn=cmd_revisar)
    s = sub.add_parser("cargar"); s.add_argument("carpeta"); s.add_argument("--nombre")
    s.add_argument("--aplicar", action="store_true"); s.add_argument("--prender", action="store_true")
    s.add_argument("--cuantos", type=int); s.set_defaults(fn=cmd_cargar)
    s = sub.add_parser("deshacer"); s.add_argument("archivo"); s.add_argument("--aplicar", action="store_true")
    s.set_defaults(fn=cmd_deshacer)
    sub.add_parser("propuestas").set_defaults(fn=cmd_propuestas)
    s = sub.add_parser("aprobar"); s.add_argument("n", type=int); s.set_defaults(fn=cmd_aprobar)
    s = sub.add_parser("rechazar"); s.add_argument("n", type=int)
    s.set_defaults(fn=lambda a: cmd_aprobar(a, rechazar=True))
    s = sub.add_parser("venta"); s.add_argument("nombre"); s.add_argument("monto", type=float)
    s.add_argument("nota", nargs="*"); s.set_defaults(fn=cmd_venta)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
