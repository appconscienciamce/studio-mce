---
name: formatos-de-edicion
description: Catálogo y puerta de entrada de TODOS los formatos de edición de video propios de Alex/SINAPSIS (Corte limpio, E1 Tarjetas de luz, E2 Ilustración de puntos, E3 Paneles de app, E4 Explicador en celular, E5 Cine con frase fija, E8 Charla limpia, E7 Lista de etapas pendiente; E6 descartado; F1/F2 internos; E9-E17 en construcción) y del banco de música por emoción. Usar cuando Alex diga "qué formatos tenemos", "editá este video", "qué estilo le pongo", "hacelo en formato X", nombre uno de estos formatos por su nombre o su código, o pida comparar estilos. Dice qué es cada uno, cuándo conviene, cuánto cuesta y qué skill/script lo hace.
allowed-tools: Read, Bash, Glob, Grep, Skill
---

# Formatos de edición · catálogo único

Catálogo visual con cuadros reales: `OneDrive/Desktop/4 - Edicion con Claude/catalogo-formatos/index.html`
(abrir en Chrome: los `.html` en esta PC los toma VS Code). Códigos unificados el 2026-11-22.

## Regla de oro
**Todo render en el VPS** (`ssh -i ~/.ssh/tu_llave_vps root@TU_IP_VPS`), con el Python
`/opt/creativos/venv-wx/bin/python` (el único que tiene numpy + faster-whisper + mediapipe + PIL; con el python del
sistema falla `subs_santiago` por falta de PIL). Un render a la vez (4 núcleos). En la PC solo el mp4 final.

## Los formatos

| Código | Nombre | Qué se ve | Ideal para | Costo extra | Cómo se hace |
|---|---|---|---|---|---|
| Básica | **Corte limpio** | Sin retomas ni silencios + subtítulo de 1 palabra + música | Cualquier video diario | USD 0 | Estudio: skill `edicion-basica` (servidor estudio) · laboratorio: `recepcion.py` + `corte_bruto.py` |
| E1 | **Tarjetas de luz** | Imágenes chicas con borde luminoso que flotan sobre la cabeza o donde señala; subtítulos "Santiago" | Marca personal, espiritualidad | ≈ USD 0,11 | Estudio: `edicion-completa-E1` · laboratorio: `editar_corto.py` con `"subs":"santiago"` + `"tarjetas"` |
| E2 | **Ilustración de puntos** | La pantalla entera pasa a un dibujo de puntitos (sepia/BN) con barrido | Historias, viajes, ritmo | ≈ USD 0,07 | skill `edicion-e2-ilustracion-puntos` |
| E3 | **Paneles de app** | Cartelitos tipo aplicación (metas, chats, precios) + tarjetas con nombre | Anuncios, VSL | ≈ USD 0,10 | Estudio: `edicion-completa-E3` · laboratorio: `estilos/E3-vsl-ia-publicidad/armar_e3.py` |
| E4 | **Explicador en celular** | Fondo crema, la persona dentro de un celular, escenas en la palabra | Tutoriales, métodos | USD 0 | Estudio: `edicion-completa-E4` |
| E5 | **Cine con frase fija** | Ventana con franjas negras + gancho fijo arriba + subtítulo redondeado | Ganchos fuertes, opiniones | USD 0 | skill `edicion-e5-cine` |
| ~~E6~~ | ~~Palabra amarilla con íconos~~ | **DESCARTADO por Alex (2026-11-23): "nunca me terminó de gustar".** No ofrecer. Skill archivada en `_archivo-fuera-de-foco/` | — | — | — |
| E8 | **Charla limpia** | Sin efectos: frase arriba con palabra dorada, subtítulos 1-2 palabras, llamada abajo | Ideas que se sostienen solas | USD 0 | skill `edicion-e8-charla-limpia` |
| E7 | **Lista de etapas** | Una etapa por pantalla, imagen oscura + título serifa (reel "despertar") | Sin cara, introspección | ≈ USD 0,01/imagen | **NO EXISTE el script todavía** (`estilos/E7-lista-de-etapas/README.md`) |
| F1 (INTERNO) | **Documental dorado** | Hologramas dorados sobre negro con estrellas, lecciones numeradas | Cuentas sin cara de historia/misterio | voz + imágenes | skill `/reel-egipto` (solo cuentas de Egipto) |
| F2 (INTERNO) | **Diagrama vivo** | Un diagrama que se dibuja con la voz, fuente citada arriba | Explicar sistemas (cábala, astrología, DH) | ≈ USD 0,25 | skill `/reel-cabala` (solo El Recipiente) |

