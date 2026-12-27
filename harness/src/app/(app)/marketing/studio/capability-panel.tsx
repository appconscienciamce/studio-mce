import { Page, Section } from '@/app/(app)/_components/page-header';
import { Badge } from '@/shared/ui/badge';
import type { StudioCapabilities } from '@/modules/studio';

const LABELS: Array<[keyof Omit<StudioCapabilities, 'canView'>, string]> = [
  ['use', 'Crear y editar'],
  ['generate', 'IA y procesos'],
  ['publish', 'Publicar'],
];

function scopeText(scope: StudioCapabilities['use']): string {
  if (scope === 'all') return 'Todo el negocio';
  if (scope === 'own') return 'Solo lo propio';
  return 'Sin permiso';
}

/** Harness only: shows what the selected persona may do, to check the permission table at a glance. */
export function CapabilityPanel({ capabilities }: { capabilities: StudioCapabilities }) {
  return (
    <Page className="pt-0">
      <Section title="Permisos de esta persona (solo desarrollo)">
        <ul className="divide-y divide-border">
          <li className="flex items-center justify-between px-4 py-2.5 text-[13px]">
            <span>Ver Studio</span>
            <Badge tone={capabilities.canView ? 'success' : 'neutral'}>{capabilities.canView ? 'Sí' : 'No'}</Badge>
          </li>
          {LABELS.map(([key, label]) => (
            <li key={key} className="flex items-center justify-between px-4 py-2.5 text-[13px]">
              <span>{label}</span>
              <Badge tone={capabilities[key] === 'all' ? 'success' : capabilities[key] === 'own' ? 'info' : 'neutral'}>
                {scopeText(capabilities[key])}
              </Badge>
            </li>
          ))}
        </ul>
      </Section>
    </Page>
  );
}
