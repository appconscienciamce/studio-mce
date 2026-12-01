# Conectar Meta (una sola vez, ~20 minutos)

Al final vas a tener 5 datos para `piloto.py conectar` (o la pantalla "Conectar Meta" del panel):
el **token**, la **cuenta publicitaria**, la **página**, el **píxel** y (opcional) tu **Instagram**.

Todo queda dentro de TU portafolio comercial y TU servidor. SINAPSIS no ve tu token.

**¿Contrataste que lo hagamos nosotros?** Saltá a "Si lo hace SINAPSIS por vos" al final: solo tenés que
darnos acceso (sin pasar tu contraseña) y el resto lo hacemos con esta misma guía.

> Meta cambia los nombres de los menús seguido. Si un botón no aparece igual, buscá la palabra clave
> que está **en negrita**; el orden de los pasos es el mismo. Si te trabás, Claude te guía con una captura.

## Antes de empezar
- Tener un **portafolio comercial** (business.facebook.com) con tu **página** y tu **cuenta publicitaria**
  adentro, y la cuenta con **medio de pago** cargado. Sin medio de pago Meta deja crear anuncios pero no los muestra.
- Tu Instagram unido al portafolio: esto Meta solo lo deja hacer desde su pantalla (Configuración del negocio →
  **Cuentas de Instagram** → Agregar).
- Ser administrador del portafolio.

## Paso 1 · Crear tu app
1. Entrá a developers.facebook.com/apps/creation (con la misma cuenta de Facebook del portafolio).
2. Nombre: por ejemplo "Piloto <tu marca>". Mail de contacto: el tuyo.
3. En el caso de uso elegí el de **anuncios / Marketing API**. Si no aparece, elegí **Otro**.
4. Conectala a **tu portafolio comercial** y terminá.
5. En el panel de la app, agregá el producto **Marketing API** si no quedó agregado.

Como la app, la cuenta y la página son tuyas y del mismo portafolio, no hace falta pedirle a Meta revisión
de la app. (Así funciona la cuenta de SINAPSIS. La documentación de Meta pide revisión solo cuando la app la
usan personas sin rol en la app o en el negocio.)

## Paso 2 · Crear el "usuario del sistema" (un robot dentro de tu negocio)
1. business.facebook.com → Configuración → **Usuarios del sistema** → Agregar.
2. Nombre: "piloto". Rol: **Empleado** (Meta recomienda empleado para operar; el de administrador es para
   crear otros usuarios).
3. Con el usuario elegido → **Asignar activos**, y dale control total de:
   - tu **cuenta publicitaria**
   - tu **página**
   - tu **píxel** (a veces figura como **conjunto de datos**)
   - tu **app** (la del paso 1)

## Paso 3 · Generar el token que no vence
1. Con el usuario del sistema elegido → **Generar token** → elegí tu app.
2. Vencimiento: **Nunca**.
3. Permisos (marcá estos): `ads_management`, `ads_read`, `business_management`, `pages_show_list`,
   `pages_read_engagement`, `pages_manage_ads`, `instagram_basic`. Si también vas a publicar orgánico con
   Órbita: `pages_manage_posts`, `instagram_content_publish`.
4. Copialo. **No lo pegues en ningún chat ni mail**: va directo en la pantalla "Conectar Meta" o en la
   terminal cuando `conectar` lo pida. Si se filtra, lo revocás en el mismo lugar y generás otro.

## Paso 4 · Los otros 4 datos
- **Cuenta publicitaria**: Administrador de anuncios → arriba a la izquierda, el número (empieza con `act_`
  o es solo números; el piloto le agrega `act_`).
- **Página**: Configuración del negocio → Páginas → el número de identificador.
- **Píxel**: Administrador de eventos → tu píxel → el número de identificador.
- **Instagram** (opcional): Configuración del negocio → Cuentas de Instagram → identificador.

## Paso 5 · Conectar y comprobar
Panel → **Conectar Meta**, o en la terminal: `python3 .sinapsis/pack-anuncios/piloto.py conectar`.
El piloto prueba en el momento que puede leer la cuenta, la página y el píxel, y te dice qué falta si algo no
alcanza. Después, en el Administrador de eventos, hacé una **compra (o formulario) de prueba** y fijate que
aparezca: tus reglas piden verla antes de prender.

## Problemas comunes
| Ves esto | Qué pasa | Qué hacer |
|---|---|---|
| "Missing permissions" o error 200 | al usuario del sistema le falta un activo o un permiso | Paso 2.3 y Paso 3.3, generá token de nuevo |
| El anuncio se crea pero no se muestra | la cuenta no tiene medio de pago | cargalo en Configuración de pagos |
| "Object does not exist" | número equivocado (cuenta, página o píxel) | revisá el Paso 4 |
| El piloto dice "Meta pidió esperar" | Meta limitó por velocidad | no hagas nada: el piloto vuelve solo cuando pasa el tiempo |

## Si lo hace SINAPSIS por vos (servicio con instalación)

Nunca nos pases tu contraseña de Facebook. Nos das acceso desde tu portafolio y lo podés quitar cuando quieras.

1. business.facebook.com → Configuración → **Personas** → **Agregar**.
2. Poné el mail que te dimos y elegí **acceso total** (lo necesitamos para crear la app y el usuario del
   sistema; Meta no deja hacerlo con menos).
3. Avisanos. Nosotros hacemos los pasos 1 a 5 de esta guía dentro de TU portafolio, así todo queda a tu nombre.
4. Cuando terminemos, si querés, nos bajás a **acceso parcial** o nos quitás: el piloto sigue funcionando
   igual, porque usa el usuario del sistema y no nuestra persona.

Lo único que hacés vos sí o sí: **cargar el medio de pago** y **unir tu Instagram** al portafolio (Meta lo
pide con tu sesión).
