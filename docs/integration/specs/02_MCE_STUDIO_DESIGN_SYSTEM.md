# MCE Studio · Sistema de diseño

`contract v1.0.0` · 2026-12-16 · **vigente para desarrollar**

**Regla principal:** Studio tiene que parecer una pantalla más de MCE Business. Seguís **solo** el
sistema de Business ("Tinta y señal"). No uses la piel actual de tu Studio (fondo oscuro, Inter,
`#2563EB`) ni el estilo de otras apps de MCE: son otro lenguaje visual.

Los valores están en `kit/tokens/tokens.css`. Si este documento y ese archivo difieren, gana el archivo.

---

## 1. Lo que no se negocia

| # | Regla | Cómo se verifica |
|---|---|---|
| V1 | Studio renderiza **dentro** del shell de Business. No construís sidebar, topbar, selector de negocio, buscador ni menú de cuenta | `business-module/` no contiene esos componentes |
| V2 | Cero hex, rgb o hsl sueltos en la UI. Solo tokens. Excepción única: los colores **del contenido** que la persona diseña (documento) | `rg "#[0-9a-fA-F]{3,8}\|rgb\(" business-module/src/app` sin resultados fuera de la paleta de contenido (en la tabla, la barra invertida antes de la barra vertical es un escape de Markdown: sacala al correrlo) |
| V3 | Una sola acción principal por vista (`primary` o `brand`) | Revisión visual |
| V4 | Azul = accionable o IA. Verde, ámbar y rojo = estado real. Nunca decoración | Revisión visual |
| V5 | Lo propuesto por IA se ve distinto hasta que una persona lo acepta (§6.8) | Captura antes y después de aceptar |
| V6 | Nunca datos de muestra, ni un 0 cuando no se sabe. Lo desconocido es `—` (`Unknown`) | Revisión |
| V7 | Claro y oscuro funcionan los dos (clase `.dark` en `<html>`) | Capturas en ambos |
| V8 | Todo se puede hacer con teclado. Arrastrar siempre tiene alternativa | Tests de teclado |
| V9 | No hay emojis en la interfaz. Íconos: `lucide-react` | Revisión |

**Dirección:** papel para trabajar (superficies blancas, 13 px, filas de 32–40 px, bordes de 1 px),
tinta para la marca (`#0d0d0e`: toasts, tooltips, avatar de agentes), una señal azul para lo que se
puede hacer y lo que propone la IA. Calmo, preciso, denso con aire. Máximo dos niveles de cajas anidadas.

---

## 2. Tokens

### 2.1 Color, claro

```css
:root {
  /* Surfaces */
  --background: #ffffff;
  --foreground: #101010;
  --sidebar: #f7f7f9;
  --sidebar-foreground: #101010;
  --card: #ffffff;
  --card-foreground: #101010;
  --popover: #ffffff;
  --popover-foreground: #101010;

  /* Neutrals */
  --muted: #f4f5f7;
  --muted-foreground: #505967;
  --subtle-foreground: #666f7d; /* 5.08:1 on white (was #717a88, 4.34:1) */
  --placeholder: #858e9c; /* 3.31:1 (was #8f99a8, 2.88:1) */
  --accent: #f1f2f5; /* hover / selected row (shadcn semantic) */
  --accent-foreground: #101010;
  --secondary: #edeff3;
  --secondary-foreground: #101010;

  /* Actions */
  --primary: #101010;
  --primary-foreground: #ffffff;
  --brand: #3358f0;
  --brand-foreground: #ffffff;
  --brand-soft: #eaeffe;
  --brand-strong: #2848c8;

  /* Lines */
  --border: #e6e8ed;
  --border-strong: #cad0d9;
  --input: #cad0d9;
  --ring: #3358f0;

  /* Semantic states: only for real state, never decoration */
  --destructive: #cb252e;
  --destructive-soft: #fff0ef;
  --success: #00ab66;
  --success-soft: #e6f7ef;
  --warning: #b07700;
  --warning-soft: #fff6dc;
  /* Text colors for state on their `-soft` fill (AA); `--success`/`--warning` stay for fills, dots and marks. */
  --success-ink: #007a49; /* 4.88:1 on success-soft */
  --warning-ink: #8a5a00; /* 5.49:1 on warning-soft */

  /* Ink: the brand material (toasts, agent avatars). Never a shadow: use the ink-* lines and fills. */
  --ink: #0d0d0e;
  --ink-foreground: #fafafb;
  --ink-muted: #a4adba;
  --ink-subtle: #8f99a8;
  --ink-border: rgb(255 255 255 / 0.07);
  --ink-raised: rgb(255 255 255 / 0.035);

  /* AI signal: aliases of the brand accent, so it can diverge later in one place. */
  --ai: var(--brand);
  --ai-soft: var(--brand-soft);

  --overlay: rgb(13 13 14 / 0.4);

  /* Data viz: fixed meaning per data type across the app (see 02_MCE_STUDIO_DESIGN_SYSTEM.md). */
  --chart-1: #3358f0;
  --chart-2: #0e8f86;
  --chart-3: #d9670b;
  --chart-4: #d6336c;
  --chart-5: #7a4fd6;
  --chart-6: #6f8a12;
  --chart-7: #66707e;
  --chart-grid: var(--border);
  --chart-axis: var(--subtle-foreground);

  --radius: 0.5rem;
  color-scheme: light;
}
```

### 2.2 Color, oscuro

