"""Static guards for the local build: things that must not come back into the code.
Run:  python -m unittest discover -s tests"""
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "opt" / "creativos" / "edicion"))
SKIP_DIRS = {"tests", "molde", "node_modules", "vendor", "__pycache__"}
CODE = {".py", ".js", ".html", ".sh", ".json", ".css"}
BANNED = {
    "server path": r"(?<![\w}])/opt/(creativos|estudio-ia|editor-consciente|yt-venv)",  # absolute only: $SRC/opt/... is the package
    "ApiMart": r"(?i)apimart",
    "esm.sh": r"esm\.sh",
    "CDN script": r"jsdelivr|unpkg\.com|cdnjs",
    "unpinned npx": r"npx(\.cmd)?[\"', ]+(--yes|-y)\b",
    "token in the URL": r"[?&]k=\$\{|llave_de.*query_params",
    "Anthropic key in the browser": r"sk-ant",
    "diarization": r"(?i)DiarizationPipeline|pyannote\.audio|use_auth_token|HF_TOKEN",
    "WhisperX or pyannote (S-046)": r"(?i)import whisperx|from whisperx|whisperx\.load|pyannote",
    "lock without hashes": r"lock-gpu\.txt|download\.pytorch\.org",
    "removed style id": r"subs_santiago|\"subs\": ?\"santiago\"",
}


def code_files():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            p = Path(dp) / f
            if p.suffix in CODE and f != "package-lock.json" and not (f.startswith("requirements")):
                yield p


