"""MIS FOTOS Y VIDEOS (Tu Editor Consciente, 2026-12-10). Pedido: "tengo fotos y videos del viaje y el editor no los puede usar".

Biblioteca propia de cada persona para el B-roll: sube fotos y videos (separados en álbumes, ej. "Egipto"), el servidor los
achica a un tamaño de trabajo, la IA mira cada uno UNA vez y escribe qué se ve (etiqueta editable), y al editar el planificador
elige de acá qué foto o video va en cada momento en vez de inventar una imagen.

Guardado:  <BASE>/datos/recursos/<huella>/indice.json  +  <rid>.jpg (foto) | <rid>.mp4 (video sin audio)  +  <rid>_mini.jpg
Se importa desde servidor.py (venv de estudio-ia). La normalización de fotos corre con el python de creativos (PIL + HEIC):
    python recursos.py foto <entrada> <salida.jpg> <mini.jpg>
"""
import base64, datetime, json, os, pathlib, queue, re, secrets, shutil, subprocess, sys, threading

FOTOS = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif")
VIDEOS = (".mp4", ".mov", ".m4v", ".webm")
MAX_FOTO = 60 * 1024 ** 2
MAX_VIDEO = 2 * 1024 ** 3
TOPE_ITEMS = 600
TOPE_BYTES = 8 * 1024 ** 3          # lo que ocupa ya achicado, por persona
MAX_SEG_VIDEO = 90                  # de un video se guarda hasta 1,5 min (el B-roll usa 2-4 s)


# ---------- normalización (corre con el python de creativos) ----------
def _foto_main(entrada, salida, mini):
    from PIL import Image, ImageOps
    try:
        import pillow_heif
        pillow_heif.register_heif_opener()
    except Exception:
        pass
    im = ImageOps.exif_transpose(Image.open(entrada)).convert("RGB")
    im.thumbnail((2160, 2160))
    im.save(salida, "JPEG", quality=88)
    im.thumbnail((360, 360))
    im.save(mini, "JPEG", quality=78)
    print(json.dumps({"w": im.width, "h": im.height}))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "foto":
    _foto_main(*sys.argv[2:5])
    sys.exit(0)