```css
.dark {
  color-scheme: dark;
  --background: #101010;
  --foreground: #fafafb;
  --sidebar: #1c1d1f;
  --sidebar-foreground: #fafafb;
  --card: #1c1d1f;
  --card-foreground: #fafafb;
  --popover: #202124;
  --popover-foreground: #fafafb;
  --muted: #23252a;
  --muted-foreground: #a4adba;
  --subtle-foreground: #8f99a8;
  --placeholder: #717a88;
  --accent: #23252a;
  --accent-foreground: #fafafb;
  --secondary: #2e3238;
  --secondary-foreground: #fafafb;
  --primary: #fafafb;
  --primary-foreground: #101010;
  --brand: #538bf3;
  --brand-foreground: #101010;
  --brand-soft: #1a2233;
  --brand-strong: #94b9ff;
  --border: #2e3238;
  --border-strong: #383e47;
  --input: #383e47;
  --ring: #538bf3;
  --destructive: #ff5b59;
  --destructive-soft: #2a1717;
  --success: #0fc27b;
  --success-soft: #11261d;
  --warning: #f5b900;
  --warning-soft: #2a2208;
  --success-ink: #0fc27b;
  --warning-ink: #f5b900;
  --ink: #141517;
  --overlay: rgb(0 0 0 / 0.6);
  --chart-1: #6f9bff;
  --chart-2: #2ec4b6;
  --chart-3: #ff9547;
  --chart-4: #ff6b9a;
  --chart-5: #a98bff;
  --chart-6: #a6c43a;
  --chart-7: #98a2b0;
}
```

### 2.3 Cómo se usa cada rol

| Necesitás | Clase | No uses |
|---|---|---|
| Fondo de página / tarjeta / flotante | `bg-background` / `bg-card` / `bg-popover` | `bg-white` |
| Texto principal / secundario / metadato | `text-foreground` / `text-muted-foreground` / `text-subtle-foreground` | opacidades sobre negro |
| Hover y fila seleccionada | `bg-accent` / `bg-brand-soft/60` + barra azul de 2 px a la izquierda | fondos de color |
| Borde | `border-border`, énfasis `border-border-strong` | sombras para separar |
| Estado en texto | `text-success-ink`, `text-warning-ink`, `text-destructive` sobre su `-soft` | `text-success` sobre `success-soft` (no llega a AA) |
| Zona de trabajo del editor (alrededor del canvas) | `bg-muted` | negro, texturas, degradados |
| Superficie de tinta | `bg-ink text-ink-foreground border-ink-border` | sombras sobre tinta |

Color fijo por formato (chips, puntos, gráficos): **Reel** `chart-1` azul · **Carrusel** `chart-2` teal ·
**Historia** `chart-4` rosa · **Video largo** `chart-6` oliva. Siempre acompañado por el nombre: nunca
solo por color.

### 2.4 Tipografía

| Utilidad | Fuente | px / interlínea | Peso | Dónde en Studio |
|---|---|---|---|---|
| `text-display-sm` | Newsreader | 20 / 26 | 500 | Estado vacío de página. Uno por pantalla como máximo |
| `text-title-lg` | Geist | 22 / 28 | 600 | H1 (`PageHeader`) |
| `text-title-md` | Geist | 15 / 22 | 600 | Títulos de diálogo y de hoja |
| `text-title-sm` | Geist | 13 / 20 | 600 | Títulos de sección y de grupo de propiedades |
| cuerpo (por defecto) | Geist | 13 / 20 | 450 | Todo lo demás |
| `text-body-lg` | Geist | 14 / 24 | 450 | Transcripción en la revisión del corte |
| `text-caption` | Geist | 12 / 16 | 450 | Metadatos, ayudas |
| `text-overline` | Geist | 11 / 16 | 500, mayúsculas | Cabeceras de tabla |
| `text-numeric-xl` / `-md` | Geist tabular | 30/32 · 15/20 | 600 | Cifras |
| `font-mono text-[11px]` | Geist Mono | 11 / 16 | 450 | Atajos, códigos de tiempo |

`display-lg` (40/44) y `display-md` (28/34) existen; en Studio no se usan. Números siempre
`tabular-nums`. Las fuentes se cargan con `next/font` en el host (`--font-geist`, `--font-newsreader`,
`--font-geist-mono`); tu harness hace lo mismo. **Las fuentes del contenido** (`FONT_IDS` del kit) son
otra cosa: se usan solo dentro del canvas, nunca en la interfaz.

### 2.5 Tamaños, radios, elevación y movimiento

| Alto (px) | Uso |
|---|---|
| 20 | Badge |
| 28 | Control `sm`, `icon-sm` |
| 32 | Control `md` (por defecto) |
| 36 | Control `lg`, fila compacta |
| 40 | Fila de tabla, cabecera de `Section` |
| 44 | Mínimo táctil en celular |
| 48 | Topbar del shell, barra del editor |

| Radio | px | Uso |
|---|---|---|
| `rounded-xs` | 2 | Marcas, barras |
| `rounded-sm` | 4 | `kbd`, chips chicos, miniaturas |
| `rounded-md` | 6 | Controles, ítems de menú |
| `rounded-lg` | 8 | Popovers, tarjetas de tablero |
| `rounded-xl` | 12 | Tarjetas, secciones, diálogos |
| `rounded-2xl` | 16 | Hoja inferior (esquinas de arriba) |
| `rounded-full` | — | Badges, avatares de personas |

