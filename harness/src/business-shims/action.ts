// Mock of Business's `@/app/_lib/action` with the exact `RunAction` type of the kit (kit/contracts/actions.ts).
import 'server-only';
import { cookies } from 'next/headers';
import {
  ConflictError,
  ForbiddenError,
  NotFoundError,
  type RunAction,
  STUDIO_MESSAGES_ES,
  type StudioService,
  ValidationError,
} from '@studio-kit/contracts';
import { PERSONA_COOKIE, contextFor } from '@harness/harness/personas';

const GENERIC = 'Algo salió mal. Probá de nuevo en unos minutos.';

function spanish(error: unknown): string {
  if (error instanceof NotFoundError) return 'No encontramos eso en este negocio.';
  if (error instanceof ForbiddenError) return 'No tenés permiso para hacer esto.';
  if (error instanceof ValidationError || error instanceof ConflictError) {
    const hit = STUDIO_MESSAGES_ES.find(([pattern]) => new RegExp(pattern).test(error.message));
    // Unknown messages are internal (English, may carry ids): the person sees a generic text instead.
    return hit ? hit[1] : 'Revisá los datos e intentá de nuevo.';
  }
  return GENERIC;
}

/** The module's StudioService is built from E1 on; until then any call says so. */
const pendingStudio = new Proxy({} as StudioService, {
  get(_t, prop) {
    return () => Promise.reject(new Error(`StudioService.${String(prop)} is not implemented yet`));
  },
});

export const runAction: RunAction = async (work) => {
  const store = await cookies();
  const ctx = contextFor(store.get(PERSONA_COOKIE)?.value);
  try {
    return { ok: true, data: await work({ ctx, services: { studio: pendingStudio } }) };
  } catch (error) {
    return { ok: false, error: spanish(error) };
  }
};
