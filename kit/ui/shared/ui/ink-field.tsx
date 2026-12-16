import { cn } from '@/shared/lib/utils';

/**
 * The ink material of the brand: a faint dot field and a blurred blue glow, used on brand panels. Decorative and
 * absolutely positioned: put it first inside a `relative overflow-hidden bg-ink` container and the content after it.
 */
export function InkField({ className }: { className?: string }) {
  return (
    <>
      <div
        aria-hidden
        className={cn(
          'pointer-events-none absolute inset-0 opacity-[0.55] [background-image:radial-gradient(rgb(255_255_255/0.09)_1px,transparent_1px)] [background-size:22px_22px] [mask-image:radial-gradient(ellipse_at_30%_40%,black_20%,transparent_75%)]',
          className,
        )}
      />
      <div aria-hidden className="pointer-events-none absolute -left-24 top-1/4 size-[320px] rounded-full bg-[#3358f0] opacity-[0.16] blur-[110px]" />
    </>
  );
}
