# 05 · Cerebro, packs y piloto de anuncios

## El cerebro (kit en GitHub)

`cerebro-sinapsis/` es lo que el cliente **clona** desde un repo privado de una organización de GitHub. Lo abre en Claude Code y queda todo configurado.

- `LEEME-PRIMERO.md`: instrucciones para el Claude del cliente, con el criterio de TERMINADO de cada paso.
- `ENTREVISTA-CREADOR.md`: 5 bloques de preguntas que llenan `marca/`.
- `instalar.py` (idempotente): arma `~/sinapsis`. Renueva `conocimiento/` y los comandos con respaldo, y **nunca toca** lo del cliente
  (`marca/`, `ideas/`, `guiones/`, `aprendizajes/`, `HOT.md`, el bloque PERFIL de `CLAUDE.md`).
- Comandos: `/empezar /editar /ideas /guion /publicar /guardar /mejora /actualizar /diagnostico /panel`.
- `actualizar_auto.py`: hook de SessionStart que chequea novedades cada 6 h (en silencio si no hay red) y le cuenta al dueño lo que trae `NOVEDADES.md`.
- `sinapsis-clientes.py`: alta y baja de clientes en la organización de GitHub (`alta <mail> [nivel]`, `nivel`, `baja`, `lista`).

**Acceso por niveles con equipos anidados de GitHub**: `clientes > nivel-1 > nivel-2 > nivel-3 > nivel-4`, y cada nivel hereda lo de abajo.
Los **packs** (`pack-editor`, `pack-faceless`, `pack-orbita`, `pack-anuncios`) son repos hermanos listados en `paquetes.txt`.
Si el cliente no tiene permiso para un pack, el instalador lo saltea. Para vender un módulo suelto: equipo `suelto-<servicio>`.
Ojo: GitHub personal **no** da acceso de solo lectura a colaboradores. Para eso hace falta una **organización** (plan Free).

## Piloto de anuncios (`pack-anuncios/`)

Es **autoservicio**: lo opera la persona. Se instala como un módulo más del cerebro.

1. **Objetivo primero** (vender, contactos, conversaciones, visitas o conocer → `OUTCOME_SALES/LEADS/ENGAGEMENT/TRAFFIC/AWARENESS`).
2. **Modelo de negocio**: `venta-directa | aplicacion-llamada | mensajes | calentamiento`. No asume low ticket.
3. **Costo máximo por evento** = ticket × (1 − comisiones) × cierre / margen.
4. Las reglas de cada producto van en un bloque ```` ```reglas ```` de `anuncios/reglas/<producto>.md` (ver `01-plantilla-de-reglas.md` y los ejemplos).

`motor/piloto.py` (solo librería estándar): `conectar`, `cuentas`, `asignar`, `reglas`, `revisar [--aplicar]`, `propuestas`, `aprobar/rechazar`,
`cargar <carpeta> [--aplicar] [--prender]` (copia el molde del último conjunto de la campaña y pone `utm_content` = nombre del archivo), `deshacer`, `venta`.
Tiene un freno propio de llamadas a la API (espaciado de 2 s + lectura de `X-Business-Use-Case-Usage`).
**Pausar puede ser automático. Subir presupuesto, nunca:** siempre requiere el OK del dueño.

`cerebro-sinapsis/panel/` es el **panel web** del piloto en el servidor del cliente (127.0.0.1:8890 detrás de Caddy). Contraseña PBKDF2,
cookie HttpOnly SameSite=Strict, límite de intentos, y el token de Meta nunca sale del servidor. Pestañas: Inicio, Piezas (Anunciar),
Propuestas, Actividad, Reglas y Conectar Meta (multicuenta: un token ve todas las cuentas, y se asigna cuenta, página y pixel por producto).

Para conectar Meta: `pack-anuncios/conocimiento/04-conectar-meta.md` (app propia, usuario del sistema con token que no vence, permisos y los 4 IDs).
