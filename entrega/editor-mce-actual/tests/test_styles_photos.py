"""Neon and Dots: styles built only from the person's own photos (no generated images, no network)."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("STUDIO_HOME", tempfile.mkdtemp(prefix="studio-test-"))

from PIL import Image  # noqa: E402

import fotos_estilo  # noqa: E402
import formatos_ia  # noqa: E402


def foto(path, color, size=(900, 1400)):
    im = Image.new("RGB", size, color)
    for i in range(0, size[0], 60):           # some structure, so the dot screen has something to draw
        im.paste((255, 255, 255), (i, 0, i + 20, size[1] // 2))
    im.save(path)
    return str(path)


class Photos(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())

    def test_neon_card_is_the_photo_cropped_to_3_by_4(self):
        out = fotos_estilo.recortar(foto(self.d / "a.jpg", (30, 90, 160), (1600, 900)), str(self.d / "t.png"), 600, 800)
        self.assertEqual(Image.open(out).size, (600, 800))

    def test_dots_are_white_on_black_9_by_16(self):
        out = fotos_estilo.puntos(foto(self.d / "a.jpg", (120, 80, 40)), str(self.d / "p.png"))
        im = Image.open(out).convert("RGB")
        self.assertEqual(im.size, (1080, 1920))
        colores = {c for _, c in im.getcolors(1 << 20)}
        self.assertIn((0, 0, 0), colores)
        self.assertIn((255, 255, 255), colores)
        self.assertEqual(im.getpixel((0, 1919)), (0, 0, 0), "dark corner stays background")

    def test_dots_on_sepia(self):
        out = fotos_estilo.puntos(foto(self.d / "a.jpg", (200, 200, 200)), str(self.d / "p.png"), "sepia")
        self.assertIn(fotos_estilo.FONDOS["sepia"], {c for _, c in Image.open(out).convert("RGB").getcolors(1 << 20)})

    def test_spread_fills_with_unused_photos_without_overlap(self):
        fotos = [{"id": str(i), "tipo": "foto", "ruta": "x", "etiqueta": ""} for i in range(5)]
        elegidas = formatos_ia.elegir_propios([{"de": 2, "a": 4, "recurso": "R1"}, {"de": 3, "a": 5, "recurso": "R2"}], fotos, False)
        items = formatos_ia.repartir(elegidas, fotos, 40.0, 4, 3.0)
        self.assertGreaterEqual(len(items), 4)
        for a, b in zip(items, items[1:]):
            self.assertLessEqual(a["a"], b["de"])
        self.assertEqual(len({id(it["r"]) for it in items}), len(items), "each photo once")

    def test_fewer_than_four_photos_is_refused_before_any_work(self):
        fotos = [{"id": str(i), "tipo": "foto", "ruta": "x", "etiqueta": "", "dur": None} for i in range(3)]
        with mock.patch.object(formatos_ia, "palabras", return_value=[["hola", 0.1, 0.4]]), \
             mock.patch.object(formatos_ia, "duracion", return_value=10.0), \
             mock.patch.object(formatos_ia, "llm", side_effect=AssertionError("no plan without photos")):
            for estilo in ("neon", "puntos"):
                with self.assertRaisesRegex(RuntimeError, "Subí al menos 4 fotos en Recursos"):
                    formatos_ia.run(estilo, str(self.d), "x.mp4", "y.mp4", recursos=fotos, log=str(self.d / "l.txt"))

    def test_videos_do_not_count_as_photos(self):
        rec = [{"id": "v", "tipo": "video", "ruta": "x"}] * 4 + [{"id": "f", "tipo": "foto", "ruta": "x"}]
        self.assertEqual(len(formatos_ia.fotos_de(rec)), 1)

    def test_both_styles_are_listed_and_take_the_persons_photos(self):
        for estilo in ("neon", "puntos"):
            self.assertIn(estilo, formatos_ia.ESTILOS)
            self.assertIn(estilo, formatos_ia.ESTILOS_PROPIOS)
            self.assertEqual(formatos_ia.FOTOS_MINIMAS[estilo], 4)
        self.assertEqual(formatos_ia.FOTOS_MINIMAS["paneles"], 3, "3 cards; circles are optional")
        self.assertEqual(formatos_ia.faltan_fotos_msg("paneles"), "Subí al menos 3 fotos en Recursos.")
        self.assertIn("paneles", formatos_ia.ESTILOS_HF)

    def test_panels_never_use_npx_and_load_local_fonts(self):
        src = (HERE / "formatos_ia.py").read_text(encoding="utf-8")
        rama = src[src.index('if estilo == "paneles":'):src.index('if estilo == "explicador":')]
        self.assertNotIn("npx", rama)
        self.assertIn("hyperframes_cmd()", rama)
        self.assertIn("hyperframes_env()", rama)
        self.assertNotIn("/opt/", rama)
        plan3 = (HERE / "armar_e3_plan.py").read_text(encoding="utf-8")
        self.assertIn("copy_fonts(D)", plan3)
        self.assertIn("copy_gsap(D)", plan3)

    def test_no_generated_images_and_neutral_subtitle_mode(self):
        src = (HERE / "formatos_ia.py").read_text(encoding="utf-8")
        rama = src[src.index('if estilo in ("neon", "puntos"):'):src.index("if estilo in ESTILOS_SIN_IMAGENES:")]
        self.assertNotIn("imagenes(", rama)
        self.assertNotIn("santiago", rama)


class Server(unittest.TestCase):
    def test_400_when_the_album_has_fewer_than_four_photos(self):
        import servidor
        fotos = [{"id": str(i), "tipo": "foto"} for i in range(3)]
        with mock.patch.object(servidor.BIBLIO, "para_editar", return_value=fotos) as pe:
            self.assertEqual(servidor.faltan_fotos("k", "neon", ""), "Subí al menos 4 fotos en Recursos.")
            self.assertEqual(pe.call_args.args[1], "*", "no album chosen: the whole library")
            self.assertTrue(pe.call_args.kwargs["sin_etiqueta"])
        with mock.patch.object(servidor.BIBLIO, "para_editar", return_value=fotos + [{"id": "9", "tipo": "foto"}]):
            self.assertIsNone(servidor.faltan_fotos("k", "puntos", "viaje"))
        self.assertIsNone(servidor.faltan_fotos("k", "basico", ""))


if __name__ == "__main__":
    unittest.main()
