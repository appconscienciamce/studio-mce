import { Layers } from 'lucide-react';
import { Page, PageHeader } from '@/app/(app)/_components/page-header';
import { Button } from '@/shared/ui/button';
import { EmptyState } from '@/shared/ui/empty-state';
import type { StudioCapabilities } from '@/modules/studio';

/**
 * Studio landing for one business. E0 shell: the project list and the creation flow arrive with E1.
 * Receives capabilities already computed on the server; it never decides access by itself.
 */
export function StudioHome({ capabilities }: { capabilities: StudioCapabilities }) {
  const canCreate = capabilities.use !== null;
  return (
    <Page>
      <PageHeader
        title="Studio"
        description="Historias, carruseles y reels de tu negocio, con su marca."
        actions={
          canCreate ? (
            <Button variant="primary" disabled title="Disponible en la próxima entrega">
              Nuevo proyecto
            </Button>
          ) : null
        }
      />
      <EmptyState
        icon={<Layers />}
        title="Todavía no hay proyectos"
        description={
          canCreate
            ? 'Acá vas a crear historias, carruseles y reels.'
            : 'Cuando alguien del equipo cree un proyecto, lo vas a ver acá.'
        }
      />
    </Page>
  );
}
