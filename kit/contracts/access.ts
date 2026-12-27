/**
 * Access contract — the subset of MCE Business's authorization model that Studio uses.
 * Contract v1.0.0 (2026-12-16).
 *
 * REAL in Business: `AccessContext`, `Principal`, role names, permission names, 404/403 semantics.
 * MOCK in this kit: `authorizeReference` and `STUDIO_PERMISSION_TABLE` are a reference implementation
 * for the harness and your tests. In Business, your code calls Business's real `authorize()` (same
 * signature). The three `studio:*` permissions are PROPOSED: the MCE Business team adds them to the
 * real permission table. Do not ship your own authorization logic.
 */
import { ForbiddenError, NotFoundError } from './errors';

export type OrgId = string;
export type WorkspaceId = string;
export type UserId = string;

/** Workspace roles, weakest to strongest. `client` is an external read-only viewer of shared rows. */
export const WS_ROLES = ['client', 'viewer', 'contributor', 'editor', 'ws_admin'] as const;
export type WsRole = (typeof WS_ROLES)[number];

/** Org roles exist in Business but Studio never checks them directly (org roles imply workspace roles). */
export type OrgRole = string;

/** Studio permissions (PROPOSED, added to Business by the MCE team). */
export const STUDIO_PERMISSIONS = ['studio:use', 'studio:generate', 'studio:publish'] as const;
export type StudioPermission = (typeof STUDIO_PERMISSIONS)[number];

/** Subset of Business workspace permissions that Studio code may reference. */
export type WsPermission = 'workspace:read' | 'workspace:read_internal' | 'proposal:decide' | StudioPermission;

/**
 * Job principals: a background job working on ONE workspace with a fixed permission ceiling.
 * `studio_engine` (runner callbacks) and `studio_sweep` (deadline sweep) are PROPOSED keys that the
 * MCE team adds to Business. Only Business code builds job principals; never from a request.
 */
export type StudioJobKey = 'studio_engine' | 'studio_sweep';

export type Principal =
  | { kind: 'user'; userId: UserId }
  | { kind: 'agent'; agentKey: string; runId: string; onBehalfOfUserId: UserId }
  | { kind: 'job'; jobKey: StudioJobKey; workspaceId: WorkspaceId };

/**
 * Resolved once per request by Business, server-side. Never built from client input.
 * `workspaceRoles` already contains the EFFECTIVE role (max over all sources).
 */
export interface AccessContext {
  principal: Principal;
  orgRoles: Readonly<Record<OrgId, OrgRole>>;
  workspaceRoles: Readonly<Record<WorkspaceId, WsRole>>;
}

export type PermissionScope = 'all' | 'own';

/**
 * Reference table (D6). `own` = the actor may only act on rows they created (`created_by_user_id`);
 * the use case must check that AFTER `authorize()` passes.
 * `client` has no entry anywhere: it never sees Studio in the MVP.
 */
export const STUDIO_PERMISSION_TABLE: Readonly<Record<WsPermission, Partial<Record<WsRole, PermissionScope>>>> = {
  'workspace:read': { client: 'all', viewer: 'all', contributor: 'all', editor: 'all', ws_admin: 'all' },
  'workspace:read_internal': { viewer: 'all', contributor: 'all', editor: 'all', ws_admin: 'all' },
  'proposal:decide': { contributor: 'own', editor: 'all', ws_admin: 'all' },
  'studio:use': { contributor: 'own', editor: 'all', ws_admin: 'all' },
  'studio:generate': { contributor: 'own', editor: 'all', ws_admin: 'all' },
  'studio:publish': { editor: 'all', ws_admin: 'all' },
};

/**
 * Permission ceiling for job principals (reference). Deliberately READ-only: no `studio:*` permission ever
 * authorizes a callback. Writes from jobs are allowed only by `assertJobPrincipal` + the run check (see
 * `EngineRun` in ports.ts).
 */
export const STUDIO_JOB_PERMISSIONS: Readonly<Record<StudioJobKey, readonly WsPermission[]>> = {
  studio_engine: ['workspace:read_internal'],
  studio_sweep: ['workspace:read_internal'],
};

/** Signature of Business's real `authorize()`. Throws; returns nothing. */
export type Authorize = (ctx: AccessContext, permission: WsPermission, workspaceId: WorkspaceId) => void;

/** Signature of Business's scope helper: 'all' | 'own' | null (null = no permission). */
export type PermissionScopeOf = (ctx: AccessContext, permission: WsPermission, workspaceId: WorkspaceId) => PermissionScope | null;

/** The acting person: for agents, the human they act for; jobs have none. */
export function actorUserId(ctx: AccessContext): UserId | null {
  if (ctx.principal.kind === 'user') return ctx.principal.userId;
  if (ctx.principal.kind === 'agent') return ctx.principal.onBehalfOfUserId;
  return null;
}

/**
 * MOCK / REFERENCE implementation of the 404/403 semantics. Use it in the harness and tests only.
 * - job principal: only its own workspace and only its ceiling, otherwise 404.
 * - user/agent without any role in the workspace: 404 (existence not revealed).
 * - role without the permission: 403.
 * - `own` scope PASSES here; the use case must then verify ownership.
 */
export const authorizeReference: Authorize = (ctx, permission, workspaceId) => {
  if (ctx.principal.kind === 'job') {
    if (ctx.principal.workspaceId !== workspaceId) throw new NotFoundError();
    if (!STUDIO_JOB_PERMISSIONS[ctx.principal.jobKey].includes(permission)) throw new NotFoundError();
    return;
  }
  const role = ctx.workspaceRoles[workspaceId];
  if (!role) throw new NotFoundError();
  if (!STUDIO_PERMISSION_TABLE[permission]?.[role]) throw new ForbiddenError();
};

/** MOCK / REFERENCE scope helper matching `authorizeReference`. */
export const permissionScopeReference: PermissionScopeOf = (ctx, permission, workspaceId) => {
  if (ctx.principal.kind === 'job') return null;
  const role = ctx.workspaceRoles[workspaceId];
  if (!role) return null;
  return STUDIO_PERMISSION_TABLE[permission]?.[role] ?? null;
};

/**
 * Typical own-scope check after authorize(): contributors may only touch rows they created.
 * Throws 403 (the person can see the workspace, so existence is not secret inside it).
 */
export function assertOwnScope(
  scopeOf: PermissionScopeOf,
  ctx: AccessContext,
  permission: WsPermission,
  workspaceId: WorkspaceId,
  createdByUserId: UserId,
): void {
  const scope = scopeOf(ctx, permission, workspaceId);
  if (scope === 'all') return;
  if (scope === 'own' && actorUserId(ctx) === createdByUserId) return;
  throw new ForbiddenError();
}

/**
 * Guard of every job callback. Throws 404 unless the principal is THAT job key on THAT workspace
 * (`workspaceId` comes from the job row). Pure and framework-free: ship it as is.
 */
export function assertJobPrincipal(ctx: AccessContext, jobKey: StudioJobKey, workspaceId: WorkspaceId): void {
  const p = ctx.principal;
  if (p.kind !== 'job' || p.jobKey !== jobKey || p.workspaceId !== workspaceId) throw new NotFoundError();
}
