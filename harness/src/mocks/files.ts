// Disk-backed FileStorage mock. Like Business, every server-only method checks that the file belongs to the
// workspace it is called with and answers NotFoundError otherwise (kit README rule 6).
import { mkdir, open, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import {
  type AccessContext,
  type Authorize,
  type FileStorage,
  type IdGenerator,
  NotFoundError,
  STUDIO_MEDIA_CAPS_DEV,
  STUDIO_MEDIA_TYPES,
  type StoredFileRef,
  ValidationError,
  type WorkspaceId,
  actorUserId,
} from '@studio-kit/contracts';

const ALLOWED = new Set<string>(Object.values(STUDIO_MEDIA_TYPES).flat());

function capFor(contentType: string): number {
  if (contentType.startsWith('image/')) return STUDIO_MEDIA_CAPS_DEV.imageMaxBytes;
  if (contentType.startsWith('audio/')) return STUDIO_MEDIA_CAPS_DEV.audioMaxBytes;
  if (contentType.startsWith('video/')) return STUDIO_MEDIA_CAPS_DEV.rawVideoMaxBytes;
  return 1024 * 1024;
}

export class DiskFileStorage implements FileStorage {
  private readonly rows = new Map<string, StoredFileRef>();

  constructor(
    private readonly root: string,
    private readonly authorize: Authorize,
    private readonly ids: IdGenerator,
  ) {}

  async beginUpload(
    ctx: AccessContext,
    workspaceId: WorkspaceId,
    req: { purpose: 'studio_media'; contentType: string; sizeBytes: number; originalName: string | null },
  ) {
    this.authorize(ctx, 'studio:use', workspaceId);
    if (!ALLOWED.has(req.contentType)) throw new ValidationError('Ese tipo de archivo no está permitido.');
    if (req.sizeBytes < 1 || req.sizeBytes > capFor(req.contentType)) throw new ValidationError('El archivo supera el tamaño permitido.');
    const owner = actorUserId(ctx);
    if (!owner) throw new NotFoundError();
    const id = this.ids.uuid();
    this.rows.set(id, {
      id,
      workspaceId,
      purpose: 'studio_media',
      contentType: req.contentType,
      sizeBytes: req.sizeBytes,
      status: 'pending',
      originalName: req.originalName,
      ownerUserId: owner,
    });
    return {
      fileId: id,
      pathname: `w/${workspaceId}/${id}`,
      clientUpload: {
        handleUploadUrl: '/api/harness/upload',
        maximumSizeInBytes: capFor(req.contentType),
        allowedContentTypes: [...ALLOWED],
        multipart: false,
      },
    };
  }

  async getFile(ctx: AccessContext, fileId: string) {
    const row = this.rows.get(fileId);
    if (!row) throw new NotFoundError();
    this.authorize(ctx, 'workspace:read_internal', row.workspaceId);
    return row;
  }

  /** Harness-only: what the browser upload route does in Business. */
  async storeBytes(workspaceId: WorkspaceId, fileId: string, bytes: Uint8Array): Promise<void> {
    const row = this.owned(workspaceId, fileId);
    if (bytes.byteLength !== row.sizeBytes) throw new ValidationError('El archivo no coincide con lo declarado.');
    await mkdir(path.dirname(this.pathOf(row)), { recursive: true });
    await writeFile(this.pathOf(row), bytes);
    this.rows.set(fileId, { ...row, status: 'ready' });
  }

  async readRange(workspaceId: WorkspaceId, fileId: string, start: number, endExclusive: number) {
    const row = this.owned(workspaceId, fileId);
    const handle = await open(this.pathOf(row), 'r');
    try {
      const length = Math.max(0, Math.min(endExclusive, row.sizeBytes) - start);
      const buf = new Uint8Array(length);
      await handle.read(buf, 0, length, start);
      return buf;
    } finally {
      await handle.close();
    }
  }

  async signedReadUrl(workspaceId: WorkspaceId, fileId: string, ttlSeconds: number) {
    this.owned(workspaceId, fileId);
    return `/api/harness/files/${fileId}?ttl=${ttlSeconds}`;
  }

  async reject(workspaceId: WorkspaceId, fileId: string, _reason: string) {
    const row = this.owned(workspaceId, fileId);
    this.rows.set(fileId, { ...row, status: 'rejected' });
  }

  /** Harness-only: bytes for the preview route after a workspace check. */
  async readAll(workspaceId: WorkspaceId, fileId: string): Promise<Uint8Array> {
    return readFile(this.pathOf(this.owned(workspaceId, fileId)));
  }

  private owned(workspaceId: WorkspaceId, fileId: string): StoredFileRef {
    const row = this.rows.get(fileId);
    if (!row || row.workspaceId !== workspaceId) throw new NotFoundError();
    return row;
  }

  private pathOf(row: StoredFileRef): string {
    return path.join(this.root, row.workspaceId, row.id);
  }
}
