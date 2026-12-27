// In-memory mocks of every Business port. Each one checks the business of the ids it receives, so a test that
// forgets the workspace fails here the same way it would fail in Business (kit README rule 6).
import {
  type AccessContext,
  type AuditPort,
  type Authorize,
  type BrandContext,
  type BrandContextPort,
  type BudgetDecision,
  type BudgetGate,
  type Clock,
  type ContentLink,
  type ContentPieceRef,
  type EngineDispatchRequest,
  type EngineRunner,
  type IdGenerator,
  NotFoundError,
  type PageRequest,
  type RateLimiter,
  type StudioAi,
  type StudioAiOutcome,
  type TranscriptionRunner,
  type UsageEntry,
  type UsageRecorder,
  type WorkspaceId,
} from '@studio-kit/contracts';
import brandFixture from '@studio-kit/fixtures/brand-context.json';
import piecesFixture from '@studio-kit/fixtures/content-pieces.json';
import type { DiskFileStorage } from './files';

export const systemClock: Clock = { now: () => new Date() };
export const randomIds: IdGenerator = { uuid: () => crypto.randomUUID() };

/** Records dispatches instead of running media. `STUDIO_HARNESS_ENGINE_MODE=local` will run the CLI (E4). */
export class MockEngineRunner implements EngineRunner {
  readonly dispatched: EngineDispatchRequest[] = [];
  readonly canceled: string[] = [];

  constructor(private readonly files: DiskFileStorage) {}

  async dispatch(req: EngineDispatchRequest) {
    // The real runner signs URLs only for files of req.workspaceId: same check here.
    for (const input of req.inputs) await this.files.signedReadUrl(req.workspaceId, input.fileId, 60);
    const existing = this.dispatched.find((d) => d.jobId === req.jobId && d.attempt === req.attempt);
    if (!existing) this.dispatched.push(req);
    return { runnerRef: `mock-engine:${req.jobId}:${req.attempt}` };
  }

  async cancel(runnerRef: string) {
    this.canceled.push(runnerRef);
  }
}

export class MockTranscriptionRunner implements TranscriptionRunner {
  readonly dispatched: Parameters<TranscriptionRunner['dispatch']>[0][] = [];

  constructor(private readonly files: DiskFileStorage) {}

  async dispatch(req: Parameters<TranscriptionRunner['dispatch']>[0]) {
    await this.files.signedReadUrl(req.workspaceId, req.audio.fileId, 60);
    this.dispatched.push(req);
    return { runnerRef: `mock-transcription:${req.jobId}:${req.attempt}` };
  }

  async cancel(_runnerRef: string) {}
}

/** E0: AI is off (`disabled`). Recorded responses arrive with E2 (`STUDIO_HARNESS_AI_MODE=mock`). */
export class MockStudioAi implements StudioAi {
  constructor(private readonly authorize: Authorize) {}

  async requestDraft(ctx: AccessContext, workspaceId: WorkspaceId): Promise<StudioAiOutcome> {
    this.authorize(ctx, 'studio:generate', workspaceId);
    return { status: 'disabled', runId: null, reason: 'harness AI mode is off' };
  }

  async decideDraft(): Promise<null> {
    throw new NotFoundError();
  }
}

const DEMO_WORKSPACE = '00000000-0000-4000-8000-000000000011';

export class FixtureBrand implements BrandContextPort {
  constructor(private readonly authorize: Authorize) {}

  async getBrandContext(ctx: AccessContext, workspaceId: WorkspaceId): Promise<BrandContext> {
    this.authorize(ctx, 'workspace:read_internal', workspaceId);
    return (workspaceId === DEMO_WORKSPACE ? brandFixture.brand : brandFixture.brandEmpty) as BrandContext;
  }
}

export class FixtureContent implements ContentLink {
  private readonly pieces = piecesFixture.pieces as ContentPieceRef[];

  constructor(private readonly authorize: Authorize) {}

  async getPiece(ctx: AccessContext, workspaceId: WorkspaceId, pieceId: string) {
    this.authorize(ctx, 'workspace:read_internal', workspaceId);
    const piece = this.pieces.find((p) => p.id === pieceId && p.workspaceId === workspaceId);
    if (!piece) throw new NotFoundError();
    return piece;
  }

  async listPieces(ctx: AccessContext, workspaceId: WorkspaceId, filter: { format?: ContentPieceRef['format']; page: PageRequest }) {
    this.authorize(ctx, 'workspace:read_internal', workspaceId);
    const items = this.pieces
      .filter((p) => p.workspaceId === workspaceId && (!filter.format || p.format === filter.format))
      .slice(0, filter.page.limit);
    return { items, nextCursor: null };
  }
}

export class MemoryUsage implements UsageRecorder {
  readonly entries: UsageEntry[] = [];

  async record(entry: UsageEntry) {
    this.entries.push(entry);
  }
}

/** Allows by default; `deny` simulates a cap so PS-STUDIO-14 can be exercised. */
export class SwitchBudget implements BudgetGate {
  deny: Exclude<BudgetDecision, { ok: true }>['reason'] | null = null;

  async check(): Promise<BudgetDecision> {
    return this.deny ? { ok: false, reason: this.deny } : { ok: true, estimate: null };
  }
}

export class WindowRateLimiter implements RateLimiter {
  private readonly hits = new Map<string, number[]>();

  constructor(
    private readonly clock: Clock,
    private readonly perMinute = 30,
  ) {}

  async consume(key: { workspaceId: WorkspaceId; userId: string | null; action: string }) {
    const id = `${key.workspaceId}:${key.userId ?? '-'}:${key.action}`;
    const now = this.clock.now().getTime();
    const recent = (this.hits.get(id) ?? []).filter((t) => now - t < 60_000);
    if (recent.length >= this.perMinute) {
      return { ok: false as const, retryAfterSeconds: Math.ceil((60_000 - (now - recent[0]!)) / 1000) };
    }
    recent.push(now);
    this.hits.set(id, recent);
    return { ok: true as const };
  }
}

export class MemoryAudit implements AuditPort {
  readonly entries: Parameters<AuditPort['record']>[0][] = [];

  async record(entry: Parameters<AuditPort['record']>[0]) {
    this.entries.push(entry);
  }
}
