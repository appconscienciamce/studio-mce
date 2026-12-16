/**
 * Studio AI contract (D7). Contract v1.0.0 (2026-12-16).
 *
 * You write AGENT SPECS (instructions + schemas + prompt builder + deterministic post-validation).
 * Business's agent runtime runs them: budget gate, idempotency, provider keys, model choice by tier,
 * retries on schema errors, usage ledger, audit, and turning the output into a proposal of kind
 * `studio_draft` that a person accepts or discards.
 *
 * You NEVER: hold provider keys, name model ids, call a provider SDK, call a model from the browser,
 * let an agent publish, spend on media jobs, or write a Studio table directly.
 */
import { z } from 'zod';
import { uuidSchema } from './common';
import type { WsPermission } from './access';
import { STORY_OBJECTIVES, STYLE_PRESETS, studioDocumentV1Schema } from './document';
import { CUT_REASONS, edlV1Schema, reelEditV1Schema } from './reel';

/** Business maps tiers to concrete models. `deep` = quality, `fast` = cheap. */
export type ModelTier = 'deep' | 'fast';

export const STUDIO_AGENT_KEYS = ['studio_planner', 'reel_editor'] as const;
export type StudioAgentKey = (typeof STUDIO_AGENT_KEYS)[number];

// ---- studio_planner ---------------------------------------------------------------------------

export const plannerInputSchema = z.strictObject({
  projectId: uuidSchema,
  kind: z.enum(['story_sequence', 'carousel']),
  /** What the person typed in the AI panel. Trusted as a request, but still length-capped. */
  instructions: z.string().trim().min(1).max(2000),
  /** Source text (idea, script or a transcript excerpt). UNTRUSTED: wrapped before the call. */
  sourceText: z.string().max(20000).nullable(),
  objective: z.enum(STORY_OBJECTIVES).nullable(),
  pageCount: z.strictObject({ min: z.int().min(1).max(20), max: z.int().min(1).max(20) }),
  preset: z.enum(STYLE_PRESETS).nullable(),
  /** Assets the person allowed the planner to use. Descriptions are UNTRUSTED. */
  assets: z
    .array(
      z.strictObject({
        assetId: uuidSchema,
        kind: z.enum(['image']),
        width: z.int().min(1),
        height: z.int().min(1),
        description: z.string().max(300).nullable(),
      }),
    )
    .max(40),
  /** Scope of the request: whole document, or rewrite one page with the others as context ("Rehacer"). */
  scope: z.discriminatedUnion('kind', [
    z.strictObject({ kind: z.literal('document') }),
    z.strictObject({ kind: z.literal('page'), pageId: z.string().regex(/^[a-z0-9_-]{1,40}$/), baseVersion: z.int().min(1) }),
  ]),
});
export type PlannerInput = z.infer<typeof plannerInputSchema>;

/**
 * The model returns a SEMANTIC plan; deterministic code (`buildDocumentFromPlan`, yours) turns it into a
 * StudioDocumentV1 with the renderer's layout rules. The model never outputs coordinates.
 */
