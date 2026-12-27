import { clsx, type ClassValue } from 'clsx';
import { extendTailwindMerge } from 'tailwind-merge';

// The type scale utilities (globals.css) set font-size, so they must not be mistaken for text colors:
// otherwise `cn('text-numeric-xl', 'text-destructive')` would drop the size.
const twMerge = extendTailwindMerge({
  extend: {
    classGroups: {
      'font-size': [{ text: ['display-lg', 'display-md', 'display-sm', 'title-lg', 'title-md', 'title-sm', 'body-lg', 'caption', 'overline', 'numeric-xl', 'numeric-md'] }],
    },
  },
});

/** shadcn/ui class merger. */
export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}
