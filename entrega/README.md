# Entrega completa · lo que estaba fuera del repo

Esta carpeta junta el trabajo de Studio MCE que vivía fuera del clon. La base de la integración (E0) está en la raíz del repo, igual que en `feat/mce-integration`.

| Carpeta | Qué es | Estado |
|---|---|---|
| `editor-mce-actual/` | El editor de Studio MCE al 22/12, con la piel MCE aplicada. Suma, respecto de `legacy/estudio-mce` (14/12): clips de videos largos (`clips_largos.py`, `web/clips.js`), formatos propios guardables (`formatos_propios.py`), subida a YouTube con título y descripción por IA (`youtube_pack.py`, `web/youtube.js`), mejoras de audio (`cambios_audio.py`), opciones de subtítulos y estilo Charla (`motor/subs_opciones.py`, `motor/charla.py`), pedir cambios sobre un video editado (`web/cambios_revision.js`) y proyecto descargable para CapCut (`capcut/`). | Es el código que corre en el link de Studio MCE. Necesita el motor del servidor (`/opt/creativos`) y las llaves en el entorno: no se corre solo. |
| `simulador/` | El simulador de Studio dentro de MCE Business, con el diseño de Lauri y todo lo de la llamada del 19/12 (anuncios por voz, Opus, formatos propios, landing). Versión v42. Los `.bak` son versiones anteriores. | Funciona como maqueta navegable con datos ficticios. No tiene backend. |
| `estudio-mce/` | La piel de Consciencia MCE: `tema.css`, `mce-fondo.js`, `marca/` (logos) y `landing/` (formatos Escritorio, Granate y Esmeralda). | Ya está aplicada en `legacy/estudio-mce/`; acá van las fuentes. |
| `descargador-mce/` | `aplicar_mce.py`: le pone la identidad MCE al Descargador (rama `descargador-mce`). | Funciona sobre la app de la rama `transcriptor`. |
| `instalador/` | `instalar.py` + `arrancar.py`: instalación local del editor anterior. | Igual al `legacy/instalar/`. |
| `docs-para-lauri/` | Mensajes y relevamientos enviados a Lauri: aviso E0, CapCut y lo local, pendientes de la llamada del 19/12, estado del 20/12 y conexión de Instagram sin Facebook. | Documentos. |

## Cómo se abre

- Simulador: abrir `simulador/index.html` en el navegador, o servirlo con `python -m http.server 8000` desde `entrega/simulador` y entrar a http://localhost:8000.
- Landing MCE: carga después de `landing-formatos.js` y usa la llave de Claude que pone cada usuario (se guarda en el navegador). No hay ninguna llave en el repo.
- La base E0 se corre como dice el README de la raíz y `docs/integration/`.

## Qué no está

- Las fotos de personas reales y las muestras de video: se sacaron a propósito en S-025.
- En `editor-mce-actual/`: los estilos de clientes particulares, el sistema de licencias y el instalador local (MCE no instala nada en la compu).
- El código propio de SINAPSIS y los scripts que lo convierten: no forman parte de Studio MCE.
- Las etapas E1 a E5 todavía no están hechas.
