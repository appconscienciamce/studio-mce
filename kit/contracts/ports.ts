/**
 * Ports between the Studio module and MCE Business. Contract v1.0.0 (2026-12-16).
 *
 * Direction:
 * - "Business implements" ports are injected into your module (`createStudioService(db, deps)`).
 *   In the harness you use the kit mocks you write against these interfaces.
 * - "Module implements" interfaces are what Business calls on your module.
 *
 * Your module never imports Business internals, framework code (`next/*`, `server-only`,
 * React `cache()`), the identity provider SDK, a provider SDK or a storage SDK.
 */
import type { AccessContext, Authorize, PermissionScopeOf, UserId, WorkspaceId } from './access';
import type { Clock, IdGenerator, Page, PageRequest } from './common';
import type { StudioDocumentV1, StudioPage } from './document';
import type { EngineErrorCode, EngineJobKind } from './engine';
import type {
  StudioAsset,
  StudioJob,
  StudioJobKind,
  StudioProject,
  StudioProjectSummary,
  StudioPublication,
} from './entities';
import type { PlannerInput, ReelEditorInput, StudioAiOutcome, StudioDraftPayload } from './ai';

// =================================================================================================
// Database (Business implements). Same shape as Business's `pg` wrapper. Parameterized SQL only.
// =================================================================================================

export interface QueryResult<R> {
  rows: R[];
  rowCount: number | null;
}

export interface Queryable {
  query<R = Record<string, unknown>>(text: string, params?: readonly unknown[]): Promise<QueryResult<R>>;
}

/** BEGIN/COMMIT on a pool; SAVEPOINT when already inside a transaction (tests roll back this way). */
export type WithTransaction = <T>(db: Queryable, work: (tx: Queryable) => Promise<T>) => Promise<T>;

// =================================================================================================
// Files (Business implements). Direct-to-store client upload; no file body passes through a function.
// =================================================================================================

export interface UploadIntent {
  /** `stored_files.id` in status `pending`. */
  fileId: string;
  /** Opaque store path (`w/<workspace>/<uuid>`); never a URL, never the original name. */
  pathname: string;
  /** What the browser needs to upload directly to the store (token route + limits). */
  clientUpload: { handleUploadUrl: string; maximumSizeInBytes: number; allowedContentTypes: readonly string[]; multipart: boolean };
}

export interface StoredFileRef {
  id: string;
  workspaceId: string;
  purpose: 'studio_media';
  contentType: string;
  sizeBytes: number;
  status: 'pending' | 'ready' | 'rejected';
  originalName: string | null;
  ownerUserId: string;
}

export interface FileStorage {
  /** Authorizes (`studio:use`) and creates a pending file row. */
  beginUpload(
    ctx: AccessContext,
    workspaceId: WorkspaceId,
    req: { purpose: 'studio_media'; contentType: string; sizeBytes: number; originalName: string | null },
  ): Promise<UploadIntent>;
  /** 404 without access. Authorizes against the file's own workspace; compare `workspaceId` with your project's. */
  getFile(ctx: AccessContext, fileId: string): Promise<StoredFileRef>;
  /**
   * The next three are SERVER ONLY, after authorization. `workspaceId` comes from the row you authorized. The
   * implementor checks that the file belongs to it and throws NotFoundError otherwise; so must your mock.
   */
  /** Bytes for magic-number checks, image headers and small JSON outputs. */
  readRange(workspaceId: WorkspaceId, fileId: string, start: number, endExclusive: number): Promise<Uint8Array>;
  /** Short-lived signed read URL (seconds). */
  signedReadUrl(workspaceId: WorkspaceId, fileId: string, ttlSeconds: number): Promise<string>;
  /** Marks the file rejected (failed validation). Never deletes. */
  reject(workspaceId: WorkspaceId, fileId: string, reason: string): Promise<void>;
}

// =================================================================================================
// Media engine (Business implements the runner; the module defines when to call it).
// =================================================================================================

export interface EngineDispatchRequest {
  jobId: string;
  /** Value of `attempts` after the claim (1, 2, 3). */
  attempt: number;
  workspaceId: WorkspaceId;
  kind: EngineJobKind;
  /**
   * File ids by input name. The runner checks that every file belongs to `workspaceId` (404 otherwise), signs the
   * URLs (TTL = `limits.maxSeconds` + 60 s, decided by the runner) and builds EngineJobV1.
   */
  inputs: ReadonlyArray<{ name: string; fileId: string; contentType: string; sizeBytes: number; sha256?: string }>;
  params: Record<string, unknown>;
  limits: { maxSeconds: number; maxOutputBytes: number; maxInputBytes: number };
}

