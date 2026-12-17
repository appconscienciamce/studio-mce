// Development identities from kit/fixtures. In Business, `ctx` is resolved from the session; here a cookie
// picks one of the synthetic personas. The cookie is a dev convenience, never authorization.
import type { AccessContext, WorkspaceId } from '@studio-kit/contracts';
import accessContexts from '@studio-kit/fixtures/access-contexts.json';
import users from '@studio-kit/fixtures/users.json';
import workspaces from '@studio-kit/fixtures/workspaces.json';

export const PERSONA_COOKIE = 'harness_persona';
export const WORKSPACE_COOKIE = 'harness_workspace';

type ContextKey = keyof typeof accessContexts.contexts;

export interface Persona {
  key: string;
  name: string;
}

/** The 8 human personas of the fixture (job and agent principals are for tests, not for the selector). */
export const PERSONAS: Persona[] = users.users.map((u) => ({ key: u.key, name: u.name }));

export const WORKSPACES = workspaces.workspaces.map((w) => ({ id: w.id as WorkspaceId, name: w.name, kind: w.kind }));

export const DEFAULT_PERSONA = 'ws_admin';
export const DEFAULT_WORKSPACE = WORKSPACES[0]!.id;

export function contextFor(personaKey: string | undefined): AccessContext {
  const key = (personaKey && personaKey in accessContexts.contexts ? personaKey : DEFAULT_PERSONA) as ContextKey;
  return accessContexts.contexts[key] as unknown as AccessContext;
}

export function personaKeyOrDefault(value: string | undefined): string {
  return PERSONAS.some((p) => p.key === value) ? value! : DEFAULT_PERSONA;
}

export function workspaceOrDefault(value: string | undefined): WorkspaceId {
  return (WORKSPACES.find((w) => w.id === value)?.id ?? DEFAULT_WORKSPACE) as WorkspaceId;
}
