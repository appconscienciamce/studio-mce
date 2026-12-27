/**
 * Server-action boundary. Contract v1.0.0 (2026-12-16).
 *
 * `_actions/studio.ts` is yours; `runAction` is Business's. In Business the import is
 * `@/app/_lib/action`; in the harness, write a mock with this exact type at the same path.
 */
import type { AccessContext } from './access';
import type { ActionResult } from './common';
import type { StudioService } from './ports';

/** The part of Business's service registry your actions and pages may touch. */
export interface StudioServices {
  studio: StudioService;
}

/**
 * Resolves the session and `ctx` on the server, runs `work` and turns domain errors into
 * `{ ok: false, error }` with Spanish copy. Unknown errors become a generic text. Parse the input INSIDE `work`.
 */
export type RunAction = <T>(work: (env: { ctx: AccessContext; services: StudioServices }) => Promise<T>) => Promise<ActionResult<T>>;
