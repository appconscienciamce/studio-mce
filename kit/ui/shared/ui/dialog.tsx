'use client';

import * as React from 'react';
import { Dialog as DialogPrimitive } from 'radix-ui';
import { X } from 'lucide-react';
import { cn } from '@/shared/lib/utils';

export const Dialog = DialogPrimitive.Root;
export const DialogTrigger = DialogPrimitive.Trigger;
export const DialogClose = DialogPrimitive.Close;

const fade =
  'data-[state=open]:animate-in data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=open]:fade-in-0 duration-[240ms] ease-(--ease-out)';

/**
 * Dialog. Centered with `shadow-overlay` over `--overlay`; under 640 px it becomes a bottom sheet
 * (rounded top corners, safe area, `--ease-drawer`). `variant="palette"` is the command palette: high on the screen
 * (20 %), never a bottom sheet, and it does NOT animate (it opens a hundred times a day).
 */
export function DialogContent({
  className,
  children,
  variant = 'default',
  ...props
}: React.ComponentProps<typeof DialogPrimitive.Content> & { variant?: 'default' | 'palette' }) {
  const palette = variant === 'palette';
  return (
    <DialogPrimitive.Portal>
      <DialogPrimitive.Overlay className={cn('fixed inset-0 z-50 bg-overlay', !palette && fade)} />
      <DialogPrimitive.Content
        className={cn(
          'fixed z-50 flex flex-col gap-4 overflow-y-auto border border-border bg-popover shadow-overlay',
          palette
            ? 'left-1/2 top-[20vh] max-h-[70vh] w-[calc(100%-2rem)] max-w-[640px] -translate-x-1/2 rounded-xl'
            : [
                fade,
                'p-5 data-[state=closed]:zoom-out-95 data-[state=open]:zoom-in-95',
                'left-1/2 top-[12vh] max-h-[80vh] w-[calc(100%-2rem)] max-w-lg -translate-x-1/2 rounded-xl',
                // Bottom sheet on phones: slides up instead of zooming, respects the home indicator.
                'max-sm:inset-x-0 max-sm:bottom-0 max-sm:left-0 max-sm:top-auto max-sm:max-h-[90dvh] max-sm:w-full max-sm:max-w-none max-sm:translate-x-0 max-sm:rounded-b-none max-sm:rounded-t-2xl max-sm:border-x-0 max-sm:border-b-0 max-sm:pb-[max(1.25rem,env(safe-area-inset-bottom))]',
                'max-sm:ease-(--ease-drawer) max-sm:data-[state=closed]:zoom-out-100 max-sm:data-[state=open]:zoom-in-100 max-sm:data-[state=closed]:slide-out-to-bottom max-sm:data-[state=open]:slide-in-from-bottom',
              ],
          className,
        )}
        {...props}
      >
        {children}
        <DialogPrimitive.Close
          className="absolute right-3 top-3 inline-flex size-8 items-center justify-center rounded-md text-subtle-foreground transition-colors duration-[120ms] hover:bg-accent hover:text-foreground max-sm:size-11 max-sm:right-2 max-sm:top-2"
          aria-label="Cerrar"
        >
          <X className="size-4" />
        </DialogPrimitive.Close>
      </DialogPrimitive.Content>
    </DialogPrimitive.Portal>
  );
}

export function DialogHeader({ className, ...props }: React.ComponentProps<'div'>) {
  return <div className={cn('flex flex-col gap-1 pr-8 max-sm:pr-10', className)} {...props} />;
}

export function DialogFooter({ className, ...props }: React.ComponentProps<'div'>) {
  return <div className={cn('flex items-center justify-end gap-2 max-sm:flex-col-reverse max-sm:items-stretch', className)} {...props} />;
}

export function DialogTitle({ className, ...props }: React.ComponentProps<typeof DialogPrimitive.Title>) {
  return <DialogPrimitive.Title className={cn('text-title-md', className)} {...props} />;
}

export function DialogDescription({ className, ...props }: React.ComponentProps<typeof DialogPrimitive.Description>) {
  return <DialogPrimitive.Description className={cn('text-[13px] leading-5 text-muted-foreground', className)} {...props} />;
}