Radio interior = radio exterior − padding. Espaciado: página `px-4` / `md:px-8`; bloques `gap-4`,
zonas `gap-6`; tarjeta `p-4`.

| Elevación | Qué | Cómo |
|---|---|---|
| 0 | Página | Sin sombra |
| 1 | Tarjetas, secciones, la lámina sobre el lienzo | `border` + `shadow-card` |
| 2 | Popovers, menús, tooltips | `shadow-float` |
| 3 | Diálogos, hojas | `shadow-overlay` + `bg-overlay` detrás |
| Tinta | Toasts, agentes | Nunca sombra: `ink-border`, `ink-raised` |

**Bordes de controles: ring inset, no `border`.** `ring-1 ring-inset ring-input`, hover
`ring-border-strong`, foco `ring-2 ring-brand`, error `ring-destructive`. Pasar de 1 a 2 px no mueve el layout.

| Movimiento | Valor | Uso |
|---|---|---|
| `--duration-instant` | 0 ms | Atajos de teclado, cambio de pestaña, selección de capa |
| `--duration-fast` | 120 ms | Hover, presión |
| `--duration-base` | 180 ms | Tooltip, menú, select, popover |
| `--duration-slow` | 240 ms | Diálogo, hoja |
| `--duration-page` | 260 ms | Entrada de página (`animate-page-in`, ya la pone `Page`) |
| `--ease-out` | `cubic-bezier(0.23, 1, 0.32, 1)` | Entradas y salidas |
| `--ease-in-out` | `cubic-bezier(0.77, 0, 0.175, 1)` | Algo que se mueve en pantalla (reordenar) |
| `--ease-drawer` | `cubic-bezier(0.32, 0.72, 0, 1)` | Hojas |

Nada de `transition-all`. Presión `scale(0.97)` en botones, `scale(0.99)` en tarjetas con link. Nunca
aparecer desde `scale(0)`: desde `0.96` + opacidad. Nada aparece al hacer scroll. Dentro del canvas no
se anima nada al editar. `prefers-reduced-motion` ya está resuelto en `tokens.css`: comprobá que nada
quede oculto.

### 2.6 Íconos

`lucide-react`, 16 px en controles (14 en `sm`), trazo por defecto, color heredado. Botón de solo ícono:
`aria-label` **y** `Tooltip` obligatorios. `Sparkles` está reservado para IA.

| Concepto | Ícono | Concepto | Ícono |
|---|---|---|---|
| Historia | `RectangleVertical` | Subir | `Upload` |
| Carrusel | `GalleryHorizontal` | Exportar / descargar | `Download` |
| Reel | `Clapperboard` | Publicación | `Send` |
| Biblioteca | `Images` | Reordenar | `GripVertical` |
| Texto / imagen / forma | `Type` / `Image` / `Square` | Más acciones | `Ellipsis` |
| Deshacer / rehacer | `Undo2` / `Redo2` | IA | `Sparkles` |

---

## 3. Textos de la interfaz

| Regla | Sí | No |
|---|---|---|
| Rioplatense, voseo, oración simple | "Elegí una foto para la portada" | "Seleccione una imagen" |
| Sin signos de exclamación ni bromas | "No pudimos leer el video" | "¡Ups! Algo salió mal" |
| Mayúscula solo al inicio | "Nuevo carrusel" | "Nuevo Carrusel" |
| El botón dice la acción | "Archivar proyecto" | "Aceptar" |
| En curso: gerundio + `…` (un carácter) | "Guardando…" | "Guardando..." |
| Error = qué pasó + qué hacer | "El video dura más de 20 minutos. Recortalo y subilo de nuevo." | "Error 400" |
| Confirmación nombra el objeto | "¿Archivar «5 errores al empezar»?" | "¿Está seguro?" |
| Fechas `es-AR`, zona `America/Argentina/Buenos_Aires`, semana desde el lunes | "16 dic, 14:30" · "hace 2 h" con la fecha completa en `title` | "12/16/2026 2:30 PM" |
| Nunca nombres de modelos, proveedores, códigos ni rutas | "La IA no pudo terminar. Probá de nuevo." | "ffmpeg exited with code 1" |

**Glosario de producto (usá siempre estas palabras):** proyecto · placa (página de carrusel) · historia
(página de una secuencia) · capa · portada · paleta · estilo · crudo (video original) · corte ·
render · biblioteca · proceso (job) · borrador de la IA (`studio_draft`) · publicación · negocio
(workspace). Los textos de error están en `STUDIO_MESSAGES_ES` (`kit/contracts/errors.ts`).

Business ya tiene páginas de **métricas** llamadas "Reels" e "Historias" en Marketing. Dentro de Studio
hablá de "proyectos", así nadie confunde crear con medir.

---

## 4. Primitivas que reutilizás

Import `@/shared/ui/<archivo>`; `cn` desde `@/shared/lib/utils`. El código real está en
`kit/ui/`: en el harness apuntá los alias `@/shared/*` ahí (ver `kit/ui/README.md`). No lo edites ni lo copies a `business-module/`.