export interface EngineRunner {
  /**
   * Returns a runner reference. Idempotent per (jobId, attempt). The runner NEVER retries on its own: it reports the
   * failure and the module decides.
   */
  dispatch(req: EngineDispatchRequest): Promise<{ runnerRef: string }>;
  /** Best effort. Confirmation arrives as `failFromEngine({ code: 'canceled' })`. */
  cancel(runnerRef: string): Promise<void>;
}

/**
 * Business implements: `transcribe` jobs (external provider, chosen by MCE). Same rules as EngineRunner and the
 * same callbacks. It delivers exactly ONE output, `transcript.json` (TranscriptV1, source `provider`), which the
 * module validates and registers as an asset of kind `transcript`.
 */
export interface TranscriptionRunner {
  dispatch(req: {
    jobId: string;
    attempt: number;
    workspaceId: WorkspaceId;
    audio: { fileId: string; contentType: string; sizeBytes: number; durationMs: number | null };
    /** ISO-639-1 hint, e.g. "es". */
    language: string;
    limits: { maxSeconds: number };
  }): Promise<{ runnerRef: string }>;
  cancel(runnerRef: string): Promise<void>;
}

/** Identity of ONE run of a job. A callback whose run is not the current one changes nothing. */
export interface EngineRun {
  jobId: string;
  attempt: number;
  runnerRef: string;
}

export interface EngineMetrics {
  cpuSeconds: number;
  wallSeconds: number;
  /** Only for `transcribe`. */
  audioSeconds?: number;
}

/**
 * MODULE IMPLEMENTS: callbacks the Business runners call while a job runs. Every method, in this order:
 * 1. malformed id -> 404; read `workspace_id` from the job row;
 * 2. `assertJobPrincipal(ctx, 'studio_engine', row.workspace_id)` (404 for a user, an agent or another business);
 * 3. atomic `update ... where id and workspace_id and attempts = run.attempt and status in (...) returning`, plus
 *    `runner_ref = run.runnerRef` for every method after `markRunning`. Zero rows = stale run: no effect, no error.
 * After a terminal transition (or a requeue) the module dispatches the next queued job of the business.
 */
export interface StudioJobCallbacks {
  /**
   * queued and claimed -> running; stores `runner_ref`, `started_at`, `heartbeat_at`. `started: false` (already
   * started, canceled, expired or stale attempt) means: exit WITHOUT doing any work.
   */
  markRunning(ctx: AccessContext, run: EngineRun): Promise<{ started: boolean }>;
  /**
   * Also the heartbeat: the runner calls it at least every 15 s even if nothing moved. The module writes at most every
   * 2 s. `stop: true` = canceled or no longer the current run: kill the process and report `canceled`.
   */
  reportProgress(ctx: AccessContext, run: EngineRun, progress: { pct: number; stage: string }): Promise<{ stop: boolean }>;
  /**
   * running -> succeeded, outputs registered as `studio_assets` (origin `engine`), usage recorded: ONE transaction.
   * JSON outputs (probe.json, edl.json, transcript.json) are read and validated with their kit schema first; an
   * invalid one fails the job with `internal`.
   */
  completeFromEngine(
    ctx: AccessContext,
    run: EngineRun,
    result: {
      outputs: ReadonlyArray<{ name: string; fileId: string; contentType: string; sizeBytes: number; sha256: string; width?: number; height?: number; durationMs?: number }>;
      metrics: EngineMetrics;
    },
  ): Promise<void>;
  /**
   * Retryable, attempts < max_attempts and retries left for that code (ENGINE_ERROR_POLICY) -> back to `queued`.
   * `canceled` -> `canceled`. Otherwise `failed`. Records usage from `metrics` (null = nothing ran). `runner_error` = the
   * platform failed, not the media; up to 2 retries. Safe message only.
   */
  failFromEngine(
    ctx: AccessContext,
    run: EngineRun,
    error: { code: EngineErrorCode | 'runner_error'; message: string; retryable: boolean; metrics: EngineMetrics | null },
  ): Promise<void>;
  /**
   * Deadline sweep of ONE workspace (principal `studio_sweep`). Idempotent. Returns how many jobs changed.
   * - queued/running past `deadline_at` -> `expired`;
   * - dispatched but never started, or running with a stale heartbeat -> same rule as a retryable `runner_error`;
   *   without attempts left -> `expired`;
   * - cancel requested and not confirmed in time -> `canceled`;
   * - then dispatches the next queued job if nothing is in flight.
   */
  expireOverdue(ctx: AccessContext, now: Date, limit: number): Promise<number>;
}

