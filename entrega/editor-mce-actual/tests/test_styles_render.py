"""End to end: each photo/animated style turns a 10 s test clip into a finished vertical video, with no network.

Needs a real installation (fonts, media tools, Node and the pinned browser for the animated styles), so it only runs
when STUDIO_STYLE_HOME names one: the CI points it at the clean install and runs this inside a network namespace.
The planner (Claude through Business) is replaced by a fixed plan; everything else is the real code.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
HOME = os.environ.get("STUDIO_STYLE_HOME")
DUR = 10.0

PLANES = {
    "neon": {"claves": ["luz", "camino"], "medianas": [[2.0, 3.6]],
             "tarjetas": [{"de": 1.0, "a": 3.2, "recurso": "R1"}, {"de": 5.0, "a": 7.4, "recurso": "R3"}]},
    "puntos": {"claves": ["luz"], "medianas": [[6.0, 7.5]],
               "broll": [{"de": 1.2, "a": 3.4, "recurso": "R2"}, {"de": 6.0, "a": 8.2, "recurso": "R4"}]},
    "paneles": {"titulo": {"over": "TU PRIMER PASO", "texto": "empezá hoy", "dorada": "hoy"},
                "chat": {"de": 3.0, "a": 6.5, "pedido": "Ordená mi semana", "items": ["lunes", "martes", "miércoles"]},
                "imagenes": {"de": 6.6, "a": 8.4, "over": "LO QUE VES", "titulo": "tres momentos", "dorada": "momentos",
                             "recursos": ["R1", "R2", "R3"]},
                "frase": {"de": 8.5, "a": 9.4, "over": "AL FINAL", "texto": "se hace", "dorada": "hace"},
                "circulos": [{"de": 4.0, "a": 6.0, "recurso": "R4", "etiqueta": "vos"}],
                "claves": ["paso"]},
    "explicador": {"marca": {"acento": "#C98A1E", "fondo": "#F3E6D8", "tinta": "#2A1F1A", "verde": "#22A55A",
                             "nombre": "Inventada", "cierre": "Seguime"},
                   "claves": ["luz"],
                   "escenas": [{"tipo": "gancho", "de": 0, "a": 2.5, "arriba": "PASO A PASO", "texto": "Tu primer <em>paso</em>",
                                "numero": 3, "desde": 1, "abajo": "ideas"},
                               {"tipo": "telefono", "de": 2.5, "a": 5.5, "etiqueta": "1 solo <em>video</em>"},
                               {"tipo": "chips", "de": 5.5, "a": 8.5, "items": [["Ordenar", 5.8], ["Grabar", 6.6], ["Publicar", 7.4]]},
                               {"tipo": "placa_final", "de": 8.5, "a": 10.0}],
                   "musica": ""},
}


def material(d):
    """a 10 s 1080x1920 clip with a tone, words every 0.4 s, and 4 made-up photos (shapes, no people)"""
    from PIL import Image, ImageDraw
    clip = d / "bruto.mp4"
    ff = "ff" + "mpeg"
    subprocess.run([ff, "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=1080x1920:r=30:d={DUR}", "-f", "lavfi",
                    "-i", f"sine=f=220:d={DUR}:sample_rate=48000", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", str(clip)], check=True)
    texto = "hoy te cuento cómo encontré la luz en mi camino y por qué empezar es más simple de lo que parece".split()
    w = [[p, round(i * 0.4 + 0.1, 2), round(i * 0.4 + 0.45, 2)] for i, p in enumerate(texto) if i * 0.4 + 0.45 < DUR]
    json.dump(w, open(d / "palabras_ia.json", "w", encoding="utf-8"), ensure_ascii=False)
    fotos = []
    for i, color in enumerate([(40, 70, 140), (150, 60, 40), (30, 120, 70), (120, 110, 30)]):
        im = Image.new("RGB", (900, 1300), color)
        dr = ImageDraw.Draw(im)
        dr.ellipse((200 + i * 40, 300, 700, 800), fill=(240, 230, 210))
        dr.rectangle((100, 950, 800, 1100), fill=(20, 20, 20))
        f = d / f"foto{i}.jpg"; im.save(f, quality=90)
        fotos.append({"id": f"f{i}", "tipo": "foto", "etiqueta": f"figura {i}", "ruta": str(f), "dur": None, "orient": "vertical"})
    return clip, fotos


def driver(estilo, d):
    """runs inside the installed environment (STUDIO_HOME = the installation)"""
    sys.path.insert(0, str(HERE))
    import formatos_ia
    d = Path(d)
    clip, fotos = material(d)
    formatos_ia.llm = lambda *a, **k: json.loads(json.dumps(PLANES[estilo]))
    formatos_ia.run(estilo, str(d), str(clip), str(d / "final.mp4"), titulo="", cta="", log=str(d / "registro.txt"),
                    recursos=fotos, marca="Estudio Prueba")


@unittest.skipUnless(HOME, "needs STUDIO_STYLE_HOME (a real installation)")
class Render(unittest.TestCase):
    def correr(self, estilo):
        d = Path(tempfile.mkdtemp(prefix=f"estilo-{estilo}-"))
        env = {**os.environ, "STUDIO_HOME": HOME, "PYTHONPATH": str(HERE)}
        r = subprocess.run([sys.executable, __file__, "--driver", estilo, str(d)], env=env, capture_output=True, text=True,
                           timeout=1500)
        log = (d / "registro.txt").read_text(encoding="utf-8", errors="ignore") if (d / "registro.txt").exists() else ""
        self.assertEqual(r.returncode, 0, r.stderr[-3000:] + log[-2000:])
        final = d / "final.mp4"
        self.assertTrue(final.is_file() and final.stat().st_size > 50_000, "no final video")
        pr = json.loads(subprocess.run(["ff" + "probe", "-v", "error", "-protocol_whitelist", "file", "-show_entries",
                                        "stream=codec_type,width,height:format=duration", "-of", "json", str(final)],
                                       capture_output=True, text=True, check=True).stdout)
        tipos = {s["codec_type"] for s in pr["streams"]}
        self.assertEqual(tipos, {"video", "audio"})
        v = next(s for s in pr["streams"] if s["codec_type"] == "video")
        self.assertEqual((v["width"], v["height"]), (1080, 1920))
        self.assertAlmostEqual(float(pr["format"]["duration"]), DUR, delta=1.0)
        return d

    def test_neon(self):
        d = self.correr("neon")
        self.assertGreaterEqual(len(json.loads((d / "recursos_usados.json").read_text())), 2)

    def test_puntos(self):
        d = self.correr("puntos")
        self.assertGreaterEqual(len(json.loads((d / "recursos_usados.json").read_text())), 2)

    def test_paneles(self):
        d = self.correr("paneles")
        usados = json.loads((d / "recursos_usados.json").read_text())
        self.assertEqual(len(usados), 4, "3 cards and 1 circle from the person's photos")
        proy = d / "e3" / "proy"
        index = (proy / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="fuentes.css"', index)
        self.assertIn('src="gsap.min.js"', index)
        self.assertNotRegex(index, r"https?://", "the composition loads nothing from the network")

    def test_explicador(self):
        d = self.correr("explicador")
        plan = json.loads((d / "e4" / "plan_e4.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["marca"]["nombre"], "Estudio Prueba", "the end card shows the person's brand, not the planner's")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--driver"]:
        driver(sys.argv[2], sys.argv[3])
    else:
        unittest.main()
