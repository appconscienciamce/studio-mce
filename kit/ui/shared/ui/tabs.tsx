'use client';

import * as React from 'react';
import { Tabs as TabsPrimitive, ToggleGroup as ToggleGroupPrimitive } from 'radix-ui';
import { cn } from '@/shared/lib/utils';

export const Tabs = TabsPrimitive.Root;

export function TabsList({ className, ...props }: React.ComponentProps<typeof TabsPrimitive.List>) {
  return <TabsPrimitive.List className={cn('flex items-center gap-0.5 overflow-x-auto border-b border-border [scrollbar-width:none]', className)} {...props} />;
}

export function TabsTrigger({ className, ...props }: React.ComponentProps<typeof TabsPrimitive.Trigger>) {
  return (
    <TabsPrimitive.Trigger
      className={cn(
        '-mb-px inline-flex h-9 shrink-0 items-center gap-1.5 border-b-2 border-transparent px-3 text-[13px] font-medium text-muted-foreground transition-colors duration-[var(--duration-fast)] hover:text-foreground data-[state=active]:border-foreground data-[state=active]:text-foreground',
        className,
      )}
      {...props}
    />
  );
}

export function TabsContent({ className, ...props }: React.ComponentProps<typeof TabsPrimitive.Content>) {
  return <TabsPrimitive.Content className={cn('pt-5 focus-visible:outline-none data-[state=active]:animate-page-in', className)} {...props} />;
}

/**
 * Segmented control: switches the VIEW of the same data (Tablero / Calendario, Todo / Reels / Posts). Underlined tabs
 * are for sections of a page. Controlled: keep the value in the URL, like the period. Arrow keys move between options.
 */
export function SegmentedControl({
  options,
  value,
  onValueChange,
  className,
  ...props
}: {
  options: ReadonlyArray<{ value: string; label: React.ReactNode; disabled?: boolean }>;
  value: string;
  onValueChange: (value: string) => void;
  className?: string;
  'aria-label': string;
}) {
  return (
    <ToggleGroupPrimitive.Root
      type="single"
      data-slot="segmented-control"
      value={value}
      // A single toggle group emits '' when the active item is pressed again: a segmented control always has one value.
      onValueChange={(next) => next && onValueChange(next)}
      className={cn('inline-flex items-center gap-0.5 rounded-lg bg-muted p-0.5', className)}
      {...props}
    >
      {options.map((o) => (
        <ToggleGroupPrimitive.Item
          key={o.value}
          value={o.value}
          disabled={o.disabled ?? false}
          className="inline-flex h-7 items-center justify-center gap-1.5 rounded-md px-3 text-[13px] font-medium text-muted-foreground transition-[background-color,color,box-shadow] duration-[var(--duration-fast)] hover:text-foreground disabled:cursor-not-allowed disabled:opacity-50 data-[state=on]:bg-background data-[state=on]:text-foreground data-[state=on]:shadow-card"
        >
          {o.label}
        </ToggleGroupPrimitive.Item>
      ))}
    </ToggleGroupPrimitive.Root>
  );
}
