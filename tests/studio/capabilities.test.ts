import { describe, expect, it } from 'vitest';
import { type AccessContext, permissionScopeReference } from '@studio-kit/contracts';
import accessContexts from '@studio-kit/fixtures/access-contexts.json';
import { studioCapabilities } from '../../business-module/src/modules/studio';

const DEMO = '00000000-0000-4000-8000-000000000011';
const ctxOf = (key: keyof typeof accessContexts.contexts) => accessContexts.contexts[key] as unknown as AccessContext;
const caps = (key: keyof typeof accessContexts.contexts) => studioCapabilities(permissionScopeReference, ctxOf(key), DEMO);

describe('studioCapabilities (master spec §9)', () => {
  it('ws_admin and editor can do everything', () => {
    for (const key of ['ws_admin', 'editor'] as const) {
      expect(caps(key)).toEqual({ canView: true, use: 'all', generate: 'all', publish: 'all' });
    }
  });

  it('contributor works only on its own rows and never publishes', () => {
    expect(caps('contributor')).toEqual({ canView: true, use: 'own', generate: 'own', publish: null });
  });

  it('viewer only reads', () => {
    expect(caps('viewer')).toEqual({ canView: true, use: null, generate: null, publish: null });
  });

  it('client does not see Studio (PS-STUDIO-03)', () => {
    expect(caps('client').canView).toBe(false);
  });

  it('outsider and another business admin get nothing (PS-STUDIO-01)', () => {
    for (const key of ['outsider', 'other_admin'] as const) {
      expect(caps(key)).toEqual({ canView: false, use: null, generate: null, publish: null });
    }
  });

  it('job principals have no UI capabilities', () => {
    expect(caps('engine_job').use).toBeNull();
  });
});
