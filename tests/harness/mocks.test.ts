// Kit README rule 6: mocks must check the business of every id, or tests pass that would fail in Business.
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { type AccessContext, NotFoundError, ForbiddenError, authorizeReference } from '@studio-kit/contracts';
import accessContexts from '@studio-kit/fixtures/access-contexts.json';
import { DiskFileStorage } from '../../harness/src/mocks/files';
import { FixtureBrand, FixtureContent, MockEngineRunner, SwitchBudget, WindowRateLimiter } from '../../harness/src/mocks/ports';

const DEMO = '00000000-0000-4000-8000-000000000011';
const OTHER = '00000000-0000-4000-8000-000000000012';
const ctx = (key: keyof typeof accessContexts.contexts) => accessContexts.contexts[key] as unknown as AccessContext;
let n = 0;
const ids = { uuid: () => `00000000-0000-4000-8000-${String(++n).padStart(12, '0')}` };

async function storageWithFile() {
  const files = new DiskFileStorage(mkdtempSync(path.join(tmpdir(), 'studio-files-')), authorizeReference, ids);
  const intent = await files.beginUpload(ctx('ws_admin'), DEMO, { purpose: 'studio_media', contentType: 'image/png', sizeBytes: 4, originalName: 'a.png' });
  await files.storeBytes(DEMO, intent.fileId, new Uint8Array([0x89, 0x50, 0x4e, 0x47]));
  return { files, fileId: intent.fileId };
}

describe('harness mocks keep businesses apart', () => {
  it('FileStorage: server-only reads answer 404 for another business', async () => {
    const { files, fileId } = await storageWithFile();
    expect(Array.from(await files.readRange(DEMO, fileId, 0, 4))).toEqual([0x89, 0x50, 0x4e, 0x47]);
    await expect(files.readRange(OTHER, fileId, 0, 4)).rejects.toBeInstanceOf(NotFoundError);
    await expect(files.signedReadUrl(OTHER, fileId, 60)).rejects.toBeInstanceOf(NotFoundError);
    await expect(files.reject(OTHER, fileId, 'x')).rejects.toBeInstanceOf(NotFoundError);
  });

  it('FileStorage: getFile authorizes against the file row (404 outsider, 403 never leaks)', async () => {
    const { files, fileId } = await storageWithFile();
    await expect(files.getFile(ctx('outsider'), fileId)).rejects.toBeInstanceOf(NotFoundError);
    await expect(files.getFile(ctx('other_admin'), fileId)).rejects.toBeInstanceOf(NotFoundError);
    expect((await files.getFile(ctx('viewer'), fileId)).workspaceId).toBe(DEMO);
  });

  it('FileStorage: beginUpload needs studio:use and allowed types', async () => {
    const files = new DiskFileStorage(mkdtempSync(path.join(tmpdir(), 'studio-files-')), authorizeReference, ids);
    const req = { purpose: 'studio_media' as const, contentType: 'image/png', sizeBytes: 10, originalName: null };
    await expect(files.beginUpload(ctx('viewer'), DEMO, req)).rejects.toBeInstanceOf(ForbiddenError);
    await expect(files.beginUpload(ctx('outsider'), DEMO, req)).rejects.toBeInstanceOf(NotFoundError);
    await expect(files.beginUpload(ctx('ws_admin'), DEMO, { ...req, contentType: 'text/html' })).rejects.toThrow();
  });

  it('EngineRunner: refuses inputs that belong to another business', async () => {
    const { files, fileId } = await storageWithFile();
    const engine = new MockEngineRunner(files);
    const req = {
      jobId: '00000000-0000-4000-8000-000000000601',
      attempt: 1,
      kind: 'probe' as const,
      inputs: [{ name: 'source.png', fileId, contentType: 'image/png', sizeBytes: 4 }],
      params: {},
      limits: { maxSeconds: 60, maxOutputBytes: 1, maxInputBytes: 1 },
    };
    await expect(engine.dispatch({ ...req, workspaceId: OTHER })).rejects.toBeInstanceOf(NotFoundError);
    const first = await engine.dispatch({ ...req, workspaceId: DEMO });
    const again = await engine.dispatch({ ...req, workspaceId: DEMO });
    expect(again).toEqual(first);
    expect(engine.dispatched).toHaveLength(1);
  });

  it('ContentLink: a piece of another business is 404', async () => {
    const content = new FixtureContent(authorizeReference);
    await expect(content.getPiece(ctx('ws_admin'), DEMO, '00000000-0000-4000-8000-000000000299')).rejects.toBeInstanceOf(NotFoundError);
    const page = await content.listPieces(ctx('ws_admin'), DEMO, { page: { limit: 30, cursor: null } });
    expect(page.items.every((p) => p.workspaceId === DEMO)).toBe(true);
  });

  it('BrandContext: outsiders get 404', async () => {
    const brand = new FixtureBrand(authorizeReference);
    await expect(brand.getBrandContext(ctx('outsider'), DEMO)).rejects.toBeInstanceOf(NotFoundError);
    expect((await brand.getBrandContext(ctx('viewer'), DEMO)).renderedText.length).toBeGreaterThan(0);
  });

  it('BudgetGate can deny and RateLimiter limits per key', async () => {
    const budget = new SwitchBudget();
    budget.deny = 'workspace_cap';
    expect(await budget.check()).toEqual({ ok: false, reason: 'workspace_cap' });
    const limiter = new WindowRateLimiter({ now: () => new Date('2026-12-17T12:00:00Z') }, 2);
    const key = { workspaceId: DEMO, userId: 'u', action: 'studio.upload' };
    expect((await limiter.consume(key)).ok).toBe(true);
    expect((await limiter.consume(key)).ok).toBe(true);
    expect((await limiter.consume(key)).ok).toBe(false);
    expect((await limiter.consume({ ...key, workspaceId: OTHER })).ok).toBe(true);
  });
});