| Archivo | Exporta | Props y variantes | Reglas |
|---|---|---|---|
| `button` | `Button`, `buttonVariants` | `variant`: `outline` (defecto), `primary`, `brand`, `ghost`, `destructive`, `link` · `size`: `md` 32 (defecto), `sm` 28, `lg` 36, `icon` 32, `icon-sm` 28 · `asChild` | `primary` = acción principal; `brand` = acción principal de IA o de decisión. Cargando: spinner de 14 px en lugar del ícono, texto igual, ancho igual, `aria-busy` |
| `badge` | `Badge`, `BadgeTone` | `tone`: `neutral`, `info`, `success`, `warning`, `danger`, `outline`, `ai` · `dot` | `ai` lleva chispa sola; el resto, `dot` para estado |
| `input` | `Input`, `Textarea`, `Label`, `Field` | `Field({ label, htmlFor, hint, error })` | Label arriba; error abajo con `role="alert"`; lo opcional dice "(opcional)", sin asterisco |
| `select` | `Select`, `SelectTrigger`, `SelectValue`, `SelectContent`, `SelectItem`, `SelectGroup`, `SelectSeparator` | `SelectTrigger` acepta `bare` (modo celda) | Hasta ~12 opciones; más: `Command` |
| `checkbox` | `Checkbox` | props de Radix | Siempre con `Label` |
| `dropdown-menu` | `DropdownMenu`, `…Trigger`, `…Content`, `…Item`, `…Group`, `…Label`, `…Separator`, `…RadioGroup`, `…RadioItem` | `…Item` acepta `destructive` | Lo destructivo va último y separado |
| `dialog` | `Dialog`, `DialogTrigger`, `DialogClose`, `DialogContent`, `DialogHeader`, `DialogTitle`, `DialogDescription`, `DialogFooter` | `DialogContent` `variant`: `default`, `palette` | 512 px de ancho máximo; bajo 640 px se vuelve hoja inferior sola. Con cambios sin guardar, no cierra por clic afuera |
| `sheet` | `Sheet`, `SheetTrigger`, `SheetClose`, `SheetContent`, `SheetHeader`, `SheetBody`, `SheetFooter`, `SheetTitle`, `SheetDescription` | `SheetContent` `side`: `right`, `left`; 520 px de ancho máximo | Panel de propiedades bajo 1280 px, biblioteca dentro del editor |
| `tabs` | `Tabs`, `TabsList`, `TabsTrigger`, `TabsContent`, `SegmentedControl` | `SegmentedControl({ options, value, onValueChange, 'aria-label' })` | Tabs = secciones; segmentado = otra vista de lo mismo, con el valor en la URL |
| `table` | `Table`, `TableHeader`, `TableBody`, `TableRow`, `TableHead`, `TableCell`, `Unknown` | `TableHead` `numeric`, `sort`; `TableCell` `numeric`, `compact` | El link va en la primera celda y cubre la fila. `Unknown` = "—" |
| `empty-state` | `EmptyState` | `icon`, `title`, `description`, `action`, `variant`: `page`, `quiet`, `connect`, `filtered` | Una sola acción |
| `skeleton` | `Skeleton`, `TableSkeleton` | `TableSkeleton({ rows })` | Misma geometría que el contenido final. Sin spinners de página |
| `tooltip` | `Tooltip`, `TooltipProvider` | `label`, `shortcut`, `side` | 400 ms el primero |
| `avatar` | `Avatar`, `AgentAvatar`, `AvatarGroup`, `initialsOf` | `Avatar` `name`, `email`, `src`, `size` `xs…2xl`, `shape` | Personas círculo, negocios cuadrado, agentes tinta |
| `command` | `Command`, `CommandInput`, `CommandList`, `CommandEmpty`, `CommandGroup`, `CommandItem`, `CommandShortcut`, `CommandFooter` | — | Elegir pieza de Contenido, elegir asset por nombre |
| `sonner` | `Toaster` (lo monta el shell) | `toast()`, `toast.success`, `toast.error` de `sonner` | Reversible → "Deshacer" en el toast, sin diálogo |
| `charts`, `chart-format` | `Sparkline`, `LineChart`, `BarList`, `Delta`, `DATA_KIND_COLOR` | — | Studio casi no los usa |

Página: `Page({ narrow, full, className })`, `PageHeader({ title, description, actions, icon })` y
`Section({ title, count, action, bodyClassName })` viven en `src/app/(app)/_components/page-header`.
Toda página empieza con `Page`; el editor usa `full`.

`radix-ui` ya está instalado: `Slider`, `Popover`, `Switch`, `RadioGroup`, `ScrollArea`, `Separator`,
`Toggle` y `ContextMenu` **no** suman dependencias.

---

## 5. Estructura: dónde vive Studio

### 5.1 Contrato con el shell

```
┌ Barra lateral 248/56 ┬ Topbar 48 ───────────────────────────────────────────┐
│  (Business)          │ [Negocio ▾] / Marketing › Studio › 5 errores…        │  ← Business
│  Marketing           ├──────────────────────────────────────────────────────┤
│   …                  │                                                      │
│   Contenido          │   <Page> tu contenido </Page>                        │  ← vos
│   Studio  ◀          │   El <main> scrollea; el editor ocupa el alto        │
│                      │   disponible y scrollea adentro de sus zonas         │
└──────────────────────┴──────────────────────────────────────────────────────┘
```

| Tema | Qué hace Business | Qué hacés vos |
|---|---|---|
| Ítem de menú "Studio" en Marketing | Lo agrega, con su permiso y su flag | Nada. Sugerís el ícono (`PenTool`) |
| Negocio activo | Selector de la topbar | Recibís el `workspaceId` del host y lo mandás **explícito** en cada acción de creación |
| "Todos tus negocios" seleccionado | Ofrece la vista combinada en otras páginas | Studio necesita un negocio: "Elegí un negocio para ver sus proyectos" (`EmptyState page`) |
| Migas | El shell las arma; la última es el título del proyecto | Usás un shim `CrumbTitle` en el harness; MCE lo reemplaza |
| Harness | — | Un shell **falso** con estas medidas, marcado "Harness, no se entrega" |

