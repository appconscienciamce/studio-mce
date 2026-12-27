import type { AccessContext, PermissionScope, PermissionScopeOf, WorkspaceId } from '@studio-kit/contracts';

/**
 * What a person may do in Studio for one business, for the UI only (show or hide actions).
 * Never authorization: every use case calls `authorize()` again on the server.
 */
export interface StudioCapabilities {
  /** `workspace:read_internal`. Without it Studio is hidden and its pages answer 403. */
  canView: boolean;
  /** `studio:use`: create and edit projects, upload images, export. `own` = only rows the person created. */
  use: PermissionScope | null;
  /** `studio:generate`: AI drafts and every job, `probe` included. */
  generate: PermissionScope | null;
  /** `studio:publish`: create and approve publications. */
  publish: PermissionScope | null;
}

export function studioCapabilities(scopeOf: PermissionScopeOf, ctx: AccessContext, workspaceId: WorkspaceId): StudioCapabilities {
  const canView = scopeOf(ctx, 'workspace:read_internal', workspaceId) !== null;
  if (!canView) return { canView: false, use: null, generate: null, publish: null };
  return {
    canView,
    use: scopeOf(ctx, 'studio:use', workspaceId),
    generate: scopeOf(ctx, 'studio:generate', workspaceId),
    publish: scopeOf(ctx, 'studio:publish', workspaceId),
  };
}
