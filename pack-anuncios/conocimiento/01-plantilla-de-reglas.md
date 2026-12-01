# Plantilla de reglas de anuncios (una por producto o servicio)

Cada producto o servicio que se anuncia tiene su archivo en `anuncios/reglas/<nombre>.md`. Ese archivo es
del dueño: las actualizaciones de SINAPSIS nunca lo tocan. El piloto de anuncios lee de ahí qué hacer.
Se completa con `/configurar-anuncios`.

## Paso 1: qué tiene que lograr el anuncio (el objetivo)

Todo sale de acá: qué objetivo se elige en Meta, qué se mide y cuándo algo "funciona". Un anuncio que busca
que te conozcan no se juzga por ventas, y uno que vende no se juzga por cuánta gente lo vio.

| Qué querés lograr | Objetivo en Meta (nombre en la API) | Qué mide el piloto | Para qué sirve |
|---|---|---|---|
| **Vender** en la web | `OUTCOME_SALES` (conversiones en el sitio) | compra | productos que se compran en el momento |
| **Conseguir contactos o llamadas** | `OUTCOME_LEADS` (formulario de Meta, formulario en tu web, mensajes o llamada) | aplicación, contacto o llamada agendada | servicios, mentorías, instalaciones |
| **Conversaciones** por WhatsApp, Messenger o Instagram | `OUTCOME_ENGAGEMENT` o `OUTCOME_SALES` optimizando conversaciones | conversación iniciada | ventas que se cierran chateando |
| **Visitas** a una página | `OUTCOME_TRAFFIC` (vistas de la página de destino) | visita | calentar público, contenido largo, lista de espera |
| **Que te conozcan** | `OUTCOME_AWARENESS` (alcance o reproducciones de video) | persona alcanzada o video visto | marca nueva, preparar público para vender después |

Fuente: los nombres `OUTCOME_*` y sus optimizaciones son los de la documentación de la API de anuncios de
Meta (los objetivos viejos quedaron obsoletos desde la versión 17). En el Administrador de anuncios aparecen
traducidos y el texto exacto puede variar; el que manda es el de la API.

**Visitas y que te conozcan no venden solos.** Sirven de primer paso: el piloto los juzga por lo que cuestan
(visita o video visto) y te avisa cuántas personas quedaron "calientes" para un anuncio de venta después.
Nunca les propone escalar por ventas, porque no es su trabajo.

## Paso 2: qué tipo de negocio es

Si el objetivo es vender, conseguir contactos o conversar, las reglas cambian según qué tiene que hacer la
persona después del anuncio. El piloto mide y decide sobre ESE paso (el "evento"), no siempre sobre la venta.

Las reglas cambian según qué tiene que hacer la persona después de ver el anuncio. El piloto mide y decide
sobre ESE paso (el "evento"), no siempre sobre la venta.

| Modelo | Qué pasa después del anuncio | Evento que se mide | Ejemplo |
|---|---|---|---|
| `venta-directa` | compra en el momento | compra | guía, curso o plantilla de USD 10-100 |
| `aplicacion-llamada` | completa un formulario o agenda una llamada; la venta se cierra después | aplicación o llamada agendada | mentoría, servicio, instalación de USD 500 o más |
| `mensajes` | escribe por WhatsApp o Instagram y la venta se cierra conversando | conversación iniciada | servicios locales, consultas, productos a medida |

Por qué importa: un servicio caro vende pocas veces por semana. Si el piloto esperara ventas para decidir,
apagaría todo antes de tiempo o tardaría semanas en aprender. Con el evento intermedio decide en días, y la
venta real se usa para ajustar cuánto puede costar cada evento.

Ejemplos completos: `02-ejemplo-venta-directa.md` y `03-ejemplo-servicio-con-llamada.md`.

