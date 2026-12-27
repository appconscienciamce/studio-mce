'use client';

import * as React from 'react';
import { applyTheme, readThemePreference } from '@/shared/lib/theme';

/** Follows the operating system while the preference is "system", and other tabs when the choice changes. */
export function ThemeSync() {
  React.useEffect(() => {
    const media = window.matchMedia('(prefers-color-scheme: dark)');
    const sync = () => applyTheme(readThemePreference());
    media.addEventListener('change', sync);
    window.addEventListener('storage', sync);
    return () => {
      media.removeEventListener('change', sync);
      window.removeEventListener('storage', sync);
    };
  }, []);
  return null;
}
