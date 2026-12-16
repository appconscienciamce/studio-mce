/**
 * Domain errors — same class names, status codes and semantics as MCE Business.
 * Contract v1.0.0 (2026-12-16).
 *
 * In Business these classes live in a shared module; when your code is copied into Business the
 * import path changes from `kit/contracts/errors` to Business's own path (the MCE team does that
 * rewrite). Keep the class names and constructor signatures EXACTLY as below.
 *
 * Messages are ENGLISH and stable: Business maps them to Spanish UI copy.
 * Every message a person can act on must appear in STUDIO_MESSAGES_ES (bottom of this file) so the
 * MCE team can merge it into Business's table.
 */

/** No access to the resource OR it does not exist: HTTP 404. Never reveals existence. */
export class NotFoundError extends Error {
  readonly status = 404;
  constructor(message = 'Not found') {
    super(message);
    this.name = 'NotFoundError';
  }
}

/** Access to the workspace, but not to this action: HTTP 403. */
export class ForbiddenError extends Error {
  readonly status = 403;
  constructor(message = 'Forbidden') {
    super(message);
    this.name = 'ForbiddenError';
  }
}

/** Invalid input: HTTP 400. */
export class ValidationError extends Error {
  readonly status: number = 400;
  constructor(message = 'Invalid input') {
    super(message);
    this.name = 'ValidationError';
  }
}

/** Cool-down or daily limit reached: logical 429. Nothing was done; the caller waits. */
export class RateLimitedError extends ValidationError {
  override readonly status: number = 429;
  constructor(message = 'Rate limited') {
    super(message);
    this.name = 'RateLimitedError';
  }
}

/** Stale write (optimistic concurrency): HTTP 409. The caller reloads and retries. */
export class ConflictError extends Error {
  readonly status = 409;
  constructor(message = 'Conflict') {
    super(message);
    this.name = 'ConflictError';
  }
}

/**
 * Proposed Spanish (Rioplatense, voseo, no exclamation marks) copy for Studio error messages.
 * Key = regex source matched against the English message; value = UI text.
 * MCE merges these into Business's message table; unknown messages become a generic text.
 */
export const STUDIO_MESSAGES_ES: ReadonlyArray<readonly [string, string]> = [
  ['Studio project version is stale', 'Alguien guardó una versión más nueva. Recargá para ver los cambios.'],
  ['Invalid studio document', 'El diseño tiene datos que no son válidos. Revisá las capas marcadas.'],
  ['Studio document too large', 'El diseño es demasiado grande para guardarlo. Sacá capas o páginas.'],
  ['Studio file type not allowed', 'Ese tipo de archivo no está permitido en Studio.'],
  ['Studio file too large', 'El archivo supera el tamaño máximo permitido.'],
  ['Studio media too long', 'El video supera la duración máxima permitida.'],
  ['Studio export does not match', 'La exportación no coincide con el diseño. Probá exportar de nuevo.'],
  ['Studio job already running', 'Ya hay un proceso en curso en este negocio. Esperá a que termine.'],
  ['Studio job cannot be canceled', 'Ese proceso ya terminó.'],
  ['Studio budget exceeded', 'Se alcanzó el tope de consumo. Pedile a una persona admin que lo revise.'],
  ['Studio AI is paused', 'La IA está pausada para esta organización.'],
  ['Studio rate limited', 'Hiciste muchos pedidos seguidos. Probá de nuevo en unos minutos.'],
  ['Studio publication requires approval', 'La publicación necesita una aprobación antes de salir.'],
  ['Studio publication not allowed for this account', 'Esta cuenta todavía no está habilitada para publicar.'],
  ['Studio idempotency key reused', 'Ese pedido ya se envió con otros datos. Recargá y probá de nuevo.'],
  ['Studio asset not ready', 'Uno de los archivos todavía no está listo o fue archivado. Elegí otro.'],
  ['Studio asset not available', 'Uno de los archivos no está disponible en este negocio.'],
  ['Studio file already registered', 'Ese archivo ya está en uso en otro proyecto.'],
  ['Studio export is not valid', 'La exportación no cumple los requisitos de formato o tamaño. Probá de nuevo.'],
  ['Studio publication changed after approval', 'La publicación cambió después de aprobarse. Pedí la aprobación de nuevo.'],
  ['Studio publication approval expired', 'La aprobación venció. Pedila de nuevo.'],
  ['Studio publication needs another approver', 'Tiene que aprobarla otra persona del equipo.'],
  ['Studio requires a business workspace', 'Elegí un negocio para usar Studio.'],
  ['Studio content piece belongs to another workspace', 'Esa pieza de contenido no es de este negocio.'],
];
