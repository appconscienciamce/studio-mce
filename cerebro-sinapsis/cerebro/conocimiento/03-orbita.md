# Órbita · publicación automática

Órbita publica los videos del dueño en Instagram y Facebook en sus horarios, en una o varias cuentas.
Vive en el servidor de SINAPSIS y se maneja desde el panel SINAPSIS.

## Requisitos de cada cuenta
- Instagram **profesional** (creador o empresa).
- Unida a una **página de Facebook** de la que el dueño sea administrador.
- Para varias cuentas: cada Instagram con su página.

## Conexión
La conexión de cada cuenta la activa el equipo de SINAPSIS durante la entrega (se necesita el permiso del
dueño sobre su página). Claude no pide ni guarda contraseñas de redes: si el dueño las pega en el chat,
decile que las cambie.
TERMINADO: la cuenta aparece en el panel SINAPSIS → Órbita.

## Cómo fluye una publicación
`esperando → aprobado → programado → publicado`
- **esperando**: el video está listo y espera el OK del dueño.
- **aprobado**: el dueño dijo que sí; Órbita le busca el próximo horario libre.
- **programado**: tiene día y hora.
- **publicado**: ya salió. Si falla 3 veces queda en **fallido** y avisa.

El dueño elige por cuenta: aprobar cada video con un toque, o piloto automático.

## `/publicar`
1. Tomá el video de `editados/`.
2. Escribí el texto de la publicación con la voz del dueño: primera línea = gancho, cierre = la acción
   de `marca/estilo.md`. Guardalo en `publicaciones/AAAA-MM-DD-titulo.md`.
3. Mostráselo al dueño. Con su OK, subilo a la cola de Órbita desde el panel.
TERMINADO (primera vez): una publicación de prueba visible en la cuenta del dueño.

## Horarios
Por defecto 3 por día. Si no hay datos todavía, arrancar con 9, 13 y 19 h del país del público y ajustar
con los números de las primeras 2 semanas.
