# Ejemplo: venta directa (guía digital para mujeres de 40+)

Caso real de SINAPSIS, con los números de una prueba de noviembre de 2026 (precio y países, ilustrativos).
Sirve para ver cómo se piensa cada regla en un producto barato que se compra en el momento.
No copies los números: usá los de tu producto.

```reglas
nombre:              guia-hormonal
objetivo:            vender
objetivo_meta:       OUTCOME_SALES
modelo:              venta-directa
evento:              compra
precio_usd:          15           # ilustrativo
ticket_promedio_usd: 18.79        # la oferta de entrada + algún extra
comisiones_pct:      9

campana:             "Test principal"    # UNA sola campaña para todas las pruebas
tipo:                ABO
presupuesto_conjunto_usd:   5
conjuntos_nuevos_por_dia:   5
paises:              AR, MX, CO     # ilustrativo
verificar_evento_antes_de_prender: si

margen_deseado:             2
costo_maximo_evento_usd:    # vacío: el piloto calcula 18,79 × 0,91 × 1 ÷ 2 = USD 8,55 por venta

pausar_sin_evento_horas:    48
pausar_sin_evento_gasto_usd: 15
pausar_costo_veces_maximo:  3
pausar_solo:         si

escalar_eventos_minimos:    2
escalar_costo_hasta_usd:    8.55
escalar_ventana_dias:       3
escalar_subida_pct:         20
escalar_solo:        no

techo_diario_usd:           50
freno_semanal:              3
```

## Por qué cada número (lo que aprendimos)

**Una sola campaña.** Armamos campañas nuevas para cada tanda de creativos y ninguna vendió. La única que
vendía era la campaña de prueba original, que ya tenía historia. Desde entonces: los creativos nuevos entran
como conjuntos nuevos dentro de la misma campaña.

**USD 5 por conjunto, 5 por día.** Alcanza para que Meta muestre cada creativo y, a la vez, probar muchos
sin gastar de más. 5 × 5 = USD 25 por día de prueba nueva.

**Pausar a las 48 h o USD 15 sin venta.** Antes del día 2 el algoritmo todavía no tuvo chance. Después,
se regala plata. USD 15 es casi el precio: si se gastó lo que vale el producto y no vendió ni uno, se corta.

**El freno semanal de 3 veces el ticket.** En esta prueba, durante 7 días, cada venta llegó a costar USD 116
cuando dejaba USD 18,79. Nadie lo frenó a tiempo porque nadie estaba mirando. Con el freno, el piloto lo
hubiera cortado cuando el costo por venta pasó USD 56 (3 × 18,79) y avisado.

**Escalar con 2 ventas, de a 20 %.** Una sola venta puede ser suerte. Dos, a buen costo, ya es señal. Y se
sube de a poco porque un salto grande hace que Meta vuelva a aprender. Subir se decide con un botón: es plata
del dueño.