export const plannerOutputSchema = z.strictObject({
  pages: z
    .array(
      z.strictObject({
        stage: z.string().max(60).nullable(),
        layout: z.enum(['cover', 'statement', 'list', 'quote', 'photo_caption', 'cta']),
        title: z.string().max(160),
        /** May contain `*word*` emphasis markers. */
        body: z.string().max(600).nullable(),
        cta: z.string().max(80).nullable(),
        imageAssetId: uuidSchema.nullable(),
        stickerHint: z.enum(['poll', 'question', 'slider', 'quiz', 'link']).nullable(),
      }),
    )
    .min(1)
    .max(20),
  caption: z.string().max(2200).nullable(),
  hashtags: z.array(z.string().regex(/^#[\p{L}\p{N}_]{1,60}$/u)).max(30),
  preset: z.enum(STYLE_PRESETS),
  paletteId: z.string().regex(/^[a-z0-9_-]{1,40}$/),
  notes: z.string().max(600).nullable(),
});
export type PlannerOutput = z.infer<typeof plannerOutputSchema>;

// ---- reel_editor ------------------------------------------------------------------------------

export const reelEditorInputSchema = z.strictObject({
  projectId: uuidSchema,
  /** Traceability only: the agent cannot open it. The text travels in `phrases`. */
  transcriptAssetId: uuidSchema,
  /** Number of words in the transcript: upper bound for `emphasisWordIndexes`. */
  wordCount: z.int().min(0).max(60000),
  /** Built by the module from TranscriptV1. `text` is UNTRUSTED: wrap it. `wordStart` maps words to indexes. */
  phrases: z
    .array(
      z.strictObject({
        id: z.string().regex(/^p[0-9]{1,5}$/),
        text: z.string().max(2000),
        wordStart: z.int().min(0),
        startMs: z.int().min(0),
        endMs: z.int().min(0),
      }),
    )
    .max(5000),
  /** Deterministic rough cut from the engine; the agent refines it. */
  roughCut: edlV1Schema,
  brief: z.string().max(1200).nullable(),
  photos: z.array(z.strictObject({ assetId: uuidSchema, description: z.string().max(300).nullable() })).max(60),
});
export type ReelEditorInput = z.infer<typeof reelEditorInputSchema>;

/**
 * `postValidate` drops: a `phraseId` that is not in `phrases`, an emphasis index >= `wordCount`, a photo that is not
 * in `photos`, a placement outside the kept range.
 */
export const reelEditorOutputSchema = z.strictObject({
  decisions: z
    .array(
      z.strictObject({
        phraseId: z.string().regex(/^p[0-9]{1,5}$/),
        verdict: z.enum(['keep', 'drop', 'review']),
        reason: z.enum(CUT_REASONS).nullable(),
      }),
    )
    .max(5000),
  emphasisWordIndexes: z.array(z.int().min(0)).max(2000),
  photoPlacements: z.array(z.strictObject({ assetId: uuidSchema, atMs: z.int().min(0), durationMs: z.int().min(300).max(15000) })).max(60),
  title: z.string().max(140).nullable(),
  notes: z.string().max(600).nullable(),
});
export type ReelEditorOutput = z.infer<typeof reelEditorOutputSchema>;

// ---- proposal payload -------------------------------------------------------------------------

/**
 * Payload of a proposal of kind `studio_draft` (PROPOSED kind; Business adds it). Shown inline in the
 * editor with Aceptar / Descartar and also listed in Bandeja. Accepting saves a NEW document version
 * with `expectedVersion = baseVersion` (409 if somebody saved in between: the editor shows a merge prompt).
 */
export const studioDraftPayloadSchema = z.discriminatedUnion('target', [
  z.strictObject({
    target: z.literal('document'),
    projectId: uuidSchema,
    baseVersion: z.int().min(1),
    document: studioDocumentV1Schema,
    notes: z.string().max(600).nullable(),
  }),
  z.strictObject({
    target: z.literal('reel_edit'),
    projectId: uuidSchema,
    baseVersion: z.int().min(1),
    reelEdit: reelEditV1Schema,
    notes: z.string().max(600).nullable(),
  }),
]);
export type StudioDraftPayload = z.infer<typeof studioDraftPayloadSchema>;

// ---- agent spec (what you deliver per agent) --------------------------------------------------

export interface AgentPromptContext {
  /**
   * Business's single text rendering of the brand (see ports.ts BrandContext.renderedText). People of the business
   * edit it, so it is LOWER TRUST: wrap it (`kind: 'brand'`) and never place it in the system prompt.
   */
  brandText: string;
  /** Wraps untrusted text in delimiters (see untrusted.ts). Use it for EVERY external string. */
  wrapUntrusted: (source: { id: string; kind: string; text: string }) => string;
}

export interface StudioAgentSpec<I, O> {
  key: StudioAgentKey;
  /** Semver, stored with every run. Bump on any prompt or schema change. */
  version: string;
  purpose: string;
  model: { tier: ModelTier };
  input: z.ZodType<I>;
  output: z.ZodType<O>;
  /** Ceiling intersected with the human's permissions. Never `studio:publish`. */
  permissions: readonly WsPermission[];
  produces: readonly ['studio_draft'];
  maxOutputTokens: number;
  /** Instructions live in `agents/<key>/instructions.md` (Spanish or English, no third-party branding). */
  buildPrompt(input: I, ctx: AgentPromptContext): { system: string; prompt: string };
  /** Deterministic business rules after zod: drop invalid items, never invent ids. */
  postValidate(output: O, input: I): { output: O; dropped: string[] };
}

/**
 * Outcome reported back to the module by Business's runtime (via the StudioAi port).
 * `blocked_credentials`, `blocked_credits` and `provider_unavailable` exist so the UI is ready for any way MCE
 * decides to fund AI. Studio never learns which provider, key or plan is behind them, and never shows `reason`.
 */
export type StudioAiOutcome =
  | { status: 'proposed'; runId: string; proposalId: string; payload: StudioDraftPayload }
  | { status: 'in_progress'; runId: string }
  | {
      status: 'skipped_budget' | 'paused' | 'disabled' | 'blocked_credentials' | 'blocked_credits' | 'provider_unavailable' | 'failed';
      runId: string | null;
      /** Stable English text for logs. Not for the UI. */
      reason: string;
    };

/** UI copy per non-successful outcome. `retry` = offer "Probar de nuevo". Editing by hand always stays available. */
export const STUDIO_AI_OUTCOME_ES: Readonly<Record<Exclude<StudioAiOutcome['status'], 'proposed' | 'in_progress'>, { text: string; retry: boolean }>> = {
  skipped_budget: { text: 'Este negocio ya usó la IA de este mes.', retry: false },
  paused: { text: 'La IA está en pausa.', retry: false },
  disabled: { text: 'La IA no está activada para este negocio.', retry: false },
  blocked_credentials: { text: 'La IA de este negocio no está disponible. Avisale a una persona admin.', retry: false },
  blocked_credits: { text: 'La IA de este negocio no está disponible. Avisale a una persona admin.', retry: false },
  provider_unavailable: { text: 'La IA no responde en este momento. Probá en unos minutos.', retry: true },
  failed: { text: 'La IA no pudo terminar. Probá de nuevo.', retry: true },
};
