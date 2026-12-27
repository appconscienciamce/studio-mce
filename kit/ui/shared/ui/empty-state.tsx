import * as React from 'react';
import { cn } from '@/shared/lib/utils';

/**
 * Honest empty state: says what is missing and, if somebody can fix it, how. One action at most.
 * - `page` (default): the whole block is empty; big icon and a serif title.
 * - `quiet`: inside a section; compact, small icon.
 * - `connect`: an integration is missing; says what will show up and who can connect it.
 * - `filtered`: the filters hide everything; no icon.
 */
export type EmptyStateVariant = 'page' | 'quiet' | 'connect' | 'filtered';

export function EmptyState({
  icon,
  title,
  description,
  action,
  variant = 'page',
  className,
}: {
  icon?: React.ReactNode;
  title: string;
  description?: string;
  action?: React.ReactNode;
  variant?: EmptyStateVariant;
  className?: string;
}) {
  const big = variant === 'page' || variant === 'connect';
  return (
    <div
      data-variant={variant}
      className={cn(
        'flex flex-col items-center justify-center gap-1.5 px-6 text-center',
        big ? 'py-14' : 'py-8',
        className,
      )}
    >
      {icon && variant !== 'filtered' ? (
        <div
          aria-hidden
          className={cn(
            'mb-1.5 flex items-center justify-center rounded-xl border border-border bg-gradient-to-b from-background to-muted text-subtle-foreground shadow-card',
            big ? 'size-10 [&_svg]:size-[18px]' : 'size-8 rounded-lg [&_svg]:size-4',
          )}
        >
          {icon}
        </div>
      ) : null}
      <p className={cn(variant === 'page' ? 'text-display-sm' : big ? 'text-title-md' : 'text-title-sm')}>{title}</p>
      {description ? <p className="max-w-sm text-[13px] leading-5 text-muted-foreground">{description}</p> : null}
      {action ? <div className="mt-2.5">{action}</div> : null}
    </div>
  );
}
