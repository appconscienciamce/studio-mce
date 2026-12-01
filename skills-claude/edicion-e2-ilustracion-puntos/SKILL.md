---
name: edicion-e2-ilustracion-puntos
description: Formato E2 "Ilustración de puntos" de Alex - reel vertical a cámara donde cada tanto la pantalla entera pasa a un dibujo hecho con puntitos (stippling blanco y negro o sepia) de lo que se está diciendo, con barrido al entrar y salir, más tarjeta blanca para la frase fuerte y tarjetas de luz para los gestos. Usar cuando Alex diga "E2", "ilustración de puntos", "formato de puntitos", "como el v3 de alex-01", "con dibujos a pantalla completa", o elija este formato del catálogo. Todo se renderiza en el VPS.
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, Skill
---

# E2 · Ilustración de puntos

Referencia: `/opt/creativos/edicion/alex-01/final_v3_9x16.mp4` (cuadros en el catálogo `formatos-de-edicion`).
Receta y prompts de imagen: `/opt/creativos/edicion/estilos/E2-cinetico-ilustracion-puntos/` (README, `imagenes_prompts.mjs`, `plan_ejemplo.json`).

## Lo que no se discute
- **Subtítulos**: los cinéticos originales de esta versión NO le gustaron a Alex (2026-11-13). Usar `"subs":"santiago"`
  (los de E1). Lo que se conserva de E2 son las imágenes de puntos a pantalla completa y sus barridos.
- **Render en el VPS** con `/opt/creativos/venv-wx/bin/python` (con otro python falta PIL).
- Imágenes: estilo stippling (puntitos) blanco y negro o sepia, una por idea fuerte, 4 a 8 por minuto. Generarlas con
  Codex por defecto (memoria `imagenes-con-codex-chatgpt`); ApiMart solo si Codex falla (≈ USD 0,0085 c/u). Nunca escribir
  en el prompt lo que NO debe salir.
- Plata nueva (imágenes con API, música nueva) se avisa antes.

## Pasos (proyecto en `/opt/creativos/edicion/<proyecto>/`)
1. **Subir el crudo** como `crudo.mp4`: `scp -i ~/.ssh/tu_llave_vps <video> root@TU_IP_VPS:/opt/creativos/edicion/<proyecto>/crudo.mp4`.
2. **Recepción** (palabras con WhisperX, retomas, informe):
   `cd /opt/creativos/edicion && /opt/creativos/venv-wx/bin/python recepcion.py <proyecto>` → `<proyecto>/recepcion/palabras.json`, `informe.md`, `keep.json`.
   Copiar `recepcion/palabras.json` a `<proyecto>/palabras.json`.
3. **Leer el informe** y armar `plan.json` (tiempos en segundos del CRUDO; el script los traslada al video cortado):
   - `inicio`, `fin`, `cortes` (retomas del informe), `subs: "santiago"`, `claves` (palabras que van grandes).
   - `broll`: `[{"img":"x.png","de":s,"a":s,"sfx":"whoosh","vol":0.15}]` → **las imágenes de puntos a pantalla completa**.
   - `blancas`: `[[de,a]]` → tarjeta blanca con la frase fuerte.
   - `tarjetas` (opcional, para gestos): `{"img","de","a","cx","abajo","w"}`; `{"censura":true,...}` para chistes.
   Partir de `estilos/E2-cinetico-ilustracion-puntos/plan_ejemplo.json`.
4. **Imágenes** en `<proyecto>/imagenes/` (los nombres de `broll`). **Música** en `<proyecto>/musica.mp3` (del banco
   `/opt/creativos/edicion/musica-marca/`, ver `formatos-de-edicion`).
5. **Render**: `cd /opt/creativos/edicion && /opt/creativos/venv-wx/bin/python editar_corto.py <proyecto>` → la `salida` del plan.
6. **Revisar** sacando cuadros en los segundos de cada imagen (en el VPS) antes de decir listo; bajar solo el mp4 final a
   `OneDrive/Desktop/<n - Proyecto>/`.

## Correcciones
Se piden con palabras ("más ritmo", "otra imagen en el segundo X") → se edita `plan.json` y se vuelve a correr el paso 5
(reusa los cortes si no cambiaron). Cada corrección de Alex se anota como regla acá.
