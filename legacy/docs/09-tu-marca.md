# SINAPSIS · módulo "Tu marca" (EN VIVO 2026-12-01)

Dentro del MISMO dashboard (decisión de Creador: "todo junto y por bloques").
Grupo nuevo del menú "Tu marca", herramienta con candado: desde rango Llama (2) o con un curso Herramienta cuyo título tenga "marca".

## Pantallas
- **ADN de Marca** (#adn): 18 campos en 3 bloques (perfil / mercado y competencia / marca y lenguaje) + competidores. Se guarda en users.perfil.adn. "Completar con IA": el alumno cuenta su negocio y la IA llena SOLO los campos vacíos.
- **Mesa de trabajo** (#mesa): tablero Idea → Guion listo → Grabado → Editando → Listo → Publicado (se arrastra), calendario, "Ideas con IA" (6 ideas con guion que pasan a la mesa). Editor por pieza: guion, gancho, palabra del CTA, métricas y 6 botones de IA + pedido libre. "Editando" lleva al Estudio y "Listo" a Órbita.
- **Espía** (#espia): competidores + fichas. Link (YouTube/TikTok bajan; Instagram suele bloquear sin cookies), video subido o texto pegado → transcripción + ficha: gancho y molde, estructura, CTA, promesa, concepto ganador, 4 preguntas, replicables, fortalezas, oportunidades, estilo y "Tu versión" (mismo esqueleto con el ADN del alumno) → "Pasar a mi mesa".
- **Resultados** (#resultados): facturación, cobrado/por cobrar, conversaciones, vistas, piezas que más rindieron, qué gancho funciona, ventas por fuente, metas del mes, historial de ventas (carga manual, atribuible a una pieza).
- **Asistente** (#asistente): chat con historial que conoce ADN, piezas, números y fichas.

## Técnica
- Front: ~/herramientas/dashboard-proto/marca.js (puente window.__S desde app.js); publicar.sh ya lo incluye.
- Colecciones: marca_piezas, marca_competidores, marca_fichas, marca_ventas, marca_chats, marca_uso (cada alumno ve solo lo suyo). Esquema: servidor/esquema_marca.py.
- IA: /opt/sinapsis/marca/marca_ia.py (Claude sonnet-5-5 vía ApiMart, cuenta del servidor) + hook pb_hooks/marca.pb.js. Reintenta respuestas vacías y repara JSON roto.
- Topes diarios por alumno (admin sin tope): asistente 60, guion 60, ideas 20, ADN 6, desarmes 12. Centavos por uso.
- Respaldos: pb_data/data.db.bak-20261201-marca; app.js e index.html .bak-20261201-marca.

## Probado en vivo con la cuenta de Creador
ADN con IA (83%), 6 ideas → 2 a la mesa, arrastre de etapas, gancho x5, ficha completa de un reel de Egipto subido (~70 s), asistente con contexto, Resultados vacío OK.

## Falta
- Métricas automáticas (hoy a mano): leer de Órbita / Instagram del alumno.
- Cookies de Instagram para bajar reels por link.
- Conectar las conversaciones del bot "Comenta PALABRA" a Resultados.

## 2026-12-08 — la IA corre con la LLAVE DEL ALUMNO (Creador)
Regla de Creador: "nunca pagar tokens de clientes". Desde la version v20261208144032 (EN VIVO):
- El servidor solo ARMA el pedido (/api/marca/preparar, marca_ia.py preparar) y el NAVEGADOR del alumno lo manda a
  Claude con SU llave (guardada en su navegador, la misma que usa "Tu landing" [[creador-de-landings]]).
- Espia: el VPS solo baja y transcribe el video (estado "transcripta"); la ficha y "Tu version" las hace el Claude del alumno.
- /api/marca/ia (ApiMart, pagado por nosotros) queda SOLO para admin sin llave.
- Todavia NO probado con una llave real de Claude de un alumno.
- Codigo: PC de Creador ~/herramientas/dashboard-proto/servidor/ (marca_ia.py, marca.pb.js, esquema_marca.py).
source: "Creador, sesion 2026-12-08"
