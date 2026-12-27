import * as React from 'react';
import { cn } from '@/shared/lib/utils';

/**
 * Standard page frame: consistent gutters and max width.
 * It fills the screen up to 1800px. `narrow` (720) is for a page that is one short form, `full` fluid for boards.
 * What is read or typed in lines (a long text, a form) limits its own width inside the page.
 */
export function Page({
  children,
  narrow = false,
  full = false,
  className,
}: {
  children: React.ReactNode;
  narrow?: boolean;
  full?: boolean;
  className?: string;
}) {
  return (
    <div
      className={cn(
        'mx-auto w-full animate-page-in px-4 py-5 md:px-8 md:py-7',
        full ? 'max-w-none md:px-6' : narrow ? 'max-w-[720px]' : 'max-w-[1800px]',
        className,
      )}
    >
      {children}
    </div>
  );
}

export function PageHeader({
  title,
  description,
  actions,
  icon,
  className,
}: {
  title: string;
  description?: React.ReactNode;
  actions?: React.ReactNode;
  icon?: React.ReactNode;
  className?: string;
}) {
  return (
    <header className={cn('mb-6 flex flex-wrap items-start justify-between gap-3', className)}>
      <div className="flex min-w-0 items-start gap-3">
        {icon}
        <div className="min-w-0">
          <h1 title={title} className="line-clamp-2 text-title-lg wrap-anywhere">{title}</h1>
          {description ? <p className="mt-0.5 max-w-[100ch] text-[13px] leading-5 text-muted-foreground">{description}</p> : null}
        </div>
      </div>
      {actions ? <div className="flex max-w-full flex-wrap items-center gap-2">{actions}</div> : null}
    </header>
  );
}

/** A bordered block with a title row (1px border, no shadow). */
export function Section({
  title,
  count,
  action,
  children,
  className,
  bodyClassName,
}: {
  title: string;
  count?: number;
  action?: React.ReactNode;
  children: React.ReactNode;
  className?: string;
  bodyClassName?: string;
}) {
  return (
    <section className={cn('overflow-hidden rounded-xl border border-border bg-card shadow-card', className)}>
      <div className="flex h-10 items-center gap-2 border-b border-border px-4">
        <h2 className="text-title-sm">{title}</h2>
        {count !== undefined ? <span className="min-w-5 rounded-full bg-muted px-1.5 text-center text-[11px] font-medium leading-5 tabular-nums text-muted-foreground">{count}</span> : null}
        {action ? <div className="ml-auto">{action}</div> : null}
      </div>
      <div className={bodyClassName}>{children}</div>
    </section>
  );
}