/**
 * MODULE IMPLEMENTS, exported only from `server/`, called only by Business's cron. The single query without a
 * workspace filter in the module: returns ids of businesses with active jobs or due publications, nothing else.
 */
export interface StudioSweepQueries {
  listWorkspacesToSweep(now: Date, limit: number): Promise<WorkspaceId[]>;
}

// =================================================================================================
// AI (Business implements). Runs an agent spec through Business's runtime; never called from the browser.
// =================================================================================================

export interface StudioAi {
  /**
   * Same key + same input -> the same run. Same key + different input -> ConflictError. The runtime records usage
   * against `input.projectId`. `baseVersion` is the saved version the draft is computed from.
   */
  requestDraft(
    ctx: AccessContext,
    workspaceId: WorkspaceId,
    req:
      | { agent: 'studio_planner'; input: PlannerInput; baseVersion: number; idempotencyKey: string }
      | { agent: 'reel_editor'; input: ReelEditorInput; baseVersion: number; idempotencyKey: string },
  ): Promise<StudioAiOutcome>;
  /**
   * Business owns the decision on a proposal (who may decide, audit, one decision only). On `accept` it calls YOUR
   * `applyDraft` and returns its result; on `discard`, null. You never write a proposal table.
   */
  decideDraft(ctx: AccessContext, req: { proposalId: string; decision: 'accept' | 'discard' }): Promise<{ projectId: string; documentVersion: number } | null>;
}

/**
 * MODULE IMPLEMENTS: applier Business calls when a person accepts a `studio_draft` proposal. Validates the payload,
 * authorizes `studio:use` + own scope on the project row, checks `baseVersion` (409) and is idempotent per proposalId.
 */
export type ApplyStudioDraft = (ctx: AccessContext, workspaceId: WorkspaceId, payload: StudioDraftPayload, proposalId: string) => Promise<{ projectId: string; documentVersion: number }>;

// =================================================================================================
// Brand and content (Business implements; read-only for Studio).
// =================================================================================================

export interface BrandContext {
  /** Brand DNA version (null = no brand data yet). */
  version: number | null;
  visual: {
    /** Public link today; may become a file id later. Null = pending. */
    logoUrl: string | null;
    colors: string[];
    /** Font NAMES (not files). Map to FONT_IDS only when they match; otherwise ignore. */
    fonts: string[];
    styleNotes: string | null;
  };
  /** Business's single text rendering of the brand for agents. Editable by people: wrap it like any external text. */
  renderedText: string;
}

export interface BrandContextPort {
  getBrandContext(ctx: AccessContext, workspaceId: WorkspaceId): Promise<BrandContext>;
}

export interface ContentPieceRef {
  id: string;
  workspaceId: string;
  title: string;
  format: 'reel' | 'carousel' | 'story' | 'long_video';
  status: 'idea' | 'ready_to_record' | 'raw_video' | 'editing' | 'ready_to_publish' | 'published';
  targetDate: string | null;
}

export interface ContentLink {
  /** 404 if the piece does not exist or belongs to another workspace. */
  getPiece(ctx: AccessContext, workspaceId: WorkspaceId, pieceId: string): Promise<ContentPieceRef>;
  listPieces(ctx: AccessContext, workspaceId: WorkspaceId, filter: { format?: ContentPieceRef['format']; page: PageRequest }): Promise<Page<ContentPieceRef>>;
}

// =================================================================================================
// Money, limits and audit (Business implements).
// =================================================================================================

export type UsageService = 'studio_engine' | 'transcription' | 'studio_storage';

export interface UsageEntry {
  service: UsageService;
  unitKind: 'cpu_seconds' | 'audio_seconds' | 'bytes';
  units: number;
  workspaceId: WorkspaceId;
  userId: UserId | null;
  projectId: string | null;
  jobId: string | null;
  operation: string;
  status: 'succeeded' | 'failed' | 'canceled';
  durationMs: number | null;
}

/** Business prices the units and writes the ledger. AI token usage is recorded by Business's runtime, not by you. */
export interface UsageRecorder {
  record(entry: UsageEntry, tx?: Queryable): Promise<void>;
}

