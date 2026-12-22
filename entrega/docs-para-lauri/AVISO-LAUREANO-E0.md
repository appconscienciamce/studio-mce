Hola Lauri, te cuento que ya está lista la primera entrega de Studio MCE (E0, "base segura"), siguiendo el paquete que nos pasaste.

**Dónde está**
- Repo appconscienciamce/studio-mce, rama `feat/mce-integration`, tag `studio-integration-v0.1.0`. `main` no se tocó.
- Respaldo de cómo estaba todo antes: rama `backup/pre-integration` y tag `backup/pre-integration-2026-12-16`.
- CI en verde en el primer push (los 5 jobs: módulo, motor, contenedor del motor, base de datos y secretos): https://github.com/appconscienciamce/studio-mce/actions/runs/50160744396

**Qué tiene**
- `business-module/` con las rutas espejadas de Business, la migración `studio_core` (FK compuestas, RLS sin policies, sin borrados) y pgTAP.
- `engine/`: CLI en contenedor endurecido (sin root, solo lectura, sin red en el selftest). Por ahora tiene `probe` y `thumbnail`.
- `harness/` para desarrollo con mocks. No viaja.
- Reglas R3/R5/R8/R10/R11 en ESLint.

**Por dónde arrancar**
Te recomiendo empezar por `docs/integration/COMPATIBILITY_REPORT.md`, sección 12, "Notas para Laureano". Ahí está cómo integrar cada pieza. El estado de cada ítem con su evidencia está en `CHECKLIST_v0.1.0.md`, y las decisiones en `DECISIONS.md` (S-001 a S-026). La entrega pasó dos revisiones externas y todo lo que encontraron quedó corregido.

**Lo que es mock todavía**
La base corre sobre un stub de las tablas de Business. Los use cases y el runner del motor se conectan en E1. Nada figura como "integrado" si corre con un mock.

**Preguntas para MCE (no frenan, seguimos con la opción más restrictiva)**
1. ¿Hay un helper de página o de contexto en Business para montar `/marketing/studio`, o lo resolvemos nosotros? (S-014)
2. La imagen del motor usa el ffmpeg de Debian, que es GPL (x264/x265). ¿Les sirve así o prefieren otra build? (AUTHORSHIP_AND_LICENSES.md §5)
3. ¿Cuál es la duración máxima de video que quieren permitir? Hoy es configurable.
4. ¿Por dónde va a salir el motor a internet en producción? Para cerrar del todo el tema de DNS rebinding conviene un proxy de salida o resolver en su red. (S-024)

Seguimos con E1 (carrusel manual). Cualquier cosa que quieras distinto, avisame y lo ajustamos.