Nombres viejos → nuevos: "E1 Místico" = Tarjetas de luz · "E2 Cinético" = Ilustración de puntos · "E3 Motion/VSL" =
Paneles de app · "E4 Explicador claro" = Explicador en celular · "E5 Cine" = Cine con frase fija · "E6 Amarillo" =
Palabra amarilla · el viejo "E4 lista mística" del laboratorio = **E7** (la carpeta se renombró en PC y VPS).

**F1 y F2 son INTERNOS (Alex 2026-11-23):** se mantienen para las cuentas propias (Egipto, El Recipiente) y NO se muestran en el catálogo ni se ofrecen a clientes hasta que Alex decida.

## En construcción (Alex 2026-11-23: "vamos con todos los modelos" del editor de referencia, con código nuestro)
E9 Factos (negro 0,7 s + golpe al final de cada frase) · E10 Calavera (congelado BN + 💀 + golpe) · E11 Lista numerada ·
E12 Horizontal en vertical · E13 Kinetic (palabra gigante detrás, recorte de persona propio) · E14 Montaje de cortes ·
E15 Motion graphics (HyperFrames, NO Remotion) · E16 Motion mapa · E17 Video largo documental (YouTube).

## Música (banco propio por emoción)
**Alex 2026-11-23: el banco actual NO le gusta ("aburrida, de tutorial viejo").** Plan: orgánico = audio de tendencia que
Órbita adjunta al publicar (Instagram Audio API, sin probar todavía); anuncios = Meta Sound Collection; TikTok = Commercial
Music Library; banco nuevo con sonido actual usando las canciones de Alex como referencia de vibra.

VPS `/opt/creativos/edicion/musica-marca/` (copia en `OneDrive/Desktop/4 - Edicion con Claude/edicion-con-claude/musica-por-emocion/`),
versiones `_a` y `_b`: 1 inspiración · 2 épica-propósito · 3 introspección · 4 místico-sagrado · 5 tensión→revelación ·
6 vida luminosa · 7 beat inspirador · 8 beat cinematográfico.
Mezcla con ducking (la música baja cuando habla) y subida en el cierre:
`sh /opt/creativos/edicion/mezclar_una_fuerte.sh <video_in> <musica> <seg_subida> <dur_total> <salida> [vol_base=0.34]`
(la versión `mezclar_una.sh` es la suave; Alex pidió la fuerte el 2026-11-14). Mezcla por emoción con cambio de pista: `mezclar_musica_fuerte.sh`.

## Cómo elegir (si Alex no dice cuál)
1. ¿Habla a cámara? No → F1/F2 (o E7 cuando exista).
2. ¿Vende algo? → E3. ¿Enseña un "cómo"? → E4. ¿Lista o datos? → E4 o E1 (E6 descartado). ¿Gancho fuerte y nada más? → E5.
3. ¿Espiritualidad o marca personal? → E1 (o E2 si es una historia con imágenes).
4. Si duda, Corte limpio y después se le suma un estilo.

## Cuidado
- Los SFX que usa `editar_corto.py` salen de `/opt/creativos/anunciante-supremo/public/sfx` (kit de terceros, sin licencia
  conocida): sirven para tus videos, **no se reparten a clientes**.
- De otros editores se toma SOLO la estructura (Alex 2026-11-23): el código es siempre nuestro y nunca se nombra a su autor.
- Tus videos de prueba sirven para probar el motor; para mostrar a clientes se usa un video nuevo.