# ---------- biblioteca ----------
class Biblioteca:
    def __init__(self, base, py, llm):
        self.raiz = pathlib.Path(base) / "datos" / "recursos"
        self.raiz.mkdir(parents=True, exist_ok=True)
        self.py = py                    # python con PIL + pillow_heif
        self.llm = llm                  # formatos_ia.llm_vision (o None si no hay IA)
        self.cola = queue.Queue()
        self.cand = threading.Lock()
        threading.Thread(target=self._obrero, daemon=True).start()
        self._retomar()

    def _retomar(self):
        """si el servidor se reinició a mitad de camino: vuelve a la fila lo que tenga el original guardado"""
        for d in self.raiz.iterdir():
            if not d.is_dir():
                continue
            for it in self.indice(d.name):
                if it.get("estado") in ("procesando", "etiquetando"):
                    orig = next((d / "_entrada").glob(it["id"] + ".*"), None) if (d / "_entrada").exists() else None
                    if orig:
                        self.cola.put((d.name, it["id"], str(orig)))
                    else:
                        self._cambiar(d.name, it["id"], estado="error", error="se cortó al procesarlo: subilo de nuevo")

    # --- índice ---
    def carpeta(self, h):
        d = self.raiz / h
        d.mkdir(parents=True, exist_ok=True)
        return d

    def indice(self, h):
        f = self.raiz / h / "indice.json"
        try:
            return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
        except Exception:
            return []

    def _guardar(self, h, items):
        f = self.carpeta(h) / "indice.json"
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(f)

    def _cambiar(self, h, rid, **campos):
        with self.cand:
            items = self.indice(h)
            for it in items:
                if it["id"] == rid:
                    it.update(campos)
            self._guardar(h, items)

    def uno(self, h, rid):
        return next((x for x in self.indice(h) if x["id"] == rid), None)

    def ocupado(self, h):
        return sum(int(x.get("bytes") or 0) for x in self.indice(h))

    # --- alta ---
    def nuevo(self, h, nombre, album):
        """reserva un id y devuelve (rid, ruta donde escribir el original, tipo) o un error"""
        ext = os.path.splitext(nombre)[1].lower()
        tipo = "foto" if ext in FOTOS else "video" if ext in VIDEOS else None
        if not tipo:
            return None, None, None, "Subí fotos (.jpg, .png, .heic) o videos (.mp4, .mov)."
        if len(self.indice(h)) >= TOPE_ITEMS:
            return None, None, None, f"Llegaste al máximo de {TOPE_ITEMS} archivos. Borrá algunos para subir más."
        if self.ocupado(h) >= TOPE_BYTES:
            return None, None, None, "Tu biblioteca está llena. Borrá algunos videos para subir más."
        rid = "r" + secrets.token_hex(4)
        d = self.carpeta(h) / "_entrada"
        d.mkdir(exist_ok=True)
        return rid, d / (rid + ext), tipo, None

    def registrar(self, h, rid, nombre, album, tipo, original):
        it = {"id": rid, "tipo": tipo, "nombre": nombre[:120], "album": album, "etiqueta": "", "estado": "procesando",
              "creado": datetime.datetime.now().isoformat(timespec="seconds"), "bytes": 0}
        with self.cand:
            items = self.indice(h)
            items.insert(0, it)
            self._guardar(h, items)
        self.cola.put((h, rid, str(original)))
        return it

    # --- trabajo de fondo: achicar + etiquetar, de a uno ---
    def _obrero(self):
        while True:
            h, rid, original = self.cola.get()
            try:
                self._procesar(h, rid, original)
            except Exception as e:
                self._cambiar(h, rid, estado="error", error=str(e)[-300:])
            finally:
                try:
                    os.remove(original)
                except OSError:
                    pass
                self.cola.task_done()

    def _procesar(self, h, rid, original):
        it = self.uno(h, rid)
        if not it:
            return
        d = self.carpeta(h)
        mini = d / f"{rid}_mini.jpg"
        if it["tipo"] == "foto":
            sal = d / f"{rid}.jpg"
            subprocess.run([self.py, __file__, "foto", original, str(sal), str(mini)], check=True, capture_output=True, timeout=180)
            campos = {"bytes": sal.stat().st_size}
            ver = [str(sal)]
        else:
            sal = d / f"{rid}.mp4"
            dur = _duracion(original)
            recorte = _franjas(original, dur)       # video horizontal guardado en un cuadro vertical: se sacan las franjas
            # el lado corto a 1080 como máximo, 30 fps, sin audio, hasta 90 s
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-protocol_whitelist", "file", "-i", original, "-t", str(MAX_SEG_VIDEO), "-an",
                            "-vf", recorte + "scale='if(lt(iw,ih),min(1080,iw),-2)':'if(lt(iw,ih),-2,min(1080,ih))',fps=30,format=yuv420p",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-movflags", "+faststart", str(sal)],
                           check=True, capture_output=True, timeout=1800)
            dur = _duracion(str(sal)) or min(dur or 0, MAX_SEG_VIDEO)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{min(1.0, dur / 3):.2f}", "-protocol_whitelist", "file", "-i", str(sal), "-frames:v", "1",
                            "-vf", "scale=360:360:force_original_aspect_ratio=decrease", "-q:v", "4", str(mini)],
                           check=True, capture_output=True, timeout=60)
            # 3 cuadros (inicio, medio, final) en una sola tira para que la IA vea el movimiento
            tira = d / f"_{rid}_tira.jpg"
            pts = [max(0.2, dur * p) for p in (0.15, 0.5, 0.85)]
            ins = []
            for p in pts:
                ins += ["-ss", f"{p:.2f}", "-protocol_whitelist", "file", "-i", str(sal)]
            subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex",
                            "".join(f"[{i}:v]scale=-2:420,setsar=1[f{i}];" for i in range(3)) + "[f0][f1][f2]hstack=3",
                            "-frames:v", "1", "-q:v", "4", str(tira)], check=True, capture_output=True, timeout=120)
            campos = {"bytes": sal.stat().st_size, "dur": round(dur, 1)}
            ver = [str(tira)]
        try:
            w, hh = _dims(str(sal))
            campos["orient"] = "vertical" if hh > w * 1.05 else "horizontal" if w > hh * 1.05 else "cuadrada"
        except Exception:
            pass
        self._cambiar(h, rid, estado="etiquetando", **campos)
        etiqueta, fallo = "", {}
        if self.llm:
            for intento in range(2):
                try:
                    etiqueta = self.llm(ver, it["tipo"], it.get("album") or "", it.get("nombre") or "", dueno=h)
                    break
                except Exception as e:
                    fallo = {"error_ia": str(e)[-200:]}
        for x in d.glob(f"_{rid}_*"):
            x.unlink(missing_ok=True)
        # sin descripción la IA no lo puede elegir: queda listo igual y la persona la escribe a mano
        self._cambiar(h, rid, estado="listo", etiqueta=etiqueta[:300], **fallo)

    # --- cambios ---
    def editar(self, h, rid, etiqueta=None, album=None):
        campos = {}
        if etiqueta is not None:
            campos["etiqueta"] = str(etiqueta).strip()[:300]
        if album is not None:
            campos["album"] = limpiar_album(album)
        if campos:
            self._cambiar(h, rid, **campos)
        return self.uno(h, rid)

    def borrar(self, h, rid):
        with self.cand:
            items = [x for x in self.indice(h) if x["id"] != rid]
            self._guardar(h, items)
        for x in self.carpeta(h).glob(f"{rid}*"):
            x.unlink(missing_ok=True)

    def archivo(self, h, rid, mini=False):
        it = self.uno(h, rid)
        if not it:
            return None
        f = self.carpeta(h) / (f"{rid}_mini.jpg" if mini else f"{rid}.{'jpg' if it['tipo'] == 'foto' else 'mp4'}")
        return f if f.exists() else None

    def para_editar(self, h, album, sin_etiqueta=False):
        """lo que le llega al planificador: solo lo listo y etiquetado, del álbum elegido ('*' = todos).
        sin_etiqueta: también lo que no tiene descripción (los estilos que se arman solo con fotos las reparten igual)"""
        out = []
        for it in self.indice(h):
            if it.get("estado") != "listo" or not (it.get("etiqueta") or sin_etiqueta):
                continue
            if album not in ("*", "", None) and (it.get("album") or "") != album:
                continue
            f = self.archivo(h, it["id"])
            if f:
                out.append({"id": it["id"], "tipo": it["tipo"], "etiqueta": it["etiqueta"], "ruta": str(f),
                            "dur": it.get("dur"), "orient": it.get("orient", "")})
        return out[:120]

    def albumes(self, h):
        vistos = []
        for it in self.indice(h):
            a = it.get("album") or ""
            if a and a not in vistos:
                vistos.append(a)
        return vistos


