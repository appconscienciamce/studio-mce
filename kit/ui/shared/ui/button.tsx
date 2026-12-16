import * as React from 'react';
import { Slot } from 'radix-ui';
import { cva, type VariantProps } from 'class-variance-authority';
import { cn } from '@/shared/lib/utils';

export const buttonVariants = cva(
  'inline-flex shrink-0 select-none items-center justify-center gap-1.5 whitespace-nowrap rounded-md font-medium transition-[background-color,border-color,color,box-shadow,opacity,transform] duration-[var(--duration-fast)] active:scale-[0.97] disabled:pointer-events-none disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*="size-"])]:size-4 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring',
  {
    variants: {
      variant: {
        primary: 'bg-primary text-primary-foreground shadow-[var(--shadow-press),0_1px_2px_rgb(16_24_40/0.18)] hover:bg-primary/88 active:bg-primary/80',
        outline: 'bg-background shadow-[0_1px_1px_rgb(16_24_40/0.04)] ring-1 ring-inset ring-input hover:bg-accent/70 hover:ring-border-strong active:bg-accent',
        ghost: 'hover:bg-accent active:bg-secondary',
        brand: 'bg-brand text-brand-foreground shadow-[var(--shadow-press),0_1px_2px_rgb(40_72_200/0.3)] hover:bg-brand-strong',
        destructive: 'bg-destructive-soft text-destructive ring-1 ring-inset ring-destructive/30 hover:bg-destructive hover:text-white hover:ring-destructive',
        link: 'text-brand underline-offset-4 hover:underline',
      },
      size: {
        sm: 'h-7 px-2.5 text-[13px]',
        md: 'h-8 px-3 text-[13px]',
        lg: 'h-9 px-4 text-sm',
        icon: 'size-8',
        'icon-sm': 'size-7',
      },
    },
    defaultVariants: { variant: 'outline', size: 'md' },
  },
);

export interface ButtonProps extends React.ComponentProps<'button'>, VariantProps<typeof buttonVariants> {
  asChild?: boolean;
}

export function Button({ className, variant, size, asChild = false, type, ...props }: ButtonProps) {
  const Comp = asChild ? Slot.Root : 'button';
  return (
    <Comp
      data-slot="button"
      className={cn(buttonVariants({ variant, size }), className)}
      {...(asChild ? {} : { type: type ?? 'button' })}
      {...props}
    />
  );
}
