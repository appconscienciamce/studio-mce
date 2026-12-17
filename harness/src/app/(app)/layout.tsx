import { cookies } from 'next/headers';
import { Layers } from 'lucide-react';
import {
  PERSONAS,
  PERSONA_COOKIE,
  WORKSPACES,
  WORKSPACE_COOKIE,
  personaKeyOrDefault,
  workspaceOrDefault,
} from '@harness/harness/personas';
import { HarnessSwitcher } from './harness-switcher';

/**
 * FAKE shell, development only. In Business, Studio renders inside the real sidebar and topbar
 * (design system V1); none of this is delivered.
 */
export default async function FakeShell({ children }: { children: React.ReactNode }) {
  const store = await cookies();
  const persona = personaKeyOrDefault(store.get(PERSONA_COOKIE)?.value);
  const workspace = workspaceOrDefault(store.get(WORKSPACE_COOKIE)?.value);
  return (
    <div className="flex min-h-dvh flex-col">
      <div role="note" className="bg-warning-soft px-4 py-1.5 text-center text-[12px] text-warning-ink">
        Shell de desarrollo: no es MCE Business. Datos sintéticos del kit.
      </div>
      <div className="flex flex-1">
        <nav aria-label="Navegación de desarrollo" className="hidden w-56 shrink-0 border-r border-border bg-sidebar p-3 md:block">
          <a
            href="/marketing/studio"
            className="flex items-center gap-2 rounded-md bg-accent px-2.5 py-1.5 text-[13px] font-medium text-foreground"
          >
            <Layers className="size-4" aria-hidden />
            Studio
          </a>
        </nav>
        <div className="flex min-w-0 flex-1 flex-col">
          <header className="flex min-h-12 items-center border-b border-border px-4 py-2">
            <HarnessSwitcher
              persona={persona}
              personas={PERSONAS.map((p) => ({ value: p.key, label: p.name }))}
              workspace={workspace}
              workspaces={WORKSPACES.map((w) => ({ value: w.id, label: w.name }))}
            />
          </header>
          <main className="min-w-0 flex-1">{children}</main>
        </div>
      </div>
    </div>
  );
}
