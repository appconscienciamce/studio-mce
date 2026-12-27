import { cookies } from 'next/headers';
import { Lock } from 'lucide-react';
import { Page } from '@/app/(app)/_components/page-header';
import { EmptyState } from '@/shared/ui/empty-state';
import { studioCapabilities } from '@/modules/studio';
import { StudioHome } from '@studio-ui/_components/studio-home';
import { harnessDeps } from '@harness/harness/deps';
import { PERSONA_COOKIE, WORKSPACE_COOKIE, contextFor, workspaceOrDefault } from '@harness/harness/personas';
import { CapabilityPanel } from './capability-panel';

export const dynamic = 'force-dynamic';

/**
 * Harness route for E0. From E1 on, the module ships its own page under business-module/src/app and this file
 * only re-exports it. [PENDIENTE: cómo recibe una página de Business el ctx y el negocio activo]
 */
export default async function StudioPage() {
  const store = await cookies();
  const ctx = contextFor(store.get(PERSONA_COOKIE)?.value);
  const workspaceId = workspaceOrDefault(store.get(WORKSPACE_COOKIE)?.value);
  const capabilities = studioCapabilities(harnessDeps().permissionScopeOf, ctx, workspaceId);

  return (
    <>
      {capabilities.canView ? (
        <StudioHome capabilities={capabilities} />
      ) : (
        <Page narrow>
          <EmptyState
            icon={<Lock />}
            title="No tenés acceso a Studio en este negocio"
            description="Si lo necesitás, pedíselo a una persona admin del negocio."
          />
        </Page>
      )}
      <CapabilityPanel capabilities={capabilities} />
    </>
  );
}
