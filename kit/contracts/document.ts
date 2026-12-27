/**
 * StudioDocumentV1 — persisted model of a story sequence or a carousel (D4).
 * Contract v1.0.0 (2026-12-16).
 *
 * - Stored in `studio_projects.document` (jsonb) and validated with this schema on the SERVER on every
 *   write. The browser is never trusted.
 * - Rendered by a PURE renderer `renderPage(doc, page, assets, ctx2d)` (see ports.ts `PageRenderer`),
 *   usable in the browser now and in Node later.
 * - Coordinates are canvas pixels (origin top-left). Text never contains HTML; it is drawn on a canvas.
 */
import { z } from 'zod';
import { hexColorSchema, isoDateTimeSchema, uuidSchema } from './common';

export const STUDIO_DOC_SCHEMA = 'studio-doc@1' as const;

/** Max serialized size of a document (server-side check on `JSON.stringify(doc)` byte length). */
export const STUDIO_DOC_MAX_BYTES = 512 * 1024;

export const DOCUMENT_KINDS = ['story_sequence', 'carousel'] as const;
export type DocumentKind = (typeof DOCUMENT_KINDS)[number];

/** Allowed canvas sizes. Stories 9:16; carousels 4:5 or 1:1 (Instagram feed limits). */
export const CANVAS_SIZES = {
  story_9x16: { width: 1080, height: 1920 },
  carousel_4x5: { width: 1080, height: 1350 },
  carousel_1x1: { width: 1080, height: 1080 },
} as const;
export type CanvasSizeId = keyof typeof CANVAS_SIZES;

/** Style presets ported from the current Studio ("Impacto", "Suave"). */
export const STYLE_PRESETS = ['impacto', 'suave'] as const;
export type StylePreset = (typeof STYLE_PRESETS)[number];

/**
 * Fonts the renderer may use. Must be self-hosted with their licence files (no runtime Google CDN).
 * [PENDIENTE: lista final y verificación de licencias OFL por MCE]
 */
export const FONT_IDS = ['inter', 'montserrat', 'poppins', 'playfair_display', 'anton', 'nunito', 'dm_mono'] as const;
export type FontId = (typeof FONT_IDS)[number];

/** Story objectives (ids in English; UI labels in Spanish are the module's job). */
export const STORY_OBJECTIVES = ['journey', 'lifestyle', 'sell', 'launch', 'teach', 'community', 'other'] as const;
export type StoryObjective = (typeof STORY_OBJECTIVES)[number];

/** Instagram story stickers cannot be published through the API: this is only a hint for manual publishing. */
export const STICKER_HINTS = ['poll', 'question', 'slider', 'quiz', 'link'] as const;

const layerId = z.string().regex(/^[a-z0-9_-]{1,40}$/);
const coord = z.number().min(-4000).max(8000);
const size = z.number().min(1).max(8000);

const layerBase = {
  id: layerId,
  name: z.string().min(1).max(60),
  x: coord,
  y: coord,
  width: size,
  height: size,
  rotation: z.number().min(-180).max(180).default(0),
  opacity: z.number().min(0).max(1).default(1),
  locked: z.boolean().default(false),
  hidden: z.boolean().default(false),
};

/**
 * Text layer. Emphasis uses `*word*` markers inside `text` (same convention as the current renderer);
 * the renderer strips the markers and applies `emphasis`.
 */
export const textLayerSchema = z.strictObject({
  ...layerBase,
  type: z.literal('text'),
  role: z.enum(['title', 'body', 'cta', 'caption', 'label', 'counter']),
  text: z.string().min(1).max(2000),
  fontId: z.enum(FONT_IDS),
  fontSize: z.number().min(8).max(400),
  fontWeight: z.int().min(100).max(900),
  lineHeight: z.number().min(0.8).max(3),
  letterSpacingEm: z.number().min(-0.2).max(0.5).default(0),
  align: z.enum(['left', 'center', 'right']),
  color: hexColorSchema,
  /** `none`; `box` = one box behind the block; `line_boxes` = each line in its own box (Instagram-like). */
  background: z
    .strictObject({
      kind: z.enum(['none', 'box', 'line_boxes']),
      color: hexColorSchema,
      paddingPx: z.number().min(0).max(200),
      radiusPx: z.number().min(0).max(200),
    })
    .default({ kind: 'none', color: '#000000', paddingPx: 0, radiusPx: 0 }),
  emphasis: z
    .strictObject({ kind: z.enum(['color', 'box', 'underline']), color: hexColorSchema })
    .nullable()
    .default(null),
});

export const imageLayerSchema = z.strictObject({
  ...layerBase,
  type: z.literal('image'),
  /** `studio_assets.id` of kind `image`, same workspace (checked server-side). */
  assetId: uuidSchema,
  fit: z.enum(['cover', 'contain']),
  /** Normalized crop rectangle (0..1) applied before fitting. */
  crop: z
    .strictObject({ x: z.number().min(0).max(1), y: z.number().min(0).max(1), w: z.number().gt(0).max(1), h: z.number().gt(0).max(1) })
    .nullable()
    .default(null),
  overlay: z.strictObject({ color: hexColorSchema, opacity: z.number().min(0).max(1) }).nullable().default(null),
  filter: z.enum(['none', 'grayscale']).default('none'),
});

