# Entrega completa · lo que estaba fuera del repo

Esta carpeta junta el trabajo de Studio MCE que vivía fuera del clon. La base de la integración (E0) está en la raíz del repo, igual que en `feat/mce-integration`.

| Carpeta | Qué es | Estado |
|---|---|---|
| `editor-mce-actual/` | El editor de Studio MCE al 22/12, con la piel MCE aplicada. Suma, respecto de `legacy/estudio-mce` (14/12): clips de videos largos (`clips_largos.py`, `web/clips.js`), formatos propios guardables (`formatos_propios.py`), subida a YouTube con título y descripción por IA (`youtube_pack.py`, `web/youtube.js`), mejoras de audio (`cambios_audio.py`), opciones de subtítulos y estilo Charla (`motor/subs_opciones.py`, `motor/charla.py`), pedir cambios sobre un video editado (`web/cambios_revision.js`) y proyecto descargable para CapCut (`capcut/`). | Corre solo en la compu de cada persona (127.0.0.1, carpeta `STUDIO_HOME`). La IA va a MCE Business. Ver `editor-mce-actual/docs/LOCAL_MODE.md`. |
| `simulador/` | El simulador de Studio dentro de MCE Business, con el diseño de Lauri y todo lo de la llamada del 19/12 (anuncios por voz, Opus, formatos propios, landing). Versión v42. Los `.bak` son versiones anteriores. | Funciona como maqueta navegable con datos ficticios. No tiene backend. |
| `estudio-mce/` | La piel de Consciencia MCE: `tema.css`, `mce-fondo.js`, `marca/` (logos) y los textos de pantalla. | Ya está aplicada en `legacy/estudio-mce/`; acá van las fuentes. |
| `descargador-mce/` | `aplicar_mce.py`: le pone la identidad MCE al Descargador (rama `descargador-mce`). | Funciona sobre la app de la rama `transcriptor`. |
| `editor-mce-actual/install/` | `install.sh` y `install.ps1`: un comando instala motor, editor y estilos animados, todo fijado con sha256. | Reemplaza al instalador anterior (S-058). |
| `docs-para-lauri/` | Mensajes y relevamientos enviados a Lauri: aviso E0, CapCut y lo local, pendientes de la llamada del 19/12, estado del 20/12 y conexión de Instagram sin Facebook. | Documentos. |

## Cómo se abre

- Simulador: abrir `simulador/index.html` en el navegador, o servirlo con `python -m http.server 8000` desde `entrega/simulador` y entrar a http://localhost:8000.
- Editor: ver `editor-mce-actual/docs/LOCAL_MODE.md` (instalar, ajustes, contrato del endpoint de IA, qué está apagado y licencias). Ya no hay landing que cargue código ni llaves en el navegador.
- La base E0 se corre como dice el README de la raíz y `docs/integration/`.

## Qué no está

- Las fotos de personas reales y las muestras de video: se sacaron a propósito en S-025.
- En `editor-mce-actual/`: los estilos de clientes particulares, el sistema de licencias por llave, la generación de imágenes con IA y la descarga de música por link. CapCut queda en el repo pero no se instala.
- El código propio de SINAPSIS y los scripts que lo convierten: no forman parte de Studio MCE.
- Las etapas E1 a E5 todavía no están hechas.
