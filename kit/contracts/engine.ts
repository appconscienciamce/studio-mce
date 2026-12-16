/**
 * studio-engine contract (D3): runtime-agnostic, secret-free media worker.
 * Contract v1.0.0 (2026-12-16). Mirrors kit/engine/job.schema.json and events.schema.json.
 *
 *   studio-engine run --job <job.json> --workdir <dir>
 *
 * - Reads EngineJobV1 from <job.json>. Downloads each input from its short-lived signed URL into
 *   <workdir>/in/<name>. Writes outputs ONLY to <workdir>/out/. Emits NDJSON events on stdout.
 * - Exit codes: 0 ok, 1 bug, 2 retryable failure, 3 not retryable (bad input), 4 canceled. The exit code of
 *   each error code is fixed by ENGINE_ERROR_POLICY. The engine never retries by itself.
 * - `source.*` / `audio.*` / `music.*` mean: exactly ONE input whose name starts with that prefix. Zero (when
 *   required) or more than one -> `invalid_input`.
 * - Holds NO secrets, NO database access, NO outbound network except fetching its input URLs
 *   (host allowlist). Never logs user content or personal data.
 */
import { z } from 'zod';
import { sha256Schema, uuidSchema } from './common';
import { edlV1Schema, REEL_STYLES } from './reel';

export const ENGINE_JOB_SCHEMA = 'studio-engine/job@1' as const;

export const ENGINE_EXIT = { ok: 0, bug: 1, retryable: 2, invalidInput: 3, canceled: 4 } as const;

/** MVP kinds. `transcribe_local` is the optional CPU fallback, enabled only behind a flag. */
export const ENGINE_JOB_KINDS = ['probe', 'extract_audio', 'rough_cut', 'render_reel', 'thumbnail', 'transcribe_local'] as const;
export type EngineJobKind = (typeof ENGINE_JOB_KINDS)[number];

/** Plain file name: no separators, never `.` or `..`. */
export const engineFileNameSchema = z.string().regex(/^(?!\.{1,2}$)[a-z0-9_.-]{1,64}$/);
const fileName = engineFileNameSchema;

export const engineInputSchema = z.strictObject({
  /** File name inside <workdir>/in/. Stable names per kind (see params docs below). */
  name: fileName,
  /** Short-lived signed GET URL created by Business. https only; host must be in the allowlist. */
  url: z.url({ protocol: /^https$/ }),
  contentType: z.string().min(3).max(100),
  sizeBytes: z.int().min(1),
  sha256: sha256Schema.optional(),
});

export const engineLimitsSchema = z.strictObject({
  maxSeconds: z.int().min(5).max(3600),
  maxOutputBytes: z.int().min(1),
  maxInputBytes: z.int().min(1),
});

// ---- params per kind ---------------------------------------------------------------------------

/** probe: inputs [source]; outputs probe.json (ProbeReportV1) + thumb.jpg. */
export const probeParamsSchema = z.strictObject({ thumbnailAtMs: z.int().min(0).default(1000), thumbnailWidth: z.int().min(64).max(1080).default(360) });

/** extract_audio: inputs [source]; outputs audio.flac|audio.mp3 (16 kHz mono by default). */
export const extractAudioParamsSchema = z.strictObject({
  format: z.enum(['flac', 'mp3']).default('flac'),
  sampleRate: z.union([z.literal(16000), z.literal(48000)]).default(16000),
  channels: z.union([z.literal(1), z.literal(2)]).default(1),
});

/** rough_cut: inputs [transcript.json, source? (only when gazeDetection)]; outputs edl.json (EdlV1). */
export const roughCutParamsSchema = z.strictObject({
  silenceMinMs: z.int().min(150).max(3000).default(450),
  retakeDetection: z.boolean().default(true),
  gazeDetection: z.boolean().default(false),
  /** "Mi video ya viene editado": keep everything, only trim leading/trailing silence. */
  respectExistingEdit: z.boolean().default(false),
});

/**
 * render_reel: inputs [source, transcript.json, edl.json (unless params.edl), music?, photo_<n>.jpg...];
 * outputs final.mp4 (H.264/AAC, 1080x1920, 30 fps, faststart) + cover.jpg.
 */
export const renderReelParamsSchema = z.strictObject({
  style: z.enum(REEL_STYLES),
  title: z.string().max(140).nullable(),
  cta: z.string().max(80).nullable(),
  fixedPhrase: z.string().max(140).nullable(),
  captions: z.strictObject({ enabled: z.boolean(), emphasisWordIndexes: z.array(z.int().min(0)).max(2000) }),
  music: z.strictObject({ input: fileName, level: z.enum(['soft', 'medium', 'strong']) }).nullable(),
  photos: z.array(z.strictObject({ input: fileName, atMs: z.int().min(0), durationMs: z.int().min(300).max(15000) })).max(60),
  /** Optional inline EDL (otherwise read from edl.json input). */
  edl: edlV1Schema.optional(),
});

/** thumbnail: inputs [source]; outputs thumb.jpg. */
export const thumbnailParamsSchema = z.strictObject({ atMs: z.int().min(0), width: z.int().min(64).max(1080) });

/** transcribe_local (flagged fallback): inputs [audio]; outputs transcript.json (TranscriptV1, source engine_local). */
export const transcribeLocalParamsSchema = z.strictObject({ language: z.string().regex(/^[a-z]{2}$/).default('es') });

const jobBase = {
  schema: z.literal(ENGINE_JOB_SCHEMA),
  jobId: uuidSchema,
  inputs: z.array(engineInputSchema).min(1).max(80),
  limits: engineLimitsSchema,
};

