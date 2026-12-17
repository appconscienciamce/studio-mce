'use client';

import { useTransition } from 'react';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select';
import { setHarnessPersona, setHarnessWorkspace } from './harness-actions';

interface Option {
  value: string;
  label: string;
}

function Switcher({ label, value, options, onChange }: { label: string; value: string; options: Option[]; onChange: (v: string) => Promise<void> }) {
  const [pending, start] = useTransition();
  return (
    <label className="flex items-center gap-2 text-[13px] text-muted-foreground">
      <span>{label}</span>
      <Select value={value} disabled={pending} onValueChange={(v) => start(() => onChange(v))}>
        <SelectTrigger aria-label={label} className="h-8 min-w-48">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          {options.map((o) => (
            <SelectItem key={o.value} value={o.value}>
              {o.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </label>
  );
}

export function HarnessSwitcher(props: { persona: string; personas: Option[]; workspace: string; workspaces: Option[] }) {
  return (
    <div className="flex flex-wrap items-center gap-4">
      <Switcher label="Persona" value={props.persona} options={props.personas} onChange={setHarnessPersona} />
      <Switcher label="Negocio" value={props.workspace} options={props.workspaces} onChange={setHarnessWorkspace} />
    </div>
  );
}
