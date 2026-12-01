# Estudio de Edición IA

Edita los videos del dueño: corta retomas y silencios, pone subtítulos, imágenes y música con el estilo
de su marca. Las instrucciones de edición (skills) viven en el servidor de SINAPSIS y se cargan con la
llave personal; el motor (los programas que cortan y renderizan) se instala en la compu del dueño o en
su propio servidor.

## Requisitos
- Compu con Windows 10/11 o Mac con chip Apple (M1 o posterior). Mac Intel: usar servidor propio
  (`04-servidor-propio.md`).
- Unos **6 GB libres** de disco (motor ~3,5 GB + modelos ~1,5 GB).
- Conexión a internet para instalar.
- Opcional: llave de **APIMART** si quiere imágenes y música generadas con IA (unos centavos de dólar por video).

## Instalación (la hace Claude, guiado por el servidor)
1. Verificá la conexión: herramienta `mi_acceso`. Tiene que decir el nombre del dueño y su plan.
2. `cargar_skill('instalar-estudio')` y seguila paso a paso. Instala el motor en `estudio/` dentro de este cerebro.
3. `cargar_skill('mi-marca')` y cargá los colores, la letra y el cierre de `marca/estilo.md`.
TERMINADO: el chequeo del motor da OK y la marca quedó cargada.

## Editar un video (`/editar`)
1. El dueño deja el crudo en `crudos/` (o lo arrastra al chat).
2. Al empezar, preguntá **básica o completa**:
   - **Básica**: corte + subtítulos + música propia. Costo extra: cero.
   - **Completa**: además imágenes y música con IA (usa la llave APIMART del dueño). Elegir estilo:
     E1 (tarjetas con imágenes que flotan), E3 (paneles animados tipo publicidad), E4 (explicador claro, sin costo de IA).
3. Primero sale el **corte en bruto**: mostráselo al dueño para que apruebe que no se cortó nada importante.
4. Después los efectos y el render. El final va a `editados/`.
5. Las correcciones del dueño se piden con palabras ("más ritmo", "sacá esto") y se anotan en `aprendizajes/`.
TERMINADO (primera vez): un video real del dueño, editado y aprobado por él.

## Tiempos de referencia
Un crudo de ~1 minuto: preparación y transcripción unos 3-4 min, corte 1-2 min, terminado 1-4 min según el estilo.

## Reglas que salen de la experiencia
- Grabá con pausas entre frases: el corte queda más limpio.
- Si el dueño lee un guion y mira el papel, el Estudio lo detecta: cuando no habla, lo corta; cuando habla, lo tapa con una imagen.
- Nunca se congela la imagen para tapar un corte: se nota.
- La música acompaña la emoción de lo que se dice: sube en el cierre y baja cuando habla.
