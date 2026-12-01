# 04 · Órbita (publicador propio)

**Qué vende:** nunca "publicación automática" a secas, porque así pierde valor. Se vende como **multicuentas + viralización + automatización**:
varias cuentas del mismo nicho, con y sin cara, publican el mismo contenido para multiplicar las chances de que un video explote.
También se puede vender suelta.

## Cómo funciona

- Los datos viven en el PocketBase del panel, en las colecciones `orbita_cuentas` y `orbita_piezas` (`orbita/esquema_orbita.py`, hook `orbita.pb.js`).
- Estados de una pieza: `esperando → aprobado → programado → publicando → publicado` (pasa a `fallido` después de 3 intentos).
- `orbita.py publicar` corre cada 10 min (systemd timer): asigna horario a lo aprobado y publica lo que toca.
  `orbita.py numeros` lee vistas y likes una vez por día.
- **Instagram**: subida resumable desde el disco del VPS + `cover_url` público.
- **Página de Facebook**: reel si dura 90 s o menos; si dura más, va como video normal (`/videos`).
- **YouTube**: `orbita/yt.py`.
- Cada cuenta tiene horarios, aprobación manual u automática y la opción de publicar también en la página.
- Llaves en `/opt/orbita/.env` (`PB_EMAIL`, `PB_PASS`, `TOKEN_<CUENTA>`). El código nunca las imprime.
- `conectar.py` da de alta una cuenta. `importar.py` carga piezas en lote.

## Pendiente

Una vista por cliente (hoy el panel de Órbita es solo de admin), números más seguidos y panel de aprobación para clientes.
