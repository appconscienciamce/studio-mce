import * as React from 'react';
import { Sparkles, type LucideIcon } from 'lucide-react';
import { cn } from '@/shared/lib/utils';

const sizes = { xs: 'size-4 text-[8px]', sm: 'size-5 text-[9px]', md: 'size-6 text-[10px]', lg: 'size-8 text-xs', xl: 'size-12 text-base', '2xl': 'size-16 text-xl' } as const;

/** Soft, deterministic tint per person so lists are scannable without being colorful. */
const tints = [
  'bg-gradient-to-br from-[#e6edff] to-[#d5e0ff] text-[#2848c8] dark:from-[#1a2233] dark:to-[#233a6b] dark:text-[#94b9ff] ring-[#2848c8]/10',
  'bg-gradient-to-br from-[#e3f6ec] to-[#cfeedd] text-[#0c7a4b] dark:from-[#11261d] dark:to-[#17402e] dark:text-[#5fdba5] ring-[#0c7a4b]/10',
  'bg-gradient-to-br from-[#fff4d6] to-[#ffe9ae] text-[#8a5d00] dark:from-[#2a2208] dark:to-[#47380c] dark:text-[#f5c94d] ring-[#8a5d00]/10',
  'bg-gradient-to-br from-[#f1e6ff] to-[#e4d1fb] text-[#6d35ad] dark:from-[#241a36] dark:to-[#3a2860] dark:text-[#c3a8ff] ring-[#6d35ad]/10',
  'bg-gradient-to-br from-[#ffe9e7] to-[#ffd6d3] text-[#b3262e] dark:from-[#2a1717] dark:to-[#4a2323] dark:text-[#ff9a98] ring-[#b3262e]/10',
  'bg-gradient-to-br from-[#eceef2] to-[#dde0e7] text-[#383e47] dark:from-[#2a2d33] dark:to-[#383e47] dark:text-[#c7cdd6] ring-[#383e47]/10',
];

export function initialsOf(name: string | null | undefined, email?: string | null): string {
  const source = (name ?? '').trim() || (email ?? '').split('@')[0] || '?';
  const parts = source.split(/[\s._-]+/).filter(Boolean);
  const letters = parts.length > 1 ? `${parts[0]![0]}${parts[1]![0]}` : source.slice(0, 2);
  return letters.toUpperCase();
}

function tintFor(seed: string): string {
  let h = 0;
  for (let i = 0; i < seed.length; i += 1) h = (h * 31 + seed.charCodeAt(i)) >>> 0;
  return tints[h % tints.length]!;
}

/** Circle for people, rounded square (`shape="square"`) for businesses; initials when there is no image. */
export function Avatar({
  name,
  email,
  src,
  size = 'md',
  shape = 'circle',
  className,
}: {
  name?: string | null;
  email?: string | null;
  src?: string | null;
  size?: keyof typeof sizes;
  shape?: 'circle' | 'square';
  className?: string;
}) {
  const label = name || email || 'Sin asignar';
  const base = cn(
    'inline-flex shrink-0 items-center justify-center overflow-hidden font-semibold ring-1 ring-inset',
    shape === 'circle' ? 'rounded-full' : size === 'xl' || size === '2xl' ? 'rounded-xl' : 'rounded-md',
    sizes[size],
    className,
  );
  if (src) {
    // eslint-disable-next-line @next/next/no-img-element -- remote avatar, tiny
    return <img src={src} alt={label} className={cn(base, 'object-cover')} />;
  }
  return (
    <span role="img" aria-label={label} className={cn(base, tintFor(label))}>
      {initialsOf(name, email)}
    </span>
  );
}

const agentGlyph = { xs: 'size-2.5', sm: 'size-3', md: 'size-3.5', lg: 'size-4', xl: 'size-6', '2xl': 'size-8' } as const;

/**
 * AI agents: an ink square with the area glyph (never a photo or a face). `spark` adds the blue spark.
 */
export function AgentAvatar({
  label,
  icon: Icon,
  spark = false,
  size = 'md',
  className,
}: {
  label: string;
  icon?: LucideIcon;
  spark?: boolean;
  size?: keyof typeof sizes;
  className?: string;
}) {
  const Glyph = Icon ?? Sparkles;
  return (
    <span
      role="img"
      aria-label={label}
      className={cn(
        'relative inline-flex shrink-0 items-center justify-center bg-ink text-ink-foreground ring-1 ring-inset ring-ink-border',
        size === 'xl' || size === '2xl' ? 'rounded-xl' : 'rounded-md',
        sizes[size],
        className,
      )}
    >
      <Glyph aria-hidden className={cn(agentGlyph[size], spark && !Icon && 'text-brand')} />
      {spark && Icon ? <Sparkles aria-hidden className="absolute -right-0.5 -top-0.5 size-2.5 text-brand" /> : null}
    </span>
  );
}

/** Overlapping avatars with a "+N" tail. Children are `Avatar`s; `max` caps how many are drawn. */
export function AvatarGroup({ children, max = 4, className }: { children: React.ReactNode; max?: number; className?: string }) {
  const items = React.Children.toArray(children);
  const shown = items.slice(0, max);
  const extra = items.length - shown.length;
  return (
    <div className={cn('flex items-center -space-x-1.5', className)}>
      {shown.map((child, i) => (
        <span key={i} className="inline-flex rounded-full ring-2 ring-card">
          {child}
        </span>
      ))}
      {extra > 0 ? (
        <span className="inline-flex size-6 items-center justify-center rounded-full bg-muted text-[10px] font-semibold tabular-nums text-muted-foreground ring-2 ring-card">
          +{extra}
        </span>
      ) : null}
    </div>
  );
}