/** No money here: Studio shows units (minutes, MB), never a price. */
export type BudgetDecision =
  | { ok: true; estimate: { units: number; unitKind: UsageEntry['unitKind'] } | null }
  | { ok: false; reason: 'org_cap' | 'workspace_cap' | 'paused' | 'not_configured' };

/**
 * Called BEFORE enqueuing ANY job, `probe` and `thumbnail` included (same rule for every kind). Fails closed: if
 * the port throws, nothing is enqueued.
 */
export interface BudgetGate {
  check(ctx: AccessContext, workspaceId: WorkspaceId, req: { service: UsageService; unitKind: UsageEntry['unitKind']; estimatedUnits: number }): Promise<BudgetDecision>;
}

export interface RateLimiter {
  /** `action` examples: 'studio.upload', 'studio.ai.draft', 'studio.job.enqueue', 'studio.export'. */
  consume(key: { workspaceId: WorkspaceId; userId: UserId | null; action: string }): Promise<{ ok: true } | { ok: false; retryAfterSeconds: number }>;
}

export type StudioAuditAction =
  | 'studio.project.archive'
  | 'studio.asset.archive'
  | 'studio.job.cancel'
  | 'studio.draft.apply'
  | 'studio.draft.discard'
  | 'studio.publication.request_approval'
  | 'studio.publication.approve'
  | 'studio.publication.cancel'
  | 'studio.publication.published'
  | 'studio.publication.failed';

export interface AuditPort {
  record(entry: { action: StudioAuditAction; ctx: AccessContext; workspaceId: WorkspaceId; entityType: 'studio_project' | 'studio_asset' | 'studio_job' | 'studio_publication'; entityId: string; metadata?: Record<string, string | number | boolean | null> }, tx?: Queryable): Promise<void>;
}

// =================================================================================================
// Publishing (P1/P2). Business owns connections and encrypted tokens; Studio owns the state machine.
// =================================================================================================

/**
 * Always both ids, and `workspaceId` always from the publication row. Every implementor below must check that the
 * connection belongs to that workspace and throw NotFoundError otherwise; so must your mocks.
 */
export interface ConnectionRef {
  workspaceId: WorkspaceId;
  connectionId: string;
}

/** Business implements. Only callable from server code running a publication; never exposed to the UI. */
export interface TokenProvider {
  getAccessToken(connection: ConnectionRef): Promise<{ accessToken: string; igUserId: string; expiresAt: string | null }>;
}

export type ContainerStatus = 'IN_PROGRESS' | 'FINISHED' | 'ERROR' | 'EXPIRED' | 'PUBLISHED';

/** Business implements: a URL Meta can fetch, valid long enough to build the container. Checks the workspace. */
export interface PublicMedia {
  publicUrl(workspaceId: WorkspaceId, fileId: string): Promise<string>;
}

/**
 * Module implements as a pure TS adapter over the official Instagram content-publishing flow
 * (container -> poll status -> publish), with injected `fetch` and `TokenProvider`. No token storage,
 * no logging of tokens or URLs with tokens.
 */
export interface SocialPublisher {
  /** Media URLs come from `PublicMedia`. */
  createContainer(connection: ConnectionRef, req:
    | { mediaType: 'image'; imageUrl: string; caption: string | null }
    | { mediaType: 'carousel'; children: ReadonlyArray<{ imageUrl: string } | { videoUrl: string }>; caption: string | null }
    | { mediaType: 'reel'; videoUrl: string; coverUrl: string | null; caption: string | null }
    | { mediaType: 'story'; imageUrl: string } | { mediaType: 'story'; videoUrl: string },
  ): Promise<{ containerId: string }>;
  getContainerStatus(connection: ConnectionRef, containerId: string): Promise<ContainerStatus>;
  publish(connection: ConnectionRef, containerId: string): Promise<{ mediaId: string }>;
  getPermalink(connection: ConnectionRef, mediaId: string): Promise<string | null>;
  /** Remaining quota in the 24 h window (`content_publishing_limit`). */
  getPublishingQuota(connection: ConnectionRef): Promise<{ used: number; limit: number }>;
}

// =================================================================================================
// Rendering (module implements; pure, no I/O).
// =================================================================================================

/** Minimal 2D context surface so the renderer runs on a browser canvas now and on a Node canvas later. */
export type Canvas2D = Pick<
  CanvasRenderingContext2D,
  | 'save' | 'restore' | 'translate' | 'rotate' | 'scale' | 'fillRect' | 'strokeRect' | 'clearRect'
  | 'beginPath' | 'closePath' | 'moveTo' | 'lineTo' | 'arc' | 'ellipse' | 'rect' | 'fill' | 'stroke' | 'clip'
  | 'drawImage' | 'fillText' | 'measureText' | 'roundRect'
