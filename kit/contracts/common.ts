/**
 * MCE Studio integration kit — common primitives.
 * Contract v1.0.0 (2026-12-16). Status: draft pending MCE approval.
 *
 * Rules for everything under kit/contracts:
 * - No imports from MCE Business internals. Only `zod` (v4).
 * - Types here are the contract. Business implements the real adapters; the kit only ships types,
 *   schemas and reference (mock) helpers clearly marked as such.
 */
import { z } from 'zod';

export const CONTRACT_VERSION = '1.0.0' as const;

/** UUID v4 (Business uses `gen_random_uuid()`). Malformed ids must answer 404, never 500. */
export const uuidSchema = z.uuid();
export type Uuid = z.infer<typeof uuidSchema>;

/** ISO-8601 timestamp with offset, as Business returns `timestamptz` values (ISO strings). */
export const isoDateTimeSchema = z.iso.datetime({ offset: true });
export type IsoDateTime = z.infer<typeof isoDateTimeSchema>;

/** `#rrggbb` only. Same shape Business uses for brand colors. */
export const hexColorSchema = z.string().regex(/^#[0-9a-fA-F]{6}$/, 'Expected #rrggbb');
export type HexColor = z.infer<typeof hexColorSchema>;

/** Lowercase hex SHA-256. */
export const sha256Schema = z.string().regex(/^[0-9a-f]{64}$/);

/** Idempotency key supplied by the caller (UI or wrapper). Unique per workspace for jobs. */
export const idempotencyKeySchema = z.string().regex(/^[A-Za-z0-9:_-]{8,128}$/);

/** Same check Business applies to ids that come from URLs: a malformed id is a 404, not a 500. */
export function isUuid(value: unknown): value is string {
  return uuidSchema.safeParse(value).success;
}

/** Injected clock: never call `Date.now()` / `new Date()` directly inside use cases (tests freeze time). */
export interface Clock {
  now(): Date;
}

/** Injected id generator: tests use deterministic ids; Business may let Postgres generate them. */
export interface IdGenerator {
  uuid(): string;
}

/**
 * Result shape at the UI boundary (server actions). Use cases THROW domain errors (see errors.ts);
 * Business's `runAction` converts them into this shape with Spanish messages. Do not return this
 * type from use cases.
 */
export type ActionResult<T = undefined> = { ok: true; data: T } | { ok: false; error: string };

/** Cursor pagination for every list (no unbounded queries). */
export const pageRequestSchema = z.strictObject({
  limit: z.int().min(1).max(100).default(30),
  /** Opaque cursor returned by the previous page. */
  cursor: z.string().max(200).nullable().default(null),
});
export type PageRequest = z.infer<typeof pageRequestSchema>;

export interface Page<T> {
  items: T[];
  nextCursor: string | null;
}

/**
 * Stable JSON: object keys sorted recursively, arrays in order, `undefined` dropped. Use it to hash a
 * payload (idempotency `input_hash`, publication approval hash) so key order never changes the hash.
 * The SHA-256 itself is computed in `server/` (this file stays free of Node APIs).
 */
export function canonicalJson(value: unknown): string {
  if (value === undefined || typeof value === 'function') return 'null';
  if (value === null || typeof value !== 'object') return JSON.stringify(value);
  if (Array.isArray(value)) return `[${value.map(canonicalJson).join(',')}]`;
  const entries = Object.entries(value as Record<string, unknown>)
    .filter(([, v]) => v !== undefined)
    .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0));
  return `{${entries.map(([k, v]) => `${JSON.stringify(k)}:${canonicalJson(v)}`).join(',')}}`;
}