### 5.2 Rutas

| Ruta | Pantalla | Render | Prioridad |
|---|---|---|---|
| `/marketing/studio` | Inicio: recientes, procesos activos, crear | Server | P0 |
| `/marketing/studio/proyectos?tipo=&estado=&q=` | Lista con filtros y cursor | Server | P0 (básica) |
| `/marketing/studio/[id]` | Editor según `kind` (carrusel, historias, reel) | Server + editor client | P0 carrusel, P1 resto |
| `/marketing/studio/biblioteca?tipo=` | Fotos, videos, audio, exports | Server | P1 |
| `/marketing/studio/procesos` | Procesos del motor | Server + polling | P1 |
| `/marketing/studio/publicaciones` | Publicaciones y su estado | Server | P1/P2 |

Navegación interna: `Tabs` como links debajo del `PageHeader` (Inicio · Proyectos · Biblioteca ·
Procesos · Publicaciones). Las secciones de una fase que no está lista **no se muestran**. El estado de
la vista (filtros, placa activa `?placa=3`) vive en la URL. Cada ruta trae `loading.tsx`, `error.tsx`
y maneja 404 y 403. Las rutas fijas (`proyectos`, `biblioteca`…) tienen prioridad sobre `[id]`; un `[id]`
que no es uuid responde 404.

### 5.3 Anchos

| Ancho | Comportamiento |
|---|---|
| ≥ 1280 | Editor completo: filmstrip + lienzo + panel de propiedades de 320 px |
| 1024–1279 | Editor: propiedades y borrador de IA como `Sheet` a la derecha |
| 768–1023 | Lectura + aprobar + exportar. Aviso: "Para editar, abrí este proyecto en una pantalla más grande" |
| < 768 | Igual, a una columna: placas con `scroll-snap`, acciones fijas abajo de 44 px. Subir fotos desde el celular sí funciona (biblioteca) |

Detalles de celular: campos a 16 px, objetivos de 44 px con 8 px de separación,
`env(safe-area-inset-bottom)` en barras fijas, `100dvh`, `touch-action: manipulation`.

---

## 6. Pantallas

### 6.1 Inicio

```
PageHeader  Studio                                                     [Nuevo proyecto ▾]
            Negocio Demo                                                 Carrusel
Inicio  Proyectos  Biblioteca  Procesos                                  Historias
──────────────────────────────────────────────                          Reel
┌ En proceso (1) ─────────────────────────────────────────────────────────────────┐
│ Reel · Cómo arranco el día     Renderizando  ▓▓▓▓▓▓░░░░ 55 %        [Cancelar]   │  solo si hay
└─────────────────────────────────────────────────────────────────────────────────┘
┌ Recientes ──────────────────────────────────────────────────────── Ver todos ────┐
│ ┌──────┐  ┌──────┐  ┌────┐  ┌────┐                                                │
│ │ 4:5  │  │ 4:5  │  │9:16│  │9:16│   tarjeta: miniatura real · título (2 líneas)  │
│ └──────┘  └──────┘  └────┘  └────┘   ● Carrusel · 8 placas · hace 2 h · avatar     │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### 6.2 Proyectos

```
PageHeader  Proyectos                                                  [Nuevo proyecto ▾]
[⌕ Buscar]  [Tipo: Carrusel ×] [Estado ▾]  Limpiar filtros            [Grilla | Lista]
PROYECTO                         TIPO         ESTADO        PIEZA              EDITADO
▣ 5 errores al empezar           ● Carrusel   ● Borrador    Lanzamiento dic    hace 2 h
▣ Un día en el taller            ● Historias  ● Listo       —                  ayer
                                                                 [Cargar más]
