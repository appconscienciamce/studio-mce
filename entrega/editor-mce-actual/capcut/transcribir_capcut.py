"""TRANSCRIPCION RAPIDA CON CAPCUT (2026-12-11).

Arma un borrador de CapCut con el video, abre CapCut, toca Subtitulos > Generar solo, guarda,
cierra y deja las palabras con tiempo en el mismo formato que recepcion/palabras.json (WhisperX).

Uso (en la compu del cliente, Windows, CapCut instalado):
    python transcribir_capcut.py <video> <salida_palabras.json>
Sale con codigo 0 si salio bien; con otro codigo si fallo (el editor pasa a WhisperX).
Mientras corre, la persona no tiene que tocar el mouse ni el teclado (~1 min).
"""
import json, os, shutil, subprocess, sys, time, uuid

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
BORRADORES = os.path.join(os.environ.get("LOCALAPPDATA", ""), "CapCut", "User Data", "Projects", "com.lveditor.draft")
CAPCUT = os.path.join(os.environ.get("LOCALAPPDATA", ""), "CapCut", "Apps", "CapCut.exe")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def datos_video(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", video],
                       capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    s = j["streams"][0]
    return int(float(j["format"]["duration"]) * 1e6), s["width"], s["height"]


def crear_borrador(video, nombre):
    """Copia el molde y le pone este video. Devuelve la carpeta del borrador."""
    dst = os.path.join(BORRADORES, nombre)
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(os.path.join(AQUI, "molde"), dst)
    dur, w, h = datos_video(video)
    ruta = os.path.abspath(video).replace("\\", "/")
    p = os.path.join(dst, "draft_content.json")
    d = json.load(open(p, encoding="utf-8"))
    d["id"] = str(uuid.uuid4()).upper()
    d["name"] = nombre
    d["duration"] = dur
    v = d["materials"]["videos"][0]
    v.update(path=ruta, duration=dur, width=w, height=h, material_name=os.path.basename(video))
    for tr in d["tracks"]:
        if tr["type"] == "video":
            seg = tr["segments"][0]
            seg["source_timerange"] = {"start": 0, "duration": dur}
            seg["target_timerange"] = {"start": 0, "duration": dur}
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    pm = os.path.join(dst, "draft_meta_info.json")
    m = json.load(open(pm, encoding="utf-8"))
    ahora = int(time.time() * 1e6)
    m.update(draft_name=nombre, draft_fold_path=dst.replace("\\", "/"), draft_id=str(uuid.uuid4()).upper(),
             draft_root_path=BORRADORES.replace("\\", "/"), tm_duration=dur,
             tm_draft_create=ahora, tm_draft_modified=ahora, draft_cover="")
    json.dump(m, open(pm, "w", encoding="utf-8"), ensure_ascii=False)
    return dst


def cerrar_capcut():
    """Primero cierre normal (CapCut guarda); si no cierra en 8 s, a la fuerza."""
    subprocess.run(["taskkill", "/IM", "CapCut.exe"], capture_output=True)
    for _ in range(16):
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq CapCut.exe"], capture_output=True, text=True, errors="ignore")
        if "capcut.exe" not in (r.stdout or "").lower():
            return
        time.sleep(0.5)
    subprocess.run(["taskkill", "/IM", "CapCut.exe", "/F"], capture_output=True)
    time.sleep(2)


def esperar(nombre, seg, cada=0.5):
    """Busca el boton en pantalla con CapCut al frente (si otra ventana lo tapa, lo trae; nunca toca esa ventana)."""
    from ver_boton import buscar
    from foco import capcut_al_frente
    fin = time.time() + seg
    while time.time() < fin:
        capcut_al_frente(intentos=1)
        r = buscar(nombre)
        if r:
            return r
        time.sleep(cada)
    return None


def robot():
    import pyautogui
    from foco import capcut_al_frente, asegurar, clic, tecla
    pyautogui.FAILSAFE = True          # mover el mouse a una esquina corta el robot
    subprocess.Popen([CAPCUT])
    fin = time.time() + 90
    while time.time() < fin:            # CapCut tarda en mostrar su ventana; a veces antes corre la Prueba del entorno
        if capcut_al_frente(intentos=1):
            c = __import__("ver_boton").buscar("confirmar_entorno.png")
            if c:
                clic(c[0], c[1]); log("prueba del entorno confirmada")
            elif __import__("ver_boton").buscar("proyectos.png"):
                break
        time.sleep(1)
    if not esperar("proyectos.png", 30):
        tecla("esc")                   # cartel de Pro: Esc SOLO con CapCut al frente (tecla() lo verifica)
        if not esperar("proyectos.png", 15):
            raise RuntimeError("no aparecio la pantalla de inicio de CapCut")
    x, y, _ = esperar("proyectos.png", 10)
    clic(x + 38, y + 111)              # el borrador recien creado es el primero de la lista
    log("abriendo el proyecto")
    if not esperar("tab_subtitulos.png", 40):
        tecla("win", "up")             # ventana sin maximizar: se maximiza
        if not esperar("tab_subtitulos.png", 10):
            raise RuntimeError("no se abrio el editor de CapCut")
    x, y, _ = esperar("tab_subtitulos.png", 5)
    clic(x, y)
    g = esperar("generar.png", 15)
    if not g:
        raise RuntimeError("no aparecio el boton Generar")
    t0 = time.time()
    clic(g[0], g[1])
    log("generando subtitulos")
    if not esperar("listo_panel.png", 300, cada=1):
        raise RuntimeError("CapCut no termino de generar los subtitulos")
    log(f"subtitulos listos en {time.time() - t0:.1f} s")
    time.sleep(1)
    tecla("ctrl", "s")
    time.sleep(3)


def main():
    video, salida = sys.argv[1], sys.argv[2]
    from capcut_palabras import palabras
    t = time.time()
    nombre = "Editor " + time.strftime("%Y%m%d-%H%M%S")
    cerrar_capcut()
    carpeta = crear_borrador(video, nombre)
    log("borrador creado:", nombre)
    try:
        robot()
        cerrar_capcut()
        W = palabras(carpeta)
    finally:
        cerrar_capcut()
        shutil.rmtree(carpeta, ignore_errors=True)   # el borrador era solo para transcribir (tambien si fallo)
    if not W:
        raise SystemExit("CapCut no dejo subtitulos en el borrador")
    for w in W:
        w.setdefault("s", 1.0)
    json.dump(W, open(salida, "w", encoding="utf-8"), ensure_ascii=False)
    log(f"{len(W)} palabras en {time.time() - t:.0f} s en total")


if __name__ == "__main__":
    main()
