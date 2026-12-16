'use client';

import { Toaster as Sonner, type ToasterProps } from 'sonner';

/**
 * Toast: ink surface with `--ink-border` (never a shadow on ink), radius 12, bottom-right
 * (bottom-center on phones, above the safe area), 4 s, at most 3 visible. Reversible actions offer "Deshacer".
 */
export function Toaster(props: ToasterProps) {
  return (
    <Sonner
      position="bottom-right"
      duration={4000}
      visibleToasts={3}
      mobileOffset={{ bottom: 'max(16px, env(safe-area-inset-bottom))', left: 16, right: 16 }}
      toastOptions={{
        classNames: {
          toast: '!rounded-xl !border !border-ink-border !bg-ink !text-ink-foreground !text-[13px] !shadow-none !font-sans',
          title: '!font-medium',
          description: '!text-ink-muted',
          actionButton: '!bg-ink-foreground !text-ink',
          cancelButton: '!bg-ink-raised !text-ink-muted',
          error: '!border-destructive/50',
        },
      }}
      {...props}
    />
  );
}
