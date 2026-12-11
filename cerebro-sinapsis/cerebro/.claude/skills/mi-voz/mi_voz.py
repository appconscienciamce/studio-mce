#!/usr/bin/env python3
"""mi_voz.py — TU voz clonada, en TU máquina o TU servidor. Sin ElevenLabs, sin pagar por audio. Parte de SINAPSIS.

Motor: OmniVoice (modelo abierto, k2-fsa). Todo queda en ~/mi-voz (o en $MI_VOZ_HOME).

PASOS
  python3 mi_voz.py instalar                     una sola vez: entorno + modelo (~3 GB). Tarda 10-20 min.
  python3 mi_voz.py clonar --audio grabacion.mp3 [--nombre mi-voz]
        de una grabación tuya con micrófono (2 a 5 min, hablando natural) elige el mejor tramo de ~12 s,
        lo transcribe y guarda tu voz. Se hace una vez por voz.
  python3 mi_voz.py locutar --texto "Hola..." --salida voz.mp3 [--nombre mi-voz]
  python3 mi_voz.py locutar --archivo guion.txt --salida voz.mp3 [--velocidad 1.08] [--pausa 0.25] [--pasos 24]
  python3 mi_voz.py voces                         lista las voces guardadas

REQUISITOS: Python 3.10+, ffmpeg, y 16 GB de memoria (servidor Linux recomendado si la compu es chica).
Sin placa de video tarda ~2-3 min por frase. Usar solo con TU voz o con permiso escrito de su dueño."""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

BASE = Path(os.environ.get("MI_VOZ_HOME", Path.home() / "mi-voz"))
VENV = BASE / "venv"
MODELO = BASE / "modelo" / "omnivoice"
VOCES = BASE / "voces"
PY_VENV = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def ffmpeg_ok():
    if not shutil.which("ffmpeg"):
        sys.exit("Falta ffmpeg. En Ubuntu: sudo apt install -y ffmpeg · en Mac: brew install ffmpeg · en Windows: winget install ffmpeg")


def en_venv():
    """Los pasos que usan el modelo corren dentro del entorno propio de mi-voz."""
    if Path(sys.prefix).resolve() == VENV.resolve():
        return
    if not PY_VENV.exists():
        sys.exit("Primero instalá: python3 mi_voz.py instalar")
    os.execv(str(PY_VENV), [str(PY_VENV), os.path.abspath(__file__)] + sys.argv[1:])


# ---------------- instalar ----------------
def instalar(_):
    ffmpeg_ok()
    BASE.mkdir(parents=True, exist_ok=True); VOCES.mkdir(exist_ok=True)
    if not PY_VENV.exists():
        print("· creando el entorno…", flush=True)
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    pip = [str(PY_VENV), "-m", "pip", "install", "-q"]
    subprocess.run(pip + ["--upgrade", "pip"], check=True)
    gpu = shutil.which("nvidia-smi") is not None
    print(f"· instalando el motor ({'con placa de video' if gpu else 'para procesador'})…", flush=True)
    if gpu:
        subprocess.run(pip + ["torch", "torchaudio"], check=True)
    else:
        subprocess.run(pip + ["torch", "torchaudio", "--index-url", "https://download.pytorch.org/whl/cpu"], check=True)
    subprocess.run(pip + ["omnivoice", "soundfile", "faster-whisper", "huggingface_hub"], check=True)
    if not (MODELO / "model.safetensors").exists():
        print("· bajando el modelo de voz (~3 GB)…", flush=True)
        code = ("from huggingface_hub import snapshot_download as s; "
                f"s('k2-fsa/OmniVoice', local_dir=r'{MODELO}')")
        subprocess.run([str(PY_VENV), "-c", code], check=True)
    print(f"LISTO: mi-voz instalado en {BASE}. Siguiente paso: clonar tu voz con una grabación tuya.")


# ---------------- utilidades de audio ----------------
def a_numpy16k(ruta):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-ar", "16000", "-ac", "1", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768


def cargar_modelo():
    import torch
    from omnivoice import OmniVoice
    dev = "cuda:0" if torch.cuda.is_available() else "cpu"
    if dev == "cpu":
        torch.set_num_threads(max(1, (os.cpu_count() or 2) - 1))
    return OmniVoice.from_pretrained(str(MODELO), device_map=dev,
                                     dtype=torch.float16 if dev != "cpu" else torch.float32)