class Guards(unittest.TestCase):
    def test_banned_strings(self):
        bad = []
        for p in code_files():
            t = p.read_text(encoding="utf-8", errors="ignore")
            for name, rx in BANNED.items():
                if re.search(rx, t):
                    bad.append(f"{p.relative_to(ROOT)}: {name}")
        self.assertEqual(bad, [])

    def test_no_font_without_a_license_file(self):
        self.assertTrue((ROOT / "extras" / "fuentes" / "OFL.txt").exists())
        import hashlib
        # TikTok Sans only as the official 4.000 release (OFL-1.1), with its own licence text, byte for byte
        oficiales = {"TikTokSans36pt-ExtraBold.ttf": "a5a77d3a794a655be41ef2fc79a09bebb24afdbe4f95d75dc257c5e77245978c",
                     "OFL-TikTokSans.txt": "99e743f68f5eac487004c73aaca69c5d80d91ddb7b75c04bdf5f39331d9b7158"}
        hallados = {p.name for p in ROOT.rglob("TikTokSans*")} | {p.name for p in ROOT.rglob("OFL-TikTokSans*")}
        self.assertEqual(hallados, set(oficiales), "no other TikTok Sans file")
        for nombre, sha in oficiales.items():
            f = ROOT / "extras" / "fuentes" / nombre
            self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(), sha, nombre)
        self.assertIn("SIL Open Font License, Version 1.1", (ROOT / "extras" / "fuentes" / "OFL-TikTokSans.txt").read_text(encoding="utf-8"))
        # every .ttf in the editor has an OFL notice for its family
        for ttf in (ROOT / "extras" / "fuentes").glob("*.ttf"):
            fam = re.split(r"[-\d]", ttf.stem, maxsplit=1)[0]
            self.assertTrue(list((ROOT / "extras" / "fuentes").glob(f"OFL-{fam}*.txt")), ttf.name)

    def test_cine_hook_and_social_subtitles_use_tiktok_sans(self):
        cine = (ROOT / "opt" / "creativos" / "edicion" / "estilos" / "E5-cine" / "cine.py").read_text(encoding="utf-8")
        self.assertIn("Style: Gancho,TikTok Sans ExtraBold,", cine)
        import subs_opciones
        self.assertEqual(subs_opciones.ARCHIVOS["tiktok"], "TikTokSans36pt-ExtraBold.ttf")
        self.assertIn("['tiktok','Redes'", (ROOT / "web" / "subtitulos.js").read_text(encoding="utf-8"))

    def test_subtitle_fonts_exist_on_disk(self):
        import subs_opciones
        for name in subs_opciones.ARCHIVOS.values():
            self.assertTrue((ROOT / "extras" / "fuentes" / name).exists(), name)

    def test_subtitle_font_catalogue(self):
        import hashlib
        import subs_opciones as so
        ids = list(so.FUENTES)
        # the ids of before keep their place, name and look; anything unknown still falls back to poppins
        self.assertEqual(ids[:6], ["poppins", "montserrat", "anton", "bebas", "tiktok", "playfair"])
        self.assertEqual(so.FUENTES["poppins"], ("Poppins SemiBold", 0, False, 84))
        self.assertEqual(so.FUENTES["bebas"], ("Bebas Neue", 0, True, 118))
        self.assertEqual(so.limpiar({"fuente": "nada"})["fuente"], "poppins")
        for k in ("cinzel", "dmserif", "instrument", "nunito", "inter", "oswald", "archivo", "bangers", "lilita",
                  "rubik", "outfit"):
            self.assertIn(k, so.FUENTES)
            self.assertEqual(so.limpiar({"fuente": k})["fuente"], k)
        self.assertEqual(set(so.ARCHIVOS), set(so.FUENTES))
        self.assertEqual(set(so.CATALOGO), set(so.FUENTES))
        cat = so.catalogo()
        self.assertEqual([c["id"] for c in cat], ids)
        self.assertTrue(all(c["cursiva"] == (c["id"] in so.CURSIVA) for c in cat))
        # italic-only fonts ask libass for italics instead of faking them
        self.assertIn(",0,1,0,0,100,100,", so.estilo(so.limpiar({"fuente": "dmserif"})))
        self.assertIn(",0,0,0,0,100,100,", so.estilo(so.limpiar({"fuente": "poppins"})))
        # each font file is in the licence inventory with its sha256, and its CSS family is served by /fuentes/
        tsv = {r.split("\t")[0]: r.split("\t")[-1] for r in (ROOT / "LICENSES" / "fonts.tsv").read_text(encoding="utf-8").splitlines()[1:]}
        import studio_home
        faces = {(fam, w) for fam, w, _st, _fn in studio_home.FONT_FACES}
        for c in cat:
            fn = so.ARCHIVOS[c["id"]]
            self.assertEqual(hashlib.sha256((ROOT / "extras" / "fuentes" / fn).read_bytes()).hexdigest(), tsv.get(fn), fn)
            self.assertIn((c["familia"], c["peso"]), faces, c["id"])
        for lic in [n for n in tsv if n.startswith("OFL")]:
            self.assertEqual(hashlib.sha256((ROOT / "extras" / "fuentes" / lic).read_bytes()).hexdigest(), tsv[lic], lic)

    def test_capcut_is_not_installed_and_stays_off(self):
        import studio_home
        self.assertIn("capcut", studio_home.NOT_INSTALLED)
        self.assertIn("transcripcion.py", studio_home.NOT_INSTALLED)
        src = (ROOT / "servidor.py").read_text(encoding="utf-8")
        self.assertRegex(src, r"(?m)^CAPCUT = False")

    def test_team_styles_default_off(self):
        import studio_home
        self.assertFalse(studio_home.config_defaults()["team_styles"])
        self.assertFalse(studio_home.config_defaults()["allow_music_download"])
        self.assertFalse(studio_home.config_defaults()["enable_hyperframes"])

    def test_serve_ui_off_once_paired(self):
        import studio_home
        self.assertTrue(studio_home.serve_ui({"serve_ui": None, "device_id": ""}))
        self.assertFalse(studio_home.serve_ui({"serve_ui": None, "device_id": "dev-1"}))
        self.assertTrue(studio_home.serve_ui({"serve_ui": True, "device_id": "dev-1"}))
        self.assertFalse(studio_home.serve_ui({"serve_ui": False, "device_id": ""}))

    def test_requirements_have_no_torch_or_whisperx(self):
        lock = (ROOT / "requisitos" / "lock-cpu.txt").read_text(encoding="utf-8")
        for name in ("torch==", "whisperx==", "pyannote", "nvidia-"):
            self.assertNotIn(name, lock)


if __name__ == "__main__":
    unittest.main()