```

Estados del proyecto: Borrador `neutral` · Listo `info` · Exportado `success` · Archivado `outline`. "Marcar como listo"
es una acción del menú del proyecto; "Exportado" aparece solo; editar vuelve a Borrador.

**Crear** (diálogo): tipo (ya elegido en el menú) · título · formato 4:5 o 1:1 (solo carrusel) · pieza
de Contenido (opcional, combobox) · "Crear". Va directo al editor.

### 6.3 Editor de carrusel

```
┌ Barra del editor 48 ─────────────────────────────────────────────────────────────────────────┐
│ ‹  5 errores al empezar ▾   ● Guardado        ↶ ↷   67 % ▾      [✦ Pedir borrador] [Exportar] │
├ Placas 104 ┬ Lienzo (bg-muted) ──────────────────────────────────┬ Propiedades 320 ───────────┤
│ ┌────┐     │            ┌──────────────────────┐                 │ Texto                    ⋯ │
│ │ 1  │     │            │                      │                 │ Fuente   [Anton      ▾]   │
│ └────┘     │            │  5 ERRORES           │                 │ Tamaño   [ 96 ] ──●───    │
│ ┌────┐ ◀   │            │  AL *EMPEZAR*        │                 │ Color    [■ Paleta   ▾]   │
│ │ 2  │     │            │  ┌ ─ ─ ─ ─ ─ ─ ┐     │                 │ Alinear  [⇤|↔|⇥]          │
│ └────┘     │            │  │   foto      │     │                 │ Énfasis  [Color      ▾]   │
│ ┌────┐     │            │  └ ─ ─ ─ ─ ─ ─ ┘     │                 │────────────────────────────│
│ │ 3  │     │            └──────────────────────┘                 │ Capas                      │
│ └────┘     │                                                     │ ⠿ T  Título                │
│  [+]       │ ⚠ 1 aviso: el texto de la placa 2 se corta          │ ⠿ ▣  Foto del taller       │
│            │                                                     │ Placa · Estilo · Paleta    │
└────────────┴─────────────────────────────────────────────────────┴────────────────────────────┘
```

| Zona | Comportamiento |
|---|---|
| Guardado | Automático a los 1,5 s sin cambios y al salir. Estados: "Guardando…", "Guardado", "Sin guardar" (reintentar), "Hay una versión más nueva" (409 → diálogo: "Recargar" o "Copiar mi versión como proyecto nuevo"). Nunca pisa en silencio |
| Sin selección | El panel muestra propiedades de la **placa** (fondo, estilo, paleta, notas) |
| Avisos de QC | Lista con link a la placa y la capa. Nunca bloquean guardar. La severidad sale de `QC_SEVERITY` (kit): los `error` bloquean exportar (falta una imagen, placa vacía, carrusel con menos de 2 o más de 20 placas); los `warning` piden confirmar |
| Exportar | Diálogo: placas elegidas (todas), "JPEG para Instagram", progreso por placa, resultado con "Descargar", "Descargar ZIP" (P1) y caption con "Copiar" |
| Caption | Pestaña del panel: textarea con contador `0 / 2200` |

### 6.4 Editor de secuencia de historias

Igual que 6.3, con: páginas 9:16 · cada miniatura dice su **etapa** ("Gancho", "Historia", "Cierre") ·
guías de **zona segura** encendidas por defecto (250 px arriba, 340 px abajo) como línea punteada
`border-strong` con etiqueta "Acá tapa Instagram", nunca exportadas · aviso de sticker sugerido fuera
del lienzo: "Al publicar, agregá una encuesta acá. Instagram no permite agregarla desde afuera."

Crear secuencia en 3 pasos (diálogo): 1. objetivo (los de `STORY_OBJECTIVES`, con una línea de
explicación) → 2. etapas editables → 3. estilo y paleta. "Empezar en blanco" siempre disponible.

### 6.5 Editor de reel

```
┌ ‹  Cómo arranco el día ▾        Subir ─ Transcribir ─ [Revisar el corte] ─ Estilo ─ Render      ┐
├ Video ────────────────┬ Revisá el corte ──────────────────────────────────┬ Resumen ───────────┤
│  ┌─────────┐          │ ▶ 00:00  Hoy te muestro cómo arranco el día.       │ Original    1:11    │
│  │  9:16   │          │ ✕ 00:04  Hoy te muest… hoy te muestro     Retoma   │ Queda       0:48    │
│  │         │          │ ▶ 00:09  Primero, agua.                            │ Sacamos 6 frases    │
│  └─────────┘          │ ? 00:12  (murmullo)                       Revisar  │                     │
│  ▶ 00:09 / 01:11      │                                                    │ [Aprobar el corte]  │
├───────────────────────┴────────────────────────────────────────────────────┴────────────────────┤
│ Línea de tiempo ▁▂▅▇▃▁▂▅ ████░░████████░░░░██████                               [−] 100 % [+]     │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

| Paso | Pantalla | Detalle |
|---|---|---|
| 1 Subir | Zona de subida a todo el ancho | Tipos y tope visibles antes de elegir. Progreso real (bytes): "Subiendo… 42 %. No cierres esta pestaña". Aclará antes de elegir que el video se analiza y eso consume. Si el tope o el permiso lo frenan: motivo + "Analizar de nuevo", sin volver a subir. Opción "Ya viene editado" |
| 2 Transcribir | Fila de proceso con la etapa en palabras | "Leyendo el video…" → "Separando el audio…" → "Transcribiendo…". Se puede salir y volver |
| 3 Revisar el corte | Lista de frases (arriba) | Cada frase: escuchar, queda / sale, motivo como `Badge`. Las que salen van tachadas y en `subtle-foreground`. "Revisar" en `warning`. Cambiar una decisión es un clic o `Espacio` |
| 4 Estilo | 4 tarjetas: Básico, Básico con fotos, Cine, Charla limpia | Miniatura sintética, título del video, CTA, frase fija, música propia, fotos |
| 5 Render | Diálogo de confirmación con lo que se va a consumir, antes del clic final `[PENDIENTE: unidades y topes]` | Proceso → video final con "Descargar" y "Probar otro estilo" |

### 6.6 Biblioteca

```
PageHeader  Biblioteca                                                        [Subir]
[⌕ Buscar]  [Fotos | Videos | Audio | Exportados]
┌────┐ ┌────┐ ┌────┐ ┌────┐   miniatura cuadrada, `object-cover`, radio 8
│    │ │    │ │ ▶  │ │ !  │   video con duración · rechazado con motivo
└────┘ └────┘ └────┘ └────┘   selección múltiple → barra inferior: "3 elegidas · Archivar"
```

Arrastrar archivos a cualquier parte de la página también sube. Dentro del editor es un `Sheet` con la
misma grilla. Las miniaturas son versiones chicas, nunca el original.

### 6.7 Procesos y publicaciones