# ---------------- clonar ----------------
def clonar(a):
    en_venv(); ffmpeg_ok()
    from faster_whisper import WhisperModel
    audio = Path(a.audio)
    if not audio.exists():
        sys.exit(f"No encuentro {audio}")
    print("· escuchando la grabación…", flush=True)
    m = WhisperModel("small", device="cpu", compute_type="int8")
    segs = [s for s in m.transcribe(a_numpy16k(audio), language=a.idioma, vad_filter=True)[0]]
    if not segs:
        sys.exit("No encontré voz en la grabación.")
    total = segs[-1].end
    if total < 20:
        print(f"Aviso: la grabación dura {total:.0f} s. Con 2 a 5 minutos sale mejor.", flush=True)
    # mejor tramo: segmentos seguidos (huecos < 0,7 s) que sumen 10-16 s, con la transcripción más segura
    mejor, puntaje = None, -1e9
    for i in range(len(segs)):
        for j in range(i, len(segs)):
            if j > i and segs[j].start - segs[j - 1].end > 0.7:
                break
            dur = segs[j].end - segs[i].start
            if dur > 16:
                break
            if dur >= 10:
                g = segs[i:j + 1]
                p = sum(s.avg_logprob for s in g) / len(g) - sum(s.no_speech_prob for s in g) / len(g)
                if p > puntaje:
                    mejor, puntaje = (segs[i].start, segs[j].end, " ".join(s.text.strip() for s in g)), p
    if not mejor:   # habla muy cortada: tomar los primeros ~12 s
        g = [s for s in segs if s.end <= segs[0].start + 14] or segs[:1]
        mejor = (g[0].start, g[-1].end, " ".join(s.text.strip() for s in g))
    ini, fin, texto = mejor
    VOCES.mkdir(parents=True, exist_ok=True)
    ref = VOCES / f"{a.nombre}-ref.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, ini - 0.1):.2f}", "-to", f"{fin + 0.15:.2f}",
                    "-i", str(audio), "-ar", "24000", "-ac", "1", str(ref)], check=True)
    (VOCES / f"{a.nombre}-ref.txt").write_text(texto, encoding="utf-8")
    print(f"· tramo elegido: {ini:.1f}-{fin:.1f} s → «{texto}»", flush=True)
    print("· guardando tu voz…", flush=True)
    mod = cargar_modelo()
    mod.create_voice_clone_prompt(ref_audio=str(ref), ref_text=texto).save(str(VOCES / f"{a.nombre}.pt"))
    (VOCES / f"{a.nombre}.json").write_text(json.dumps({"origen": audio.name, "tramo": [ini, fin], "texto": texto,
                                                        "fecha": time.strftime("%Y-%m-%d")}, ensure_ascii=False), encoding="utf-8")
    print(f"LISTO: voz «{a.nombre}» guardada. Probala: python3 mi_voz.py locutar --texto \"Hola, esta es mi voz.\" --salida prueba.mp3")


# ---------------- locutar ----------------
def partes(texto, maximo=220):
    frases = re.split(r"(?<=[.!?…])\s+|\n+", texto.strip())
    out, buf = [], ""
    for f in (x.strip() for x in frases if x.strip()):
        if len(buf) + len(f) + 1 <= maximo:
            buf = (buf + " " + f).strip()
        else:
            if buf: out.append(buf)
            buf = f
    if buf: out.append(buf)
    return out


def locutar(a):
    en_venv(); ffmpeg_ok()
    import numpy as np, soundfile as sf
    from omnivoice.models.omnivoice import VoiceClonePrompt, OmniVoiceGenerationConfig
    pt = VOCES / f"{a.nombre}.pt"
    if not pt.exists():
        sys.exit(f"No hay una voz «{a.nombre}». Primero: python3 mi_voz.py clonar --audio tu-grabacion.mp3")
    texto = a.texto or (Path(a.archivo).read_text(encoding="utf-8") if a.archivo else "")
    if not texto.strip():
        sys.exit("Falta --texto o --archivo")
    mod, voz = cargar_modelo(), VoiceClonePrompt.load(str(pt))
    cfg = OmniVoiceGenerationConfig(num_step=a.pasos)
    pedazos, trozos, t0 = partes(texto), [], time.time()
    for i, p in enumerate(pedazos, 1):
        w = mod.generate(text=p, language=a.idioma_nombre, voice_clone_prompt=voz, speed=a.velocidad, generation_config=cfg)[0]
        trozos += [np.asarray(w, dtype=np.float32), np.zeros(int(24000 * 0.12), dtype=np.float32)]
        print(f"  {i}/{len(pedazos)} ({time.time() - t0:.0f} s)", flush=True)
    crudo = tempfile.mktemp(suffix=".wav"); sf.write(crudo, np.concatenate(trozos), 24000)
    # el modelo deja pausas largas en cada punto/coma: se recortan a --pausa segundos
    filtro = (f"silenceremove=stop_periods=-1:stop_duration={a.pausa}:stop_threshold=-42dB:stop_silence={a.pausa},"
              "loudnorm=I=-16:TP=-1.5:LRA=11")
    Path(a.salida).resolve().parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", crudo, "-af", filtro, "-ar", "44100", "-b:a", "192k", a.salida], check=True)
    os.remove(crudo)
    print(f"LISTO: {a.salida} · {len(pedazos)} frase(s) · {time.time() - t0:.0f} s")


def voces(_):
    vs = sorted(p.stem for p in VOCES.glob("*.pt")) if VOCES.exists() else []
    print("\n".join(vs) if vs else "Todavía no hay voces. Usá: python3 mi_voz.py clonar --audio tu-grabacion.mp3")


def main():
    ap = argparse.ArgumentParser(description="Tu voz clonada (SINAPSIS)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("instalar").set_defaults(f=instalar)
    c = sub.add_parser("clonar"); c.add_argument("--audio", required=True); c.add_argument("--nombre", default="mi-voz")
    c.add_argument("--idioma", default="es"); c.set_defaults(f=clonar)
    l = sub.add_parser("locutar"); l.add_argument("--texto"); l.add_argument("--archivo"); l.add_argument("--salida", required=True)
    l.add_argument("--nombre", default="mi-voz"); l.add_argument("--velocidad", type=float, default=1.08)
    l.add_argument("--pausa", type=float, default=0.25); l.add_argument("--pasos", type=int, default=24)
    l.add_argument("--idioma-nombre", default="Spanish"); l.set_defaults(f=locutar)
    sub.add_parser("voces").set_defaults(f=voces)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
