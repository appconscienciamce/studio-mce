/**
 * Studio entities as the module returns them (camelCase DTOs of the `studio_*` tables, D5),
 * their state machines and the module's use-case inputs.
 * Contract v1.0.0 (2026-12-16).
 */
import { z } from 'zod';
import { idempotencyKeySchema, isoDateTimeSchema, uuidSchema } from './common';
import { studioDocumentV1Schema } from './document';
import { ENGINE_JOB_KINDS, engineFileNameSchema } from './engine';
import { reelEditV1Schema } from './reel';

// ---- projects ---------------------------------------------------------------------------------

export const PROJECT_KINDS = ['story_sequence', 'carousel', 'reel'] as const;
export type ProjectKind = (typeof PROJECT_KINDS)[number];

export const PROJECT_STATUSES = ['draft', 'ready', 'exported', 'archived'] as const;
export type ProjectStatus = (typeof PROJECT_STATUSES)[number];

/**
 * draft -> ready: `setProjectReady` (a person). ready -> exported: automatic, when every page of the CURRENT
 * document version has an export (or the reel render of that version succeeded). ready/exported -> draft:
 * automatic on every saved change. Any -> archived: `archiveProject`.
 */
export const PROJECT_TRANSITIONS: Readonly<Record<ProjectStatus, readonly ProjectStatus[]>> = {
  draft: ['ready', 'archived'],
  ready: ['draft', 'exported', 'archived'],
  exported: ['draft', 'archived'],
  archived: [], // no physical deletes; archived is terminal in the MVP
};

export interface StudioProject {
  id: string;
  workspaceId: string;
  kind: ProjectKind;
  title: string;
  status: ProjectStatus;
  contentPieceId: string | null;
  /** StudioDocumentV1 for story_sequence/carousel; ReelEditV1 (or null before the first upload) for reel. */
  document: unknown;
  documentVersion: number;
  createdByUserId: string;
  updatedByUserId: string;
  archivedAt: string | null;
  createdAt: string;
  updatedAt: string;
}

export type StudioProjectSummary = Omit<StudioProject, 'document'> & { coverAssetId: string | null; pageCount: number | null };

// ---- assets -----------------------------------------------------------------------------------

/** `edl` and `transcript` are JSON files; `render` is a finished MP4. */
export const ASSET_KINDS = ['image', 'video', 'audio', 'subtitle', 'transcript', 'edl', 'render'] as const;
export type AssetKind = (typeof ASSET_KINDS)[number];
export const ASSET_ORIGINS = ['upload', 'export', 'engine', 'ai'] as const;
export type AssetOrigin = (typeof ASSET_ORIGINS)[number];
export const ASSET_STATUSES = ['pending', 'ready', 'rejected'] as const;

export interface StudioAsset {
  id: string;
  workspaceId: string;
  projectId: string | null;
  storedFileId: string;
  kind: AssetKind;
  origin: AssetOrigin;
  status: (typeof ASSET_STATUSES)[number];
  contentType: string;
  sizeBytes: number;
  width: number | null;
  height: number | null;
  durationMs: number | null;
  sha256: string | null;
  sourceJobId: string | null;
  /** Small, typed per kind; never user secrets. Max 16 KB serialized. */
  metadata: Record<string, unknown>;
  createdByUserId: string | null;
  archivedAt: string | null;
  createdAt: string;
}

/**
 * Accepted MIME types for `stored_files.purpose = 'studio_media'` (PROPOSED; Business adds them).
 * Validation is by MAGIC BYTES on the server, never by file name or the browser's claim.
 */
export const STUDIO_MEDIA_TYPES = {
  image: ['image/jpeg', 'image/png', 'image/webp'],
  video: ['video/mp4', 'video/quicktime', 'video/webm'],
  audio: ['audio/mpeg', 'audio/mp4', 'audio/wav', 'audio/aac', 'audio/ogg', 'audio/flac'],
  data: ['application/json', 'text/vtt'],
} as const;

/**
 * Working caps for development. [PENDIENTE: valores finales los fija MCE]. Keep them as configuration,
 * never hard-coded in more than one place.
 */
export const STUDIO_MEDIA_CAPS_DEV = {
  rawVideoMaxBytes: 2 * 1024 * 1024 * 1024,
  rawVideoMaxDurationMs: 20 * 60 * 1000,
  /** 25 MB: current file cap in Business. */
  imageMaxBytes: 25 * 1024 * 1024,
  imageMaxPixels: 50_000_000,
  audioMaxBytes: 60 * 1024 * 1024,
} as const;

