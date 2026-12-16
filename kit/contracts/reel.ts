/**
 * Reels: transcript, edit decision list (EDL) and the reel project document.
 * Contract v1.0.0 (2026-12-16).
 *
 * Flow (slice 4): probe -> extract_audio -> transcript (Business wrapper with a provider, or the engine's
 * local fallback behind a flag) -> rough_cut (engine, deterministic) -> reel_editor (AI, proposal) ->
 * human review ("Revisá el corte") -> render_reel (engine) -> export.
 *
 * Transcript text is UNTRUSTED data (it comes from what someone said on camera). It is never
 * interpreted as instructions and is wrapped before any model call (see untrusted.ts).
 */
import { z } from 'zod';
import { uuidSchema } from './common';

export const TRANSCRIPT_SCHEMA = 'studio-transcript@1' as const;
export const EDL_SCHEMA = 'studio-edl@1' as const;
export const REEL_EDIT_SCHEMA = 'studio-reel@1' as const;

const ms = z.int().min(0).max(4 * 60 * 60 * 1000);

/** Word-level transcript. Stored as a `studio_assets` row of kind `transcript` (JSON file). */
export const transcriptV1Schema = z
  .strictObject({
    schema: z.literal(TRANSCRIPT_SCHEMA),
    /** ISO-639-1, e.g. "es". */
    language: z.string().regex(/^[a-z]{2}$/),
    durationMs: ms,
    /** Who produced it: provider tier or local fallback. Never a model id or a key. */
    source: z.enum(['provider', 'engine_local']),
    words: z
      .array(
        z.strictObject({
          text: z.string().min(1).max(100),
          startMs: ms,
          endMs: ms,
          confidence: z.number().min(0).max(1).nullable().default(null),
        }),
      )
      .max(60000),
    /** Phrases: contiguous word ranges, used by the cut review screen. */
    phrases: z
      .array(z.strictObject({ id: z.string().regex(/^p[0-9]{1,5}$/), wordStart: z.int().min(0), wordEnd: z.int().min(0) }))
      .max(5000),
  })
  .superRefine((t, ctx) => {
    t.words.forEach((w, i) => {
      if (w.endMs < w.startMs) ctx.addIssue({ code: 'custom', path: ['words', i], message: 'endMs < startMs' });
    });
    t.phrases.forEach((p, i) => {
      if (p.wordEnd < p.wordStart || p.wordEnd >= t.words.length) {
        ctx.addIssue({ code: 'custom', path: ['phrases', i], message: 'Phrase out of range' });
      }
    });
  });
export type TranscriptV1 = z.infer<typeof transcriptV1Schema>;

/** Why a phrase is dropped or flagged (ported from the current cut rules). */
export const CUT_REASONS = ['retake', 'silence', 'off_camera', 'mumble', 'gaze_off_script', 'manual', 'ai_suggestion'] as const;

/** Edit decision list. Produced by `rough_cut` (deterministic) and refined by `reel_editor` (AI) and the person. */
export const edlV1Schema = z
  .strictObject({
    schema: z.literal(EDL_SCHEMA),
    sourceDurationMs: ms,
    decisions: z
      .array(
        z.strictObject({
          phraseId: z.string().regex(/^p[0-9]{1,5}$/),
          startMs: ms,
          endMs: ms,
          verdict: z.enum(['keep', 'drop', 'review']),
          reason: z.enum(CUT_REASONS).nullable(),
        }),
      )
      .max(5000),
    /** Ordered kept ranges actually rendered (derived from decisions; recomputed server-side). */
    clips: z.array(z.strictObject({ inMs: ms, outMs: ms })).max(5000),
  })
  .superRefine((e, ctx) => {
    let last = -1;
    e.clips.forEach((c, i) => {
      if (c.outMs <= c.inMs) ctx.addIssue({ code: 'custom', path: ['clips', i], message: 'Empty clip' });
      if (c.inMs < last) ctx.addIssue({ code: 'custom', path: ['clips', i], message: 'Clips must be ordered and not overlap' });
      last = c.outMs;
    });
  });
export type EdlV1 = z.infer<typeof edlV1Schema>;

/** MVP reel styles (D11). Spanish labels: Básico, Básico con fotos, Cine, Charla limpia. */
export const REEL_STYLES = ['basic', 'basic_photos', 'cinema', 'clean_talk'] as const;
export type ReelStyle = (typeof REEL_STYLES)[number];

/** Persisted document of a `reel` project (`studio_projects.document`). */
export const reelEditV1Schema = z.strictObject({
  schema: z.literal(REEL_EDIT_SCHEMA),
  sourceAssetId: uuidSchema,
  transcriptAssetId: uuidSchema.nullable(),
  edl: edlV1Schema.nullable(),
  style: z.strictObject({
    id: z.enum(REEL_STYLES),
    title: z.string().max(140).nullable().default(null),
    cta: z.string().max(80).nullable().default(null),
    /** Fixed phrase shown by the `cinema` style. */
    fixedPhrase: z.string().max(140).nullable().default(null),
  }),
  captions: z.strictObject({
    enabled: z.boolean(),
    /** Word indexes (into the transcript) to emphasize. */
    emphasisWordIndexes: z.array(z.int().min(0)).max(2000).default([]),
  }),
  music: z.strictObject({ assetId: uuidSchema, level: z.enum(['soft', 'medium', 'strong']) }).nullable().default(null),
  photos: z
    .array(z.strictObject({ assetId: uuidSchema, atMs: ms, durationMs: z.int().min(300).max(15000) }))
    .max(60)
    .default([]),
  /** Never changes in the MVP: vertical 1080x1920, 30 fps, H.264/AAC. */
  output: z.strictObject({ width: z.literal(1080), height: z.literal(1920), fps: z.literal(30) }),
});
export type ReelEditV1 = z.infer<typeof reelEditV1Schema>;
