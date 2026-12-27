import * as React from 'react';
import { Sparkles } from 'lucide-react';
import { cva, type VariantProps } from 'class-variance-authority';
import { cn } from '@/shared/lib/utils';

/**
 * Status pill: dot + text, never color alone (the label is always visible). Color is reserved for real
 * state: success / warning / danger / info; everything else is neutral.
 */
const badgeVariants = cva(
  'inline-flex h-5 shrink-0 items-center gap-1.5 whitespace-nowrap rounded-full border px-2 text-xs font-medium',
  {
    variants: {
      tone: {
        neutral: 'border-border bg-muted text-muted-foreground',
        info: 'border-transparent bg-brand-soft text-brand-strong',
        success: 'border-transparent bg-success-soft text-success-ink',
        warning: 'border-transparent bg-warning-soft text-warning-ink',
        danger: 'border-transparent bg-destructive-soft text-destructive',
        outline: 'border-border bg-background text-muted-foreground',
        // Proposed by an agent until a person approves it: a spark instead of a dot.
        ai: 'border-transparent bg-ai-soft text-brand-strong',
      },
    },
    defaultVariants: { tone: 'neutral' },
  },
);

const dotTone: Record<NonNullable<VariantProps<typeof badgeVariants>['tone']>, string> = {
  neutral: 'bg-subtle-foreground',
  info: 'bg-brand',
  success: 'bg-success',
  warning: 'bg-warning',
  danger: 'bg-destructive',
  outline: 'bg-subtle-foreground',
  ai: 'bg-ai',
};

export type BadgeTone = NonNullable<VariantProps<typeof badgeVariants>['tone']>;

export function Badge({
  className,
  tone,
  dot = false,
  children,
  ...props
}: React.ComponentProps<'span'> & VariantProps<typeof badgeVariants> & { dot?: boolean }) {
  return (
    <span data-slot="badge" className={cn(badgeVariants({ tone }), className)} {...props}>
      {tone === 'ai' ? <Sparkles aria-hidden className="size-3 shrink-0" /> : dot ? <span aria-hidden className={cn('size-1.5 rounded-full', dotTone[tone ?? 'neutral'])} /> : null}
      {children}
    </span>
  );
}
