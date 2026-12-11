"""Lee los subtitulos automaticos de un borrador de CapCut y los deja como palabras con tiempo
(mismo formato que recepcion/palabras.json de WhisperX). Uso: python capcut_palabras.py <carpeta-borrador> [salida.json]"""
import json, sys, os, ast
def palabras(borrador):
    d = json.load(open(os.path.join(borrador, "draft_content.json"), encoding="utf-8"))
    mats = {m["id"]: m for m in d["materials"]["texts"] if m.get("type") == "subtitle"}
    out = []
    for tr in d["tracks"]:
        for s in tr.get("segments", []):
            m = mats.get(s.get("material_id"))
            if not m: continue
            ini = s["target_timerange"]["start"] / 1e6          # inicio del subtitulo en el video (s)
            w = m.get("words") or {}
            if isinstance(w, str): w = ast.literal_eval(w)
            for t, a, b in zip(w.get("text", []), w.get("start_time", []), w.get("end_time", [])):
                if t.strip():
                    out.append({"w": t.strip(), "a": round(ini + a / 1000, 3), "b": round(ini + b / 1000, 3), "s": 1.0})
    return sorted(out, key=lambda x: x["a"])
if __name__ == "__main__":
    W = palabras(sys.argv[1])
    if len(sys.argv) > 2: json.dump(W, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
    print(len(W), "palabras"); print(" ".join(x["w"] for x in W))
