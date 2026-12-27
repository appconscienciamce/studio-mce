import * as React from 'react';
import { cn } from '@/shared/lib/utils';

/**
 * Dense table: 40 px rows (`compact` cells 36), 32 px overline header, 1 px dividers, numbers right-aligned
 * with `numeric`. Unknown values are an em dash, never a 0. A selected row (`data-state=selected`) gets a 2 px blue bar.
 */
export function Table({ className, ...props }: React.ComponentProps<'table'>) {
  return (
    <div data-slot="table-container" className="relative w-full overflow-x-auto">
      <table data-slot="table" className={cn('w-full caption-bottom border-collapse text-[13px]', className)} {...props} />
    </div>
  );
}

export function TableHeader({ className, ...props }: React.ComponentProps<'thead'>) {
  return <thead className={cn('sticky top-0 z-[1] bg-sidebar/80 backdrop-blur [&_tr]:border-b', className)} {...props} />;
}

export function TableBody({ className, ...props }: React.ComponentProps<'tbody'>) {
  return <tbody className={cn('[&_tr:last-child]:border-0', className)} {...props} />;
}

export function TableRow({ className, ...props }: React.ComponentProps<'tr'>) {
  return (
    <tr
      data-slot="table-row"
      className={cn('border-b border-border transition-colors hover:bg-accent/70 data-[state=selected]:bg-brand-soft/60 data-[state=selected]:shadow-[inset_2px_0_0_var(--brand)]', className)}
      {...props}
    />
  );
}

export function TableHead({
  className,
  numeric = false,
  sort,
  children,
  ...props
}: React.ComponentProps<'th'> & { numeric?: boolean; sort?: 'asc' | 'desc' | null }) {
  return (
    <th
      aria-sort={sort === 'asc' ? 'ascending' : sort === 'desc' ? 'descending' : undefined}
      className={cn(
        'h-8 whitespace-nowrap px-3 text-left align-middle text-overline text-subtle-foreground',
        numeric && 'text-right',
        sort && 'text-foreground',
        className,
      )}
      {...props}
    >
      {children}
      {sort ? <span aria-hidden className="ml-1">{sort === 'asc' ? '↑' : '↓'}</span> : null}
    </th>
  );
}

/** A value that is not known: an em dash with a hidden explanation, so it never reads as zero. */
export function Unknown({ className }: { className?: string }) {
  return (
    <span className={cn('text-subtle-foreground', className)} title="Sin dato">
      —<span className="sr-only">Sin dato</span>
    </span>
  );
}

export function TableCell({ className, numeric = false, compact = false, ...props }: React.ComponentProps<'td'> & { numeric?: boolean; compact?: boolean }) {
  return <td className={cn('px-3 py-2 align-middle', compact ? 'h-9' : 'h-10', numeric && 'text-right tabular-nums', className)} {...props} />;
}