> & {
  fillStyle: string;
  strokeStyle: string;
  lineWidth: number;
  font: string;
  globalAlpha: number;
  textAlign: CanvasTextAlign;
  textBaseline: CanvasTextBaseline;
  filter: string;
};

/** Decoded images by asset id; the caller loads them (browser: via signed URL; Node: from file). */
export type AssetImages = ReadonlyMap<string, CanvasImageSource & { width: number; height: number }>;

export type PageRenderer = (doc: StudioDocumentV1, page: StudioPage, assets: AssetImages, ctx2d: Canvas2D) => void;

// =================================================================================================
// What the module exports to Business (module implements). One factory, like other Business modules.
// =================================================================================================

/**
 * Configuration injected by Business. The module reads NO environment variables.
 * Values marked [PENDIENTE] in the master spec are decided by MCE.
 */
export interface StudioConfig {
  enabled: boolean;
  caps: { rawVideoMaxBytes: number; rawVideoMaxDurationMs: number; imageMaxBytes: number; imageMaxPixels: number; audioMaxBytes: number };
  engine: {
    defaultMaxSeconds: Record<StudioJobKind, number>;
    maxAttempts: number;
    /** `deadline_at` = enqueue (or requeue) + queueAllowance + maxSeconds + deadlineGrace. */
    queueAllowanceSeconds: number;
    deadlineGraceSeconds: number;
    /** Claimed but never `running`: the dispatch was lost. */
    startTimeoutSeconds: number;
    /** `running` without heartbeat: the runner died. */
    heartbeatTimeoutSeconds: number;
    /** Cancel requested and never confirmed. */
    cancelTimeoutSeconds: number;
  };
  publishing: {
    /** Hours an approval stays valid, counted from `approved_at` (or from `scheduled_for` when scheduled). */
    approvalTtlHours: number;
    /** May the creator approve their own publication? */
    allowSelfApproval: boolean;
  };
  /** UI polling interval while a job runs (2500-5000 ms). */
  pollIntervalMs: number;
  /** Signed read URL TTL for PREVIEWS. Engine input URLs use the runner's rule (see EngineDispatchRequest). */
  signedUrlTtlSeconds: number;
  /** Feature flags per capability (P1/P2 features stay off until enabled by MCE). */
  features: { aiDrafts: boolean; reels: boolean; publishing: boolean; zipDownload: boolean; versions: boolean };
}

export interface StudioDeps {
  config: StudioConfig;
  authorize: Authorize;
  permissionScopeOf: PermissionScopeOf;
  withTransaction: WithTransaction;
  files: FileStorage;
  engine: EngineRunner;
  transcription: TranscriptionRunner;
  ai: StudioAi;
  brand: BrandContextPort;
  content: ContentLink;
  usage: UsageRecorder;
  budget: BudgetGate;
  rateLimit: RateLimiter;
  audit: AuditPort;
  clock: Clock;
  ids: IdGenerator;
  /** Null until MCE enables publishing: every publication use case then answers ForbiddenError. */
  publishing: { publisher: SocialPublisher; media: PublicMedia } | null;
}

/** The factory you export from `server/`. Business calls it once in its composition root. */
export type CreateStudioService = (db: Queryable, deps: StudioDeps) => StudioService & StudioSweepQueries;

/** The adapter factory you export for P1. Pure TS: `fetch` is injected. */
export type CreateInstagramPublisher = (deps: { fetch: typeof fetch; tokens: TokenProvider; clock: Clock }) => SocialPublisher;

/**
 * Use cases. Rules: ctx first; `authorize()` before touching data; workspace derived from the ENTITY ROW
 * when an id is given (never from the request body); every SQL filters by workspace_id; zod at entry. The only query
 * by id alone is the minimal lookup `select id, workspace_id` that derives the business before `authorize()`.
 */