export const engineJobV1Schema = z.discriminatedUnion('kind', [
  z.strictObject({ ...jobBase, kind: z.literal('probe'), params: probeParamsSchema }),
  z.strictObject({ ...jobBase, kind: z.literal('extract_audio'), params: extractAudioParamsSchema }),
  z.strictObject({ ...jobBase, kind: z.literal('rough_cut'), params: roughCutParamsSchema }),
  z.strictObject({ ...jobBase, kind: z.literal('render_reel'), params: renderReelParamsSchema }),
  z.strictObject({ ...jobBase, kind: z.literal('thumbnail'), params: thumbnailParamsSchema }),
  z.strictObject({ ...jobBase, kind: z.literal('transcribe_local'), params: transcribeLocalParamsSchema }),
]);
export type EngineJobV1 = z.infer<typeof engineJobV1Schema>;

// ---- events (NDJSON on stdout, one JSON object per line) ---------------------------------------

export const ENGINE_ERROR_CODES = [
  'invalid_input',
  'input_fetch_failed',
  'input_too_large',
  'unsupported_media',
  'decode_failed',
  'media_too_long',
  'timeout',
  'output_too_large',
  'resource_exhausted',
  'canceled',
  'internal',
] as const;
export type EngineErrorCode = (typeof ENGINE_ERROR_CODES)[number];

/**
 * One row per error code: process exit code, value of `retryable` in the event, and how many times the MODULE
 * may dispatch the job again (always bounded by `max_attempts`). `canceled` without a cancel request in the DB
 * means the platform stopped the process: the wrapper reports it as `runner_error` (retryable).
 */
export const ENGINE_ERROR_POLICY: Readonly<Record<EngineErrorCode, { exit: 1 | 2 | 3 | 4; retryable: boolean; maxRetries: 0 | 1 | 2 }>> = {
  input_fetch_failed: { exit: 2, retryable: true, maxRetries: 2 },
  resource_exhausted: { exit: 2, retryable: true, maxRetries: 1 },
  timeout: { exit: 2, retryable: true, maxRetries: 1 },
  invalid_input: { exit: 3, retryable: false, maxRetries: 0 },
  input_too_large: { exit: 3, retryable: false, maxRetries: 0 },
  unsupported_media: { exit: 3, retryable: false, maxRetries: 0 },
  decode_failed: { exit: 3, retryable: false, maxRetries: 0 },
  media_too_long: { exit: 3, retryable: false, maxRetries: 0 },
  output_too_large: { exit: 3, retryable: false, maxRetries: 0 },
  canceled: { exit: 4, retryable: false, maxRetries: 0 },
  internal: { exit: 1, retryable: false, maxRetries: 0 },
};

export const engineOutputSchema = z.strictObject({
  name: fileName,
  /** Path relative to <workdir>, always under out/. */
  path: z.string().regex(/^out\/(?!\.{1,2}$)[a-z0-9_.-]{1,64}$/),
  contentType: z.string().min(3).max(100),
  sizeBytes: z.int().min(1),
  sha256: sha256Schema,
  width: z.int().min(1).optional(),
  height: z.int().min(1).optional(),
  durationMs: z.int().min(0).optional(),
});

export const engineEventSchema = z
  .discriminatedUnion('type', [
  z.strictObject({ type: z.literal('progress'), pct: z.number().min(0).max(100), stage: z.string().regex(/^[a-z_]{1,40}$/) }),
  /** Operational logs only: no transcript text, no file names from users, no personal data. */
  z.strictObject({ type: z.literal('log'), level: z.enum(['debug', 'info', 'warn', 'error']), message: z.string().max(500) }),
  z.strictObject({
    type: z.literal('result'),
    outputs: z.array(engineOutputSchema).min(1).max(20),
    metrics: z.strictObject({ cpuSeconds: z.number().min(0), wallSeconds: z.number().min(0) }),
  }),
  z.strictObject({ type: z.literal('error'), code: z.enum(ENGINE_ERROR_CODES), message: z.string().max(500), retryable: z.boolean() }),
])
  .superRefine((e, ctx) => {
    if (e.type === 'error' && e.retryable !== ENGINE_ERROR_POLICY[e.code].retryable) {
      ctx.addIssue({ code: 'custom', path: ['retryable'], message: 'retryable must match ENGINE_ERROR_POLICY' });
    }
  });
export type EngineEvent = z.infer<typeof engineEventSchema>;

/** probe.json written by the `probe` kind. */
export const probeReportV1Schema = z.strictObject({
  schema: z.literal('studio-probe@1'),
  container: z.string().max(40),
  durationMs: z.int().min(0),
  sizeBytes: z.int().min(1),
  video: z
    .strictObject({ codec: z.string().max(40), width: z.int().min(1), height: z.int().min(1), fps: z.number().min(0), rotation: z.int() })
    .nullable(),
  audio: z.strictObject({ codec: z.string().max(40), sampleRate: z.int().min(1), channels: z.int().min(1) }).nullable(),
});
export type ProbeReportV1 = z.infer<typeof probeReportV1Schema>;

/**
 * Stages the UI may show (Spanish labels are the module's job). The engine emits all but `uploading`,
 * which the Business wrapper writes while it moves outputs to file storage.
 */
export const ENGINE_STAGES = ['fetching', 'probing', 'extracting_audio', 'transcribing', 'cutting', 'rendering', 'encoding', 'uploading'] as const;
