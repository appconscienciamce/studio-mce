# Conectar Instagram sin página de Facebook ni Business Manager

Propuesta para Studio dentro de MCE Business. 20/12/2026.

## El problema

Si la conexión se arma con el **inicio de sesión de Facebook**, Meta exige que el Instagram esté vinculado a una **página de Facebook**. Muchos clientes solo usan Instagram: no tienen página ni Business Manager y se traban en el primer paso.

## La propuesta: dos caminos

1. **Conectar Instagram** (obligatorio, el que usa casi todo el mundo).
   - La persona entra con su usuario de Instagram. No hace falta página ni Business Manager.
   - Alcanza para publicar reels, carruseles e historias, leer estadísticas y, si se pide el permiso, manejar comentarios y mensajes.
   - Único requisito: que la cuenta sea **profesional** (Creador o Empresa). Si es personal, Studio lo detecta y le muestra cómo cambiarla: es gratis y tarda 1 minuto.
2. **Sumar Facebook y anuncios** (opcional, se agrega después).
   - Para publicar también en la página de Facebook, armar anuncios o usar el píxel.
   - Si la persona no tiene Business Manager, Studio se lo puede crear con los datos de su marca. Se usa `POST /{user-id}/businesses` y requiere el permiso `business_management` aprobado por Meta. Mientras no esté aprobado, solo deja crear 2 de prueba.

Se puede ver funcionando en el simulador, sección **Conexiones**: https://studio-mce.2-25-106-209.sslip.io/simulador/#conexiones

## Cómo se hace en la app de Meta (dato técnico)

Lo que sigue sale de la documentación oficial de Meta (Instagram Platform), leída el 20/12/2026.

**Opción A: "API setup with Instagram login"** (Business Login for Instagram)
- Panel de la app → Casos de uso → "Manage messaging & content on Instagram" → API setup with Instagram login → *Set up Instagram business login*. Ahí aparecen el **Instagram App ID** y el **secret**, que son distintos de los de la app de Meta, y se cargan los redirect URIs.
- Inicio de sesión: `https://www.instagram.com/oauth/authorize?client_id={INSTAGRAM_APP_ID}&redirect_uri=...&response_type=code&scope=instagram_business_basic,instagram_business_content_publish&state=...`
- Código → token: `POST https://api.instagram.com/oauth/access_token` (grant_type=authorization_code).
- Token de 60 días: `GET https://graph.instagram.com/access_token?grant_type=ig_exchange_token`. Se renueva con `GET https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token`, después de 24 h y antes de que venza.
- Publicar un reel:
  - `POST graph.instagram.com/{IG_ID}/media` (media_type=REELS, video_url **público**).
  - Consultar `status_code` hasta que dé FINISHED.
  - `POST /{IG_ID}/media_publish`.
- Límite: 100 publicaciones por API cada 24 h por cuenta.
- Ojo: en este modo no está la subida reanudable (rupload). El video tiene que estar en una URL pública cuando se crea el contenedor.
- La documentación avisa que **las apps creadas recientemente podrían no poder activar este modo**. Hay que fijarse en el panel de la app de MCE.

**Opción B: "API setup with Unified login"** (la más nueva)
- La persona entra **con Instagram o con Facebook**, sin página. Es la misma app de Meta y usa su App ID y secret.
- Publica por `graph.facebook.com` con subida reanudable. Las cuentas se leen en `GET /me/assigned_instagram_accounts`.
- Requisitos: la app tiene que pertenecer a un portfolio comercial, y hay que crear una configuración nueva en el caso de uso de Instagram (eso da un `config_id`).
- Todavía no permite pasar una cuenta personal a profesional durante el inicio de sesión. Ese paso lo hace la persona antes.

**En los dos casos**, para conectar cuentas que no son del equipo de la app hace falta **Advanced Access** (revisión de Meta) y la app en modo **Live**.

**Recomendación:** si el panel de la app de MCE deja activar la **Opción B**, conviene esa: es una sola integración que sirve con y sin página, y conserva la subida reanudable. Si no, Opción A para Instagram y el inicio de Facebook actual solo para el paso opcional de página y anuncios.

## Qué necesitamos de Lauri

1. Fijarse qué modos de inicio ofrece la app de Meta de MCE (A, B o los dos).
2. Pedir en la revisión de Meta los permisos de Instagram: `instagram_business_basic` y `instagram_business_content_publish` (más comentarios y mensajes si se van a usar), y `business_management` si queremos que Studio cree el Business Manager.
3. Cargar el redirect URI de MCE Business en la configuración.

## Fuentes (documentación oficial de Meta)

- https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-instagram-login/business-login
- https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-instagram-login/migration-guide
- https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/content-publishing
- https://developers.facebook.com/docs/business-management-apis/business-manager/get-started