```
PROCESO                         PROYECTO              ESTADO              DURACIÓN   INICIO
Render · Básico                 Cómo arranco el día   ● Renderizando 55 % 1:20       hace 1 min  [Cancelar]
Transcripción                   Cómo arranco el día   ● Listo             0:31       hace 4 min
Render · Cine                   Taller                ● Falló             —          ayer        [Reintentar]
   El video no se pudo leer. Subilo de nuevo en MP4 o MOV.
```

| Estado del job | Texto | Tono |
|---|---|---|
| `queued` | En cola ("Empieza cuando termine el anterior") | `neutral` |
| `running` | En proceso + etapa | `info` |
| `succeeded` | Listo | `success` |
| `failed` | Falló + motivo en palabras | `danger` |
| `running` con cancelación pedida | Cancelando… (botón deshabilitado) | `neutral` |
| `canceled` | Cancelado | `outline` |
| `expired` | Tardó demasiado | `warning` |

Publicaciones: los estados exactos están en `PUBLICATION_STATUSES` (`kit/contracts/entities.ts`).
Mapealos así: todavía editable → `neutral`; esperando aprobación → `warning`; aprobada, programada o
en envío → `info`; publicada → `success` con link; falló → `danger` con motivo y qué hacer. La
aprobación muestra los archivos finales, la cuenta de destino, la fecha y el texto completo: eso exacto es lo que se
aprueba. Al editar caption o fecha después de pedir aprobación, avisá antes de guardar: "Vas a tener que pedir la
aprobación de nuevo".

### 6.8 Borrador de la IA dentro del editor

```
┌ Borrador de la IA ─────────────────────────── [✦ IA] ┐
┆ 8 placas · caption · 12 hashtags                      ┆   borde izquierdo punteado 2 px `ai`
┆ "Usé la foto del taller en la portada."               ┆
┆ ┌──┐┌──┐┌──┐┌──┐  vista previa de cada placa           ┆
┆                         [Descartar]  [Usar borrador]  ┆   Usar borrador = variant brand
└───────────────────────────────────────────────────────┘
```

| Momento | Qué se ve |
|---|---|
| Pedir | `Sheet` con instrucciones, texto base (opcional), cantidad de placas, objetivo y alcance ("Todo el proyecto" o "Solo esta placa"). Antes del botón, lo que consume |
| En curso | "Armando el borrador…" con `Skeleton` de las placas. El editor sigue usable |
| Propuesto | Panel de arriba. El documento **no cambió** |
| Aceptado | Se guarda como versión nueva, toast "Borrador aplicado · Deshacer", desaparece la señal |
| El documento cambió mientras tanto | "El proyecto cambió desde que pediste este borrador" + "Pedir de nuevo" |
| La IA no puede seguir | El texto de `STUDIO_AI_OUTCOME_ES` (kit) para cada estado + "Seguir a mano". "Probar de nuevo" solo si el kit dice `retry`. Nunca nombres un proveedor, una clave ni un plan |

### 6.9 Vacíos, carga y errores

| Caso | Qué mostrás |
|---|---|
| Sin proyectos | `EmptyState page`: "Todavía no hay proyectos" · "Creá un carrusel, una secuencia de historias o un reel." · "Nuevo proyecto" |
| Sin permiso para crear (viewer) | Igual, sin botón: "Pedile a una persona editora que cree el primero." |
| Filtros sin resultado | `EmptyState filtered`: "Ningún proyecto con estos filtros" · "Limpiar filtros" |
| Cargando lista / editor | `TableSkeleton` / skeleton de las tres zonas con su tamaño final |
| Error de una zona | "No pudimos cargar los proyectos" + "Reintentar"; el resto de la página sigue |
| 404 / 403 | Página del shell; nunca digas que el proyecto existe en otro negocio |
| Sin conexión en el editor | Barra `warning`: "Sin conexión. Tus cambios se guardan cuando vuelvas." Conservá los cambios en memoria; nunca en `localStorage` |
| Subida rechazada | En la misma tarjeta: motivo y "Elegir otro archivo" |

---

## 7. Primitivas nuevas de editor

Las genéricas (`Slider`, `Popover`, `Switch`, `Dropzone`) las proponés en
`business-module/src/shared/ui/` y MCE les hace una revisión de diseño aparte. Las de editor viven en
`business-module/src/app/(app)/marketing/studio/_components/`. Todas: `'use client'`, sin datos de
servidor, controladas (`value` + `onChange`), con `data-slot`, foco visible y test de teclado.