def limpiar_album(a):
    return re.sub(r"\s+", " ", str(a or "")).strip()[:40]


def _duracion(f):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                    capture_output=True, text=True).stdout)
    except Exception:
        return 0.0


def _franjas(f, dur):
    """detecta franjas negras incrustadas (arriba/abajo o a los costados) y devuelve 'crop=...,' o ''"""
    try:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", f"{max(0.0, min(dur * 0.3, dur - 6)):.2f}", "-protocol_whitelist", "file", "-i", f, "-t", "5",
                            "-vf", "cropdetect=limit=24:round=2:reset=0", "-f", "null", "-"], capture_output=True, text=True, timeout=120).stderr
        crops = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", r)
        if not crops:
            return ""
        w, h, x, y = map(int, crops[-1])
        W, H = _dims(f)
        if w * h < W * H * 0.85 and w > 200 and h > 200:     # solo si las franjas son grandes (no un borde fino)
            return f"crop={w}:{h}:{x}:{y},"
    except Exception:
        pass
    return ""


def _dims(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f],
                         capture_output=True, text=True).stdout.strip().split(",")
    return int(out[0]), int(out[1])


def imagen_b64(ruta, lado=768):
    """la foto achicada para mandarla a la IA (barato): jpg en base64"""
    r = subprocess.run(["ffmpeg", "-v", "error", "-protocol_whitelist", "file", "-i", ruta, "-vf", f"scale='min({lado},iw)':-2", "-frames:v", "1",
                        "-f", "image2", "-c:v", "mjpeg", "-q:v", "5", "-"], capture_output=True)
    return base64.b64encode(r.stdout).decode()