// ---- jobs -------------------------------------------------------------------------------------

/**
 * `transcribe` goes through `TranscriptionRunner` (Business, external provider); every other kind goes through
 * `EngineRunner` (studio-engine). Both report through the same `StudioJobCallbacks`.
 */
export const STUDIO_JOB_KINDS = [...ENGINE_JOB_KINDS, 'transcribe'] as const;
export type StudioJobKind = (typeof STUDIO_JOB_KINDS)[number];

/**
 * Engine jobs in flight (dispatched or running) at the same time per workspace. A CONSTANT, not configuration:
 * the partial unique index enforces it, so changing it needs a migration. `transcribe` does not count.
 */
export const MAX_IN_FLIGHT_ENGINE_JOBS_PER_WORKSPACE = 1;

export const JOB_STATUSES = ['queued', 'running', 'succeeded', 'failed', 'canceled', 'expired'] as const;
export type JobStatus = (typeof JOB_STATUSES)[number];
export const TERMINAL_JOB_STATUSES: readonly JobStatus[] = ['succeeded', 'failed', 'canceled', 'expired'];

/**
 * Retries go back to `queued` with `dispatched_at` cleared; the next claim adds 1 to `attempts`
 * (max_attempts 3 = at most 2 retries, fewer for some codes: ENGINE_ERROR_POLICY).
 */
export const JOB_TRANSITIONS: Readonly<Record<JobStatus, readonly JobStatus[]>> = {
  queued: ['running', 'canceled', 'expired'],
  running: ['succeeded', 'failed', 'canceled', 'expired', 'queued'],
  succeeded: [],
  failed: [],
  canceled: [],
  expired: [],
};

export interface StudioJob {
  id: string;
  workspaceId: string;
  projectId: string | null;
  kind: StudioJobKind;
  status: JobStatus;
  /** 0-100, throttled (at most one DB write every 2 s or every 5 points). */
  progress: number;
  stage: string | null;
  idempotencyKey: string;
  /** Inputs as asset ids + validated params. Never signed URLs, never secrets. */
  input: Record<string, unknown>;
  /** Output asset ids + metrics once succeeded. */
  result: Record<string, unknown> | null;
  errorCode: string | null;
  /** Safe, human-oriented message (no stack traces, paths or commands). */
  errorMessage: string | null;
  attempts: number;
  maxAttempts: number;
  /** Set when a person cancels. A dispatched job becomes `canceled` only when the runner confirms (or the sweep gives up waiting). */
  cancelRequestedAt: string | null;
  /** Set by the atomic claim that precedes every dispatch. Null = waiting for its turn. */
  dispatchedAt: string | null;
  /** Last sign of life of the run. Stale = the runner died. */
  heartbeatAt: string | null;
  deadlineAt: string;
  runnerRef: string | null;
  startedAt: string | null;
  finishedAt: string | null;
  createdByUserId: string;
  createdAt: string;
}

export function canTransitionJob(from: JobStatus, to: JobStatus): boolean {
  return JOB_TRANSITIONS[from].includes(to);
}

// ---- publications (P1/P2) ---------------------------------------------------------------------

export const PUBLICATION_MEDIA_TYPES = ['image', 'carousel', 'reel', 'story'] as const;
export const PUBLICATION_STATUSES = [
  'draft',
  'pending_approval',
  'approved',
  'scheduled',
  'publishing',
  'published',
  'failed',
  'canceled',
] as const;
export type PublicationStatus = (typeof PUBLICATION_STATUSES)[number];

/**
 * Every path to `publishing` passes through an explicit human approval. The approval covers the EXACT content
 * (`approvedContentSha256`): caption and schedule can only be edited in `draft`, so any change after the request
 * goes back to `draft` and clears the approval. Accounts, media type and assets never change: cancel and create another.
 */
export const PUBLICATION_TRANSITIONS: Readonly<Record<PublicationStatus, readonly PublicationStatus[]>> = {
  draft: ['pending_approval', 'canceled'],
  pending_approval: ['approved', 'draft', 'canceled'],
  approved: ['scheduled', 'publishing', 'draft', 'canceled'],
  scheduled: ['publishing', 'canceled', 'draft'],
  publishing: ['published', 'failed'],
  failed: ['approved', 'draft', 'canceled'], // back to approved only if the hash matches and the approval has not expired
  published: [],
  canceled: [],
};