export interface StudioService extends StudioJobCallbacks {
  listProjects(ctx: AccessContext, workspaceId: WorkspaceId, filter: { kind?: StudioProject['kind']; includeArchived?: boolean; page: PageRequest }): Promise<Page<StudioProjectSummary>>;
  getProject(ctx: AccessContext, projectId: string): Promise<StudioProject>;
  createProject(ctx: AccessContext, workspaceId: WorkspaceId, input: unknown): Promise<StudioProject>;
  saveDocument(ctx: AccessContext, input: unknown): Promise<{ documentVersion: number }>;
  renameProject(ctx: AccessContext, input: { projectId: string; title: string; expectedVersion: number }): Promise<void>;
  archiveProject(ctx: AccessContext, projectId: string): Promise<void>;
  /** draft <-> ready by a person. `exported` is automatic (see PROJECT_TRANSITIONS). */
  setProjectReady(ctx: AccessContext, input: unknown): Promise<StudioProject>;

  /** `studio:use`. Video and audio also need `studio:generate`, because registering them enqueues `probe`. */
  beginUpload(ctx: AccessContext, workspaceId: WorkspaceId, req: { projectId: string | null; contentType: string; sizeBytes: number; originalName: string | null }): Promise<UploadIntent>;
  /**
   * Validates magic bytes, size and (images) dimensions. Video/audio: registers the asset `pending` AND enqueues
   * `probe` in one transaction, through the same checks as `enqueueJob` (`studio:generate`, limiter, BudgetGate). If any
   * of them denies, nothing is created and the call can be repeated with the same file. Idempotent per stored file.
   */
  registerUpload(ctx: AccessContext, input: unknown): Promise<StudioAsset>;
  /**
   * Validates type (bytes), dimensions, size, page and version, and registers origin `export`. The PIXELS come from
   * the browser and are not verified: an export proves nothing about what it shows. Approval always shows the file.
   */
  registerExport(ctx: AccessContext, input: unknown): Promise<StudioAsset>;
  listAssets(ctx: AccessContext, workspaceId: WorkspaceId, filter: { kind?: StudioAsset['kind']; projectId?: string; page: PageRequest }): Promise<Page<StudioAsset>>;
  archiveAsset(ctx: AccessContext, assetId: string): Promise<void>;
  assetReadUrl(ctx: AccessContext, assetId: string): Promise<string>;

  enqueueJob(ctx: AccessContext, input: unknown): Promise<StudioJob>;
  getJob(ctx: AccessContext, jobId: string): Promise<StudioJob>;
  listJobs(ctx: AccessContext, workspaceId: WorkspaceId, filter: { projectId?: string; page: PageRequest }): Promise<Page<StudioJob>>;
  /**
   * Not dispatched yet -> `canceled` right away. In flight -> sets `cancelRequestedAt`, calls `runner.cancel` and returns the
   * job still `running` (UI: "Cancelando…").
   */
  cancelJob(ctx: AccessContext, input: unknown): Promise<StudioJob>;

  requestDraft(ctx: AccessContext, input: { projectId: string; agent: 'studio_planner' | 'reel_editor'; input: unknown; idempotencyKey: string }): Promise<StudioAiOutcome>;
  /** Delegates to `StudioAi.decideDraft`. */
  decideDraft(ctx: AccessContext, input: unknown): Promise<{ documentVersion: number | null }>;
  applyDraft: ApplyStudioDraft;

  // Publications (P1). All need `studio:publish`.
  listPublications(ctx: AccessContext, workspaceId: WorkspaceId, filter: { status?: StudioPublication['status']; page: PageRequest }): Promise<Page<StudioPublication>>;
  getPublication(ctx: AccessContext, publicationId: string): Promise<StudioPublication>;
  createPublication(ctx: AccessContext, input: unknown): Promise<StudioPublication>;
  /** Caption and schedule. From any editable state: back to `draft`, approval cleared. */
  updatePublication(ctx: AccessContext, input: unknown): Promise<StudioPublication>;
  requestPublicationApproval(ctx: AccessContext, publicationId: string): Promise<StudioPublication>;
  /** `contentSha256` = hash of what the approver SAW; different from the current content -> ConflictError. */
  approvePublication(ctx: AccessContext, input: { publicationId: string; contentSha256: string }): Promise<StudioPublication>;
  cancelPublication(ctx: AccessContext, publicationId: string): Promise<StudioPublication>;
  /**
   * ONE short step of an approved publication: recheck hash and expiry -> quota -> container -> status -> publish ->
   * permalink. Claimed with `locked_until`, so two callers never run the same step. Called by a person (`studio:publish`)
   * for "Publicar ahora" and repeatedly by the cron (`studio_sweep`). Before publishing, a container already
   * `PUBLISHED` is recorded, never published again.
   */
  advancePublication(ctx: AccessContext, publicationId: string): Promise<StudioPublication>;
}
