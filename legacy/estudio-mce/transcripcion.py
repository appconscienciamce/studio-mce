"""MODOS DE TRANSCRIPCION del editor (Creador 2026-12-11). Solo en la version instalada en la compu (Windows + CapCut).

  whisperx : lo de siempre (recepcion.py transcribe con WhisperX).
  rapida   : CapCut transcribe (~1 min con el robot de capcut/) y recepcion corre con --rapida (sin Whisper).
  calidad  : WhisperX + CapCut; donde no coinciden, Claude elige la palabra correcta mirando la frase.
Si CapCut falla o no esta, se sigue con WhisperX solo: el video sale igual.
"""
import json, os, re, subprocess, sys, unicodedata
from difflib import SequenceMatcher

AQUI = os.path.dirname(os.path.abspath(__file__))
CAPCUT_EXE = os.path.join(os.environ.get("LOCALAPPDATA", ""), "CapCut", "Apps", "CapCut.exe")
MODOS = ("whisperx", "rapida", "calidad")


def capcut_disponible():
    """CapCut instalado + librerias del robot en este Python."""
    if sys.platform != "win32" or not os.path.exists(CAPCUT_EXE):
        return False
    try:
        import pyautogui, cv2, pywinauto  # noqa: F401
        return True
    except Exception:
        return False


def con_capcut(py, crudo, salida, log):
    """Corre el robot. True si dejo las palabras de CapCut en `salida`."""
    with open(log, "a", encoding="utf-8") as f:
        f.write("\n[capcut] transcribiendo con CapCut (no tocar la compu)\n"); f.flush()
        r = subprocess.run([py, os.path.join(AQUI, "capcut", "transcribir_capcut.py"), str(crudo), str(salida)],
                           stdout=f, stderr=subprocess.STDOUT, timeout=600)
    return r.returncode == 0 and os.path.exists(salida)


def _n(w):
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode())


def diferencias(WX, CC):
    """Tramos donde WhisperX y CapCut no coinciden: [(i1, i2, j1, j2)] en indices de cada lista."""
    a = [_n(x["w"]) for x in WX]; b = [_n(x["w"]) for x in CC]
    sm = SequenceMatcher(None, a, b, autojunk=False)
    return [(i1, i2, j1, j2) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]


def combinar(WX, CC, llm, log):
    """Palabras finales: la base es WhisperX (tiempos de alineacion forzada); en cada desacuerdo Claude elige.
    llm(sistema, pedido, log) -> dict (formatos_ia.llm). Devuelve (palabras, informe)."""
    difs = diferencias(WX, CC)
    if not difs:
        return WX, []
    casos = []
    for k, (i1, i2, j1, j2) in enumerate(difs):
        antes = " ".join(x["w"] for x in WX[max(0, i1 - 8):i1])
        despues = " ".join(x["w"] for x in WX[i2:i2 + 8])
        casos.append({"n": k, "antes": antes, "A": " ".join(x["w"] for x in WX[i1:i2]) or "(nada)",
                      "B": " ".join(x["w"] for x in CC[j1:j2]) or "(nada)", "despues": despues})
    sistema = ("Sos corrector de transcripciones en espanol de videos hablados a camara. Dos transcriptores (A y B) "
               "escucharon el mismo audio y no coinciden en algunos tramos. Para cada tramo elegi lo que la persona "
               "dijo de verdad segun el sentido de la frase: \"A\", \"B\" o, si los dos estan mal y es obvio, "
               "escribi el texto correcto. Las repeticiones y retomas (\"es es\") son reales: si un transcriptor las "
               "escribio y el otro no, suele tener razon el que las escribio. Numeros como palabras (\"un\", no \"1\"). "
               "Respondé SOLO JSON: {\"elecciones\":[{\"n\":0,\"usar\":\"A\"|\"B\"|\"<texto>\"}]}")
    pedido = "Tramos en desacuerdo:\n" + json.dumps(casos, ensure_ascii=False, indent=1)
    try:
        res = llm(sistema, pedido, log, extra="")
        eleg = {int(e["n"]): str(e["usar"]) for e in res.get("elecciones", [])}
    except Exception as e:
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"\n[calidad] Claude no respondio ({e}): queda WhisperX\n")
        return WX, []
    out, informe, pos = [], [], 0
    for k, (i1, i2, j1, j2) in enumerate(difs):
        out.extend(WX[pos:i1]); pos = i2
        u = eleg.get(k, "A")
        if u == "A":
            nuevo = WX[i1:i2]
        elif u == "B":
            nuevo = [dict(x, s=x.get("s", 1.0)) for x in CC[j1:j2]]
        else:                                   # texto propio de Claude: se reparte en el tiempo del tramo
            ws = u.split()
            ref = WX[i1:i2] or CC[j1:j2]
            if not ws or not ref:
                nuevo = WX[i1:i2]
            else:
                a0, b0 = ref[0]["a"], ref[-1]["b"]; paso = (b0 - a0) / len(ws)
                nuevo = [{"w": w, "a": round(a0 + i * paso, 3), "b": round(a0 + (i + 1) * paso, 3), "s": 0.9}
                         for i, w in enumerate(ws)]
        out.extend(nuevo)
        informe.append({"whisperx": casos[k]["A"], "capcut": casos[k]["B"], "queda": " ".join(x["w"] for x in nuevo) or "(nada)"})
    out.extend(WX[pos:])
    out.sort(key=lambda x: x["a"])
    return out, informe


def calidad(carpeta_recepcion, llm, log):
    """Lee palabras.json (WhisperX) y palabras_capcut.json, combina y reescribe palabras.json (guarda el de WhisperX)."""
    pal = os.path.join(carpeta_recepcion, "palabras.json")
    cc = os.path.join(carpeta_recepcion, "palabras_capcut.json")
    WX = json.load(open(pal, encoding="utf-8")); CC = json.load(open(cc, encoding="utf-8"))
    json.dump(WX, open(os.path.join(carpeta_recepcion, "palabras_whisperx.json"), "w", encoding="utf-8"), ensure_ascii=False)
    W, informe = combinar(WX, CC, llm, log)
    json.dump(W, open(pal, "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(informe, open(os.path.join(carpeta_recepcion, "combinacion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return len(informe)
