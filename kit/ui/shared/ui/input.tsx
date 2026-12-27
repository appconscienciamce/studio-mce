import * as React from 'react';
import { cn } from '@/shared/lib/utils';

// The border is an inset ring: it takes no space, so the 1px -> 2px focus
// step moves nothing. 16px under 640px stops iOS from zooming in on focus.
const field =
  'w-full rounded-md border-0 bg-background px-2.5 text-[13px] text-foreground ring-1 ring-inset ring-input placeholder:text-placeholder transition-[box-shadow,background-color] duration-[var(--duration-fast)] hover:ring-border-strong focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand disabled:cursor-not-allowed disabled:bg-muted disabled:opacity-60 aria-invalid:ring-destructive max-sm:text-base';

export function Input({ className, type = 'text', ...props }: React.ComponentProps<'input'>) {
  return <input type={type} data-slot="input" className={cn(field, 'h-8', className)} {...props} />;
}

export function Textarea({ className, ...props }: React.ComponentProps<'textarea'>) {
  return <textarea data-slot="textarea" className={cn(field, 'min-h-20 py-1.5 leading-5', className)} {...props} />;
}

export function Label({ className, ...props }: React.ComponentProps<'label'>) {
  return (
    <label data-slot="label" className={cn('text-xs font-medium text-muted-foreground', className)} {...props} />
  );
}

/** Label + control + hint/error, the one form-row layout used across the app. */
export function Field({
  label,
  htmlFor,
  hint,
  error,
  className,
  children,
}: {
  label: string;
  htmlFor?: string;
  hint?: string;
  error?: string | undefined;
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <div className={cn('flex flex-col gap-1.5', className)}>
      <Label htmlFor={htmlFor}>{label}</Label>
      {children}
      {error ? (
        <p className="text-xs text-destructive" role="alert">
          {error}
        </p>
      ) : hint ? (
        <p className="text-xs text-subtle-foreground">{hint}</p>
      ) : null}
    </div>
  );
}
