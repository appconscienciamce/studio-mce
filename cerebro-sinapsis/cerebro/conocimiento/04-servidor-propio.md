# Servidor propio (opcional)

Sirve si la compu del dueño es lenta, es una Mac Intel, o quiere que la edición corra con la compu apagada.
El servidor es **del dueño** (se contrata a su nombre); SINAPSIS no comparte servidores entre clientes.

## Qué contratar
- Un servidor Linux (VPS) con Ubuntu: **4 núcleos y 8 GB de memoria como mínimo**; 16 GB si va a editar
  videos largos o varios por día. Disco de 50 GB o más.
- Cualquier proveedor serio sirve. El dueño lo contrata y paga; Claude lo guía pantalla por pantalla.
- Antes de pagar: confirmá el precio con el dueño. Nunca gastes sin su sí.

## Instalación
1. El dueño te pasa la IP y el acceso (el proveedor se lo manda por mail). No lo repitas en el chat.
2. Desde la compu: conectate por SSH y cargá `cargar_skill('instalar-estudio')`, que tiene la variante para servidor.
3. Para editar: el crudo se sube al servidor, se edita allá y el final baja a `editados/`.
TERMINADO: un video editado en el servidor y bajado a la compu.

## Cuidados
- Mantener el sistema operativo actualizado una vez por mes (`/diagnostico` lo recuerda).
- SINAPSIS se actualiza solo cada noche. Al instalar el servidor se deja esta línea en el cron del usuario
  (`crontab -e`): `0 4 * * * python3 ~/sinapsis/.sinapsis/actualizar_auto.py --ahora >> ~/sinapsis/.sinapsis/actualizar.log 2>&1`.
  El botón "Actualizar ahora" del panel corre lo mismo.
- No subir contraseñas a este cerebro.

## El panel (tu tablero en el navegador)
Muestra cómo va todo: piezas editadas con el botón Anunciar, números de los anuncios, propuestas para aprobar,
actividad del piloto, reglas y la conexión con Meta. Vive en TU servidor; nada pasa por SINAPSIS.

Instalación (una vez; Claude la hace con /panel):
1. Contraseña del panel: `python3 ~/sinapsis/.sinapsis/panel/panel.py clave` (mínimo 10 caracteres).
2. Servicio que arranca solo (`/etc/systemd/system/sinapsis-panel.service`):
   ```
   [Unit]
   Description=Panel SINAPSIS
   After=network.target
   [Service]
   User=<tu usuario>
   WorkingDirectory=/home/<tu usuario>/sinapsis
   ExecStart=/usr/bin/python3 /home/<tu usuario>/sinapsis/.sinapsis/panel/panel.py
   Restart=always
   [Install]
   WantedBy=multi-user.target
   ```
   `sudo systemctl enable --now sinapsis-panel`
3. Dirección con HTTPS (Caddy, en `/etc/caddy/Caddyfile`), con un subdominio tuyo apuntando al servidor:
   ```
   panel.tumarca.com {
       reverse_proxy 127.0.0.1:8890
   }
   ```
   `sudo systemctl reload caddy`. El puerto 8890 nunca se abre al público: solo Caddy lo ve.
4. Se actualiza solo con el resto de SINAPSIS; después de una actualización: `sudo systemctl restart sinapsis-panel`
   (el cron nocturno lo hace solo si existe el servicio).
