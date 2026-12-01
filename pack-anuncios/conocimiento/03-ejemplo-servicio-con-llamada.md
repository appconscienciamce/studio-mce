# Ejemplo: servicio con llamada (instalación de USD 500)

Ejemplo ILUSTRATIVO: los números de cierre y costos son supuestos para mostrar cómo se razona. Todavía no
son medidos. Sirve para un servicio, mentoría o instalación que se vende en una llamada.

```reglas
nombre:              instalacion-editor
objetivo:            contactos
objetivo_meta:       OUTCOME_LEADS
modelo:              aplicacion-llamada
evento:              llamada_agendada
precio_usd:          500
ticket_promedio_usd: 500
comisiones_pct:      6
cierre_pct:          10           # supuesto: de cada 10 llamadas, 1 compra. Se corrige con datos reales
dias_hasta_la_venta: 7

campana:             "Llamadas"
tipo:                ABO
presupuesto_conjunto_usd:   15
conjuntos_nuevos_por_dia:   2
paises:              AR, MX, CO, ES
verificar_evento_antes_de_prender: si   # una llamada de prueba agendada tiene que verse en el píxel

margen_deseado:             3      # en servicios se busca más margen: cada venta lleva tiempo del dueño
costo_maximo_evento_usd:    # vacío: 500 × 0,94 × 0,10 ÷ 3 = USD 15,67 por llamada agendada

pausar_sin_evento_horas:    72
pausar_sin_evento_gasto_usd: 32    # 2 × costo máximo por llamada
pausar_costo_veces_maximo:  2
pausar_solo:         si

escalar_eventos_minimos:    3      # 3 llamadas agendadas y al menos 1 hecha
escalar_costo_hasta_usd:    15.67
escalar_ventana_dias:       7      # la venta tarda en llegar: se mira la semana
escalar_subida_pct:         20
escalar_solo:        no

techo_diario_usd:           60
freno_semanal:              0.5    # si en 7 días cada VENTA cuesta más de USD 250, se frena y avisa
```

## Qué cambia respecto de la venta directa

**Se mide la llamada, no la venta.** Con 1 venta cada 10 llamadas, esperar ventas para decidir tomaría
semanas. La llamada agendada llega en días y sirve de señal.

**El costo máximo sale de la venta.** Si una venta deja USD 470 (500 menos comisiones) y cierra 1 de cada 10,
cada llamada "vale" USD 47. Para que vuelva el triple de lo invertido, cada llamada puede costar hasta USD 15,67.

**Presupuesto más alto por creativo y menos creativos por día.** Una llamada cuesta más que una compra
barata: con USD 5 por día un creativo puede tardar mucho en mostrar algo.

**Ventana de 7 días.** Entre la llamada y el pago pasan días. Se mira la semana entera antes de escalar.

**Las ventas se anotan.** El pago suele pasar fuera de la web. Cada venta cerrada se anota en
`anuncios/ventas.md`, y con eso el piloto corrige el `cierre_pct` real: si cierra 2 de cada 10, cada llamada
puede costar el doble y el piloto lo recalcula solo.

**La calidad de la llamada importa.** Si llegan muchas llamadas pero nadie compra, el problema no es el
anuncio sino a quién atrae o la llamada misma. El piloto lo marca cuando hay 10 llamadas hechas y 0 ventas.