| Primitiva | Aspecto (tokens) | Comportamiento | Teclado | Accesibilidad |
|---|---|---|---|---|
| **Lienzo** (`StageCanvas`) | Fondo `bg-muted`; lámina con `shadow-card`. Selección: contorno 1,5 px `brand`, manijas 8 px `background` con ring `brand` | El `<canvas>` lo pinta `renderPage`; selección y manijas son una capa SVG/DOM encima. Pinta a `devicePixelRatio` (máx. 2), solo lo que cambió, con `requestAnimationFrame`. Guías al alinear: línea 1 px `brand`. Zoom 25–200 % y "Ajustar" | `Tab` recorre capas · flechas 1 px, `Shift`+flechas 10 px · `Enter` edita texto · `Esc` deselecciona · `Supr` quita · `Ctrl+D` duplica | `role="application"` con etiqueta; cada capa es un botón enfocable con nombre ("Texto: 5 errores"). Cambios avisados en una región `aria-live="polite"` |
| **Capas** (`LayerList`) | Filas 32 px, ícono del tipo, nombre, manija `GripVertical` | Seleccionar sincroniza con el lienzo. Reordenar = orden de pintado | Flechas mueven foco · `Alt+↑/↓` reordena | Lista con posición anunciada: "Título, 1 de 3" |
| **Propiedades** (`PropertiesPanel`) | 320 px, grupos `title-sm` separados por `border` | Muestra solo lo que aplica a la selección. Cambios en vivo; un paso de deshacer por gesto | Orden de Tab = orden visual | Cada campo con `Label`; unidades como sufijo |
| **Filmstrip** (`PageStrip`) | 104 px; miniatura radio 4; activa ring 2 px `brand`; número `caption` | Clic selecciona; arrastrar reordena; menú "Duplicar", "Mover antes/después", "Quitar". Miniaturas con render diferido (máx. 1 cada 200 ms) | Flechas · `Alt+flechas` reordena · `Supr` quita con "Deshacer" | `listbox`, `aria-selected`, "Placa 2 de 8" |
| **Reordenar** (todas las listas) | Elemento levantado: `shadow-float`, `scale(1.02)`, sin inclinación; hueco punteado `border-strong` | Umbral de 4 px para empezar; `Esc` cancela | `Espacio` levanta, flechas mueven, `Espacio` suelta | Anuncios de levantar, mover y soltar. Siempre hay menú "Mover" |
| **Línea de tiempo** (`Timeline`) | 72 px; onda `muted-foreground/40`; lo que queda `brand-soft`, lo que sale rayado `muted`, cabezal 1 px `foreground`; tiempo en mono | Clic posiciona; arrastrar un borde ajusta el corte con imán a palabras; zoom. La onda sale de picos precalculados, no de decodificar el audio en el navegador | `Espacio` reproduce · `J/K/L` · flechas ±1 cuadro · `Shift` ±1 s | Cabezal y bordes son `slider` con `aria-valuetext` "9,2 segundos" |
| **Color** (`ColorPicker`) | `Popover` 240 px: paleta de marca, paleta del estilo, recientes, campo hex | Por defecto solo muestra paletas; "Otro color" abre el campo. Avisa si el contraste con el fondo es menor a 4,5:1 (3:1 en texto grande) | Flechas por la grilla · `Enter` elige | Cada color con nombre y hex |
| **Slider** | Pista 4 px `secondary`, relleno `foreground`, perilla 14 px `background` ring `input` | Siempre con campo numérico al lado | Flechas paso 1, `Shift` paso 10, `Inicio`/`Fin` | Radix `Slider` + `aria-label` |
| **Dropzone** | Borde punteado 1 px `border-strong`, radio 12, `p-8`; archivo encima: `bg-brand-soft`, borde `brand` | Clic o arrastre; valida tipo y tamaño antes de subir (el servidor valida de nuevo); cola con progreso, cancelar y reintentar por archivo | Es un `button` | Estado por archivo en `aria-live` |

Deshacer: historial en memoria de 100 pasos, `Ctrl/Cmd+Z` y `Ctrl/Cmd+Shift+Z`, agrupado por gesto.
Los atajos no se disparan cuando el foco está en un campo de texto, y `Ctrl+K` es de Business: no lo uses.

**Componer, no inventar.** Antes de crear un componente: ¿sale combinando los de §4? Si no, ¿sale de
`radix-ui`? Recién después, uno nuevo. Librerías de arrastre, canvas o color: las elegís
vos con las reglas del master spec §18.1 y las registrás en `docs/integration/DECISIONS.md`.

---

## 8. Vara de calidad y QA visual

Objetivo de respuesta, medido en el equipo que declares en el reporte (procesador, memoria, navegador): mover una capa sostiene 60 cuadros por segundo con 20 placas y 10 capas por
placa; cambiar de placa tarda menos de 100 ms; el editor se puede usar antes de que carguen todas las fotos.

Playwright, en el harness, con fixtures del kit:

| Ancho | Capturas |
|---|---|
| **1440×900** | Inicio (con y sin proyectos), proyectos, editor de carrusel (sin selección, capa elegida, borrador de IA, conflicto de versión), historias con zona segura, reel (revisar el corte, estilo, proceso), biblioteca, procesos |
| **390×844** | Las mismas en lectura, exportar, subir fotos, hoja inferior abierta |
| Extra | 1440×900 en oscuro del editor y el inicio; movimiento reducido del editor |

Lista por captura:

- [ ] Sin scroll horizontal a 390 px.
- [ ] Foco visible en todo; `Esc` cierra y devuelve el foco.
- [ ] Texto chico con contraste ≥ 4,5:1; nada de estado solo por color.
- [ ] Como máximo un `display-*` y una sola acción principal.
- [ ] Skeleton con la misma geometría que el contenido (sin saltos).
- [ ] Títulos de 200 caracteres se truncan con `title` y no rompen nada.
- [ ] Lo propuesto por IA lleva la señal; lo aceptado ya no.
- [ ] Nada queda blanco o ilegible en oscuro.
- [ ] Voseo, sin exclamaciones, sin nombres técnicos.
- [ ] `axe` sin problemas serios ni críticos.

**Se rechaza si** aparece: piel propia de Studio, degradados decorativos, vidrio, sombras de color,
cajas de más de dos niveles, spinner de página completa, emojis, datos de ejemplo presentados como
reales, o modales para lo que resuelve un toast con "Deshacer".