```reglas
# --- 1. EL NEGOCIO ---------------------------------------------------------------
nombre:              # corto, ej: guia-hormonal / mentoria-editor
objetivo:            # vender | contactos | conversaciones | visitas | conocer
objetivo_meta:       # OUTCOME_SALES | OUTCOME_LEADS | OUTCOME_ENGAGEMENT | OUTCOME_TRAFFIC | OUTCOME_AWARENESS
modelo:              # venta-directa | aplicacion-llamada | mensajes | calentamiento (visitas o conocer)
evento:              # compra | aplicacion | llamada_agendada | conversacion | visita | video_visto
precio_usd:          # lo que paga el cliente
ticket_promedio_usd: # lo que deja cada venta contando extras (si no lo sabés, igual al precio)
comisiones_pct:      # pasarela + plataforma + comisión de quien cierra la venta, si hay

# Solo aplicacion-llamada y mensajes (si no se sabe, se pone un estimado y se corrige con datos reales):
cierre_pct:          # de cada 100 eventos, cuántos terminan en venta (ej: 10)
dias_hasta_la_venta: # cuánto tarda en promedio entre el evento y el pago (ej: 7)

# --- 2. DÓNDE ENTRA LO NUEVO -----------------------------------------------------
campana:             # la campaña donde van TODAS las pruebas (una sola)
tipo:                # ABO (presupuesto por conjunto) para probar creativos
presupuesto_conjunto_usd:   # cuánto por día a cada creativo nuevo
conjuntos_nuevos_por_dia:   # cuántos creativos nuevos entran por día
paises:
verificar_evento_antes_de_prender: si   # el píxel tiene que mostrar un evento de prueba

# --- 3. CUÁNTO PUEDE COSTAR CADA EVENTO ------------------------------------------
# El piloto lo calcula solo si lo dejás vacío:
#   costo máximo por evento = ticket × (1 − comisiones) × cierre ÷ margen_deseado
# En venta-directa el cierre es 100 % (el evento ES la venta).
margen_deseado:             # cuántas veces tiene que volver lo invertido (2 = el doble)
costo_maximo_evento_usd:    # vacío = lo calcula el piloto

# --- 4. CUÁNDO SE APAGA UN CONJUNTO ---------------------------------------------
pausar_sin_evento_horas:    # sin ningún evento en este tiempo, se apaga
pausar_sin_evento_gasto_usd:# o si gastó esto sin ningún evento (lo que pase primero)
pausar_costo_veces_maximo:  # con eventos, pero cada uno cuesta más que esto × costo máximo
pausar_solo:                # si = el piloto pausa y avisa / no = solo propone

# --- 5. CUÁNDO SE ESCALA ----------------------------------------------------------
escalar_eventos_minimos:    # cuántos eventos tiene que tener para considerarlo
escalar_costo_hasta_usd:    # y cada uno tiene que costar como mucho esto
escalar_ventana_dias:
escalar_subida_pct:         # de a poco: cada cambio grande reinicia el aprendizaje de Meta
escalar_solo:        no      # SIEMPRE no: subir presupuesto lo aprueba el dueño con un botón

# --- 6. TECHOS QUE NUNCA SE PASAN -------------------------------------------------
techo_diario_usd:           # gasto máximo por día en toda la campaña
freno_semanal:              # si en 7 días el costo por VENTA real pasa esto × ticket, se frena lo nuevo y avisa
```

## Puntos de partida por modelo

No son verdades: son para arrancar. La columna venta-directa sale de pruebas propias de SINAPSIS; las otras dos
son criterio de arranque, todavía sin números medidos. A las 2-3 semanas se reemplazan por los números propios.

| Campo | venta-directa | aplicacion-llamada | mensajes |
|---|---|---|---|
| presupuesto_conjunto_usd | 5 | 10-20 (el evento cuesta más) | 5-10 |
| pausar_sin_evento_horas | 48 | 72 | 48 |
| pausar_sin_evento_gasto_usd | 3 × presupuesto | 2 × costo máximo por evento | 3 × presupuesto |
| escalar_eventos_minimos | 2 ventas | 3 eventos y al menos 1 llamada hecha | 5 conversaciones |
| escalar_ventana_dias | 3 | 7 (la venta tarda en llegar) | 3 |
| freno_semanal | 3 × ticket | 0,5 × ticket | 1 × ticket |

## Lo que el piloto nunca hace solo
- Subir un presupuesto. Prender una campaña que el dueño pausó. Pasar el techo diario.

## Cuando la venta no la ve el píxel
En `aplicacion-llamada` y `mensajes` el pago muchas veces ocurre fuera de la web (transferencia, link de pago
mandado por chat). Para que el piloto aprenda de las ventas reales, cada venta cerrada se anota en
`anuncios/ventas.md` (fecha, nombre o número, monto, de qué anuncio vino si se sabe). Con eso recalcula
`cierre_pct` y el costo por venta real.
