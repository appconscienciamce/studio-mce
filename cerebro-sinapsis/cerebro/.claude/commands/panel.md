---
description: Instala o revisa tu panel de SINAPSIS en tu servidor (tablero con botones en el navegador)
---
Seguí la sección "El panel" de `conocimiento/04-servidor-propio.md`. Hablale en simple y de a un paso.
1. Si no está en su servidor (Linux con Caddy), explicale que el panel vive en el servidor y que primero va
   /diagnostico o la instalación del servidor.
2. La contraseña la escribe ÉL en su terminal (`panel.py clave`): nunca en el chat.
3. Pedile el subdominio que quiere (ej. panel.sumarca.com) y que lo apunte a la IP del servidor (registro A).
   Comprobá con `getent hosts <subdominio>` antes de tocar Caddy.
4. Creá el servicio y el bloque de Caddy, recargá, y comprobá con `curl -sI https://<subdominio>` que responde 200.
5. Cerrá con: la dirección, que entra con su contraseña, y qué ve en cada pestaña en una línea.