export interface StudioPublication {
  id: string;
  workspaceId: string;
  projectId: string;
  /** Reference to a Business-owned social connection. Studio never sees tokens. */
  connectionId: string;
  mediaType: (typeof PUBLICATION_MEDIA_TYPES)[number];
  caption: string | null;
  assetIds: string[];
  status: PublicationStatus;
  scheduledFor: string | null;
  approvedByUserId: string | null;
  approvedAt: string | null;
  /** SHA-256 of `canonicalJson(PublicationContent)` at approval time. */
  approvedContentSha256: string | null;
  externalContainerId: string | null;
  externalMediaId: string | null;
  permalink: string | null;
  errorCode: string | null;
  attempts: number;
  createdByUserId: string;
  createdAt: string;
}

/** What a person approves. Recomputed from the DB rows and compared right before publishing. */
export interface PublicationContent {
  connectionId: string;
  mediaType: (typeof PUBLICATION_MEDIA_TYPES)[number];
  caption: string | null;
  scheduledFor: string | null;
  /** In publishing order. */
  assetSha256: string[];
}

// ---- use-case inputs (validated with zod at the boundary AND inside the use case) -------------

export const createProjectInputSchema = z.strictObject({
  kind: z.enum(PROJECT_KINDS),
  title: z.string().trim().min(1).max(200),
  contentPieceId: uuidSchema.nullable().default(null),
});

export const saveDocumentInputSchema = z.strictObject({
  projectId: uuidSchema,
  /** Optimistic concurrency: the version the editor loaded. Stale -> ConflictError (409). */
  expectedVersion: z.int().min(1),
  document: z.union([studioDocumentV1Schema, reelEditV1Schema]),
});

export const registerUploadInputSchema = z.strictObject({
  projectId: uuidSchema.nullable(),
  storedFileId: uuidSchema,
  kind: z.enum(['image', 'video', 'audio']),
});

export const registerExportInputSchema = z.strictObject({
  projectId: uuidSchema,
  storedFileId: uuidSchema,
  pageId: z.string().regex(/^[a-z0-9_-]{1,40}$/),
  /** The document version that was rendered; must equal the current version. */
  documentVersion: z.int().min(1),
});

export const enqueueJobInputSchema = z
  .strictObject({
    projectId: uuidSchema,
    kind: z.enum(STUDIO_JOB_KINDS),
    /** Asset ids by input name; the runner turns them into signed URLs. All must be `ready` and of this business. */
    inputs: z.record(engineFileNameSchema, uuidSchema),
    /** For `render_reel` the server fills `params.edl` from the SAVED document and ignores any value sent here. */
    params: z.record(z.string(), z.unknown()),
    /** Required for `render_reel`: the saved version being rendered. Stale -> ConflictError. */
    documentVersion: z.int().min(1).nullable().default(null),
    /** Same key + same payload -> the existing job. Same key + different payload -> ConflictError. */
    idempotencyKey: idempotencyKeySchema,
  })
  .superRefine((job, ctx) => {
    if (job.kind === 'render_reel' && job.documentVersion === null) {
      ctx.addIssue({ code: 'custom', path: ['documentVersion'], message: 'render_reel needs documentVersion' });
    }
  });

export const cancelJobInputSchema = z.strictObject({ jobId: uuidSchema });

export const createPublicationInputSchema = z.strictObject({
  projectId: uuidSchema,
  connectionId: uuidSchema,
  mediaType: z.enum(PUBLICATION_MEDIA_TYPES),
  caption: z.string().max(2200).nullable(),
  assetIds: z.array(uuidSchema).min(1).max(20),
  scheduledFor: isoDateTimeSchema.nullable(),
});

export const setProjectReadyInputSchema = z.strictObject({
  projectId: uuidSchema,
  expectedVersion: z.int().min(1),
  ready: z.boolean(),
});

export const updatePublicationInputSchema = z.strictObject({
  publicationId: uuidSchema,
  caption: z.string().max(2200).nullable(),
  scheduledFor: isoDateTimeSchema.nullable(),
});

export const decideDraftInputSchema = z.strictObject({
  proposalId: uuidSchema,
  decision: z.enum(['accept', 'discard']),
});