export const shapeLayerSchema = z.strictObject({
  ...layerBase,
  type: z.literal('shape'),
  shape: z.enum(['rect', 'ellipse', 'line']),
  fill: hexColorSchema.nullable(),
  stroke: z.strictObject({ color: hexColorSchema, widthPx: z.number().min(0.5).max(100) }).nullable().default(null),
  radiusPx: z.number().min(0).max(1000).default(0),
});

export const layerSchema = z.discriminatedUnion('type', [textLayerSchema, imageLayerSchema, shapeLayerSchema]);
export type Layer = z.infer<typeof layerSchema>;

export const pageBackgroundSchema = z.discriminatedUnion('kind', [
  z.strictObject({ kind: z.literal('color'), color: hexColorSchema }),
  z.strictObject({
    kind: z.literal('image'),
    assetId: uuidSchema,
    fit: z.enum(['cover', 'contain']),
    overlay: z.strictObject({ color: hexColorSchema, opacity: z.number().min(0).max(1) }).nullable(),
  }),
]);

export const pageSchema = z.strictObject({
  id: layerId,
  /** Sequence stage name (stories) or slide role (carousel). Free text, shown in the editor only. */
  stage: z.string().max(60).nullable().default(null),
  background: pageBackgroundSchema,
  /** Paint order: index 0 is painted first (bottom). */
  layers: z.array(layerSchema).max(50),
  stickerHint: z.enum(STICKER_HINTS).nullable().default(null),
  /** Editor-only notes; never rendered. */
  notes: z.string().max(1000).nullable().default(null),
});
export type StudioPage = z.infer<typeof pageSchema>;

export const studioDocumentV1Schema = z
  .strictObject({
    schema: z.literal(STUDIO_DOC_SCHEMA),
    kind: z.enum(DOCUMENT_KINDS),
    canvas: z.enum(['story_9x16', 'carousel_4x5', 'carousel_1x1']),
    preset: z.enum(STYLE_PRESETS),
    /** Palette id from the module's palette catalogue (e.g. the 8 two-box combinations), or 'brand'. */
    paletteId: z.string().regex(/^[a-z0-9_-]{1,40}$/),
    /** Which Brand DNA version the colors/fonts were taken from (null = no brand data yet). */
    brandSnapshot: z.strictObject({ version: z.int().min(1).nullable(), capturedAt: isoDateTimeSchema }),
    objective: z.enum(STORY_OBJECTIVES).nullable().default(null),
    pages: z.array(pageSchema).min(1).max(20),
    /** Post caption (carousel) incl. hashtags. Instagram caption limit is 2200 characters. */
    caption: z.string().max(2200).nullable().default(null),
  })
  .superRefine((doc, ctx) => {
    if (doc.kind === 'story_sequence' && doc.canvas !== 'story_9x16') {
      ctx.addIssue({ code: 'custom', path: ['canvas'], message: 'Story sequences use story_9x16' });
    }
    if (doc.kind === 'carousel' && doc.canvas === 'story_9x16') {
      ctx.addIssue({ code: 'custom', path: ['canvas'], message: 'Carousels use carousel_4x5 or carousel_1x1' });
    }
    const pageIds = new Set<string>();
    doc.pages.forEach((page, p) => {
      if (pageIds.has(page.id)) ctx.addIssue({ code: 'custom', path: ['pages', p, 'id'], message: 'Duplicate page id' });
      pageIds.add(page.id);
      const layerIds = new Set<string>();
      page.layers.forEach((layer, l) => {
        if (layerIds.has(layer.id)) {
          ctx.addIssue({ code: 'custom', path: ['pages', p, 'layers', l, 'id'], message: 'Duplicate layer id' });
        }
        layerIds.add(layer.id);
      });
    });
  });
export type StudioDocumentV1 = z.infer<typeof studioDocumentV1Schema>;

/** Every asset id referenced by a document (the server checks they all belong to the same workspace). */
export function referencedAssetIds(doc: StudioDocumentV1): string[] {
  const ids = new Set<string>();
  for (const page of doc.pages) {
    if (page.background.kind === 'image') ids.add(page.background.assetId);
    for (const layer of page.layers) if (layer.type === 'image') ids.add(layer.assetId);
  }
  return [...ids];
}

/**
 * Deterministic QC findings (D7): computed by code, never by an LLM in the MVP.
 * Severity is fixed per code: `error` blocks export; `warning` asks the person to confirm. Nothing blocks saving.
 */
export const QC_SEVERITY = {
  missing_asset: 'error',
  empty_page: 'error',
  /** Carousels only: Instagram needs at least 2 items (INSTAGRAM_LIMITS.carousel). */
  too_few_pages: 'error',
  too_many_pages: 'error',
  text_overflow: 'warning',
  low_contrast: 'warning',
  outside_safe_zone: 'warning',
  caption_too_long: 'warning',
  image_too_small: 'warning',
} as const satisfies Record<string, 'error' | 'warning'>;
export type QcCode = keyof typeof QC_SEVERITY;

export const qcFindingSchema = z.strictObject({
  code: z.enum(Object.keys(QC_SEVERITY) as [QcCode, ...QcCode[]]),
  severity: z.enum(['error', 'warning']),
  pageId: z.string().nullable(),
  layerId: z.string().nullable(),
  message: z.string().max(300),
});
export type QcFinding = z.infer<typeof qcFindingSchema>;

/** Story safe zones (px from top/bottom on a 1080x1920 canvas), ported from the current renderer. */
export const STORY_SAFE_ZONE = { topPx: 250, bottomPx: 340 } as const;
