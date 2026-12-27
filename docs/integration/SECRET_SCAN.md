# Escaneo de secretos · historial completo

| Dato | Valor |
|---|---|
| Fecha | 2026-12-16 |
| Herramienta | gitleaks 8.30.1 (`gitleaks git --redact --log-opts="--all" .`) |
| Alcance | Todo el historial, todas las ramas locales y remotas (`main`, `descargador-mce`, `origin/transcriptor`, respaldo) — 26 commits, ~4,8 MB |
| Hallazgos | 105 coincidencias en 4 archivos |
| Hallazgos reales | **0** |

Los valores no se escriben en este reporte.

## Detalle

| Archivo | Commit | Regla | Cantidad | Veredicto | Motivo |
|---|---|---|---|---|---|
| `estudio-mce/capcut/molde/draft_content.json` | 64dc46b | generic-api-key | 51 | Falso positivo | Campos `"key"` con ids hexadecimales internos de clips de un proyecto de CapCut. No son credenciales |
| `editor-app/capcut/molde/draft_content.json` | 64dc46b | generic-api-key | 51 | Falso positivo | Mismo archivo, copia en otra carpeta |
| `entrega/editor-mce-actual/capcut/molde/draft_content.json` (rama `entrega-completa`) | 7337ebc | generic-api-key | 51 | Falso positivo | Mismo molde de CapCut en la entrega del editor del 2026-12-22; ids hexadecimales de 32 caracteres. Revisado el 2026-12-23 |
| `dashboard/pocketbase.umd.js` | 605a4fb | generic-api-key | 1 | Falso positivo | Código minificado de la librería PocketBase (nombre de clase `LocalAuthStore`) |
| `dashboard/ver_orbita.py:9` | 605a4fb | generic-api-key | 2 | Dato de prueba, no credencial | Contraseña de un usuario de prueba que el script crea y borra en la misma corrida (`finally: DELETE`). La credencial de administrador se lee de un archivo fuera del repo (`~/secretos/…`) que nunca se versionó |

## Acciones

- Nada para rotar.
- `dashboard/`, `estudio-mce/capcut/` y `editor-app/` salen del árbol de trabajo en T-04; el historial no se reescribe.
- CI (T-11) corre gitleaks en cada cambio.
