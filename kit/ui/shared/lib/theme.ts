/**
 * Theme preference. Three choices, stored as a plain string in localStorage:
 * `light`, `dark` or `system` (follow `prefers-color-scheme`; also the default). The blocking script in the root layout applies it
 * before the first paint so there is no flash; `applyTheme` is the same logic for changes at runtime.
 */
export type ThemePreference = 'light' | 'dark' | 'system';
export const THEME_KEY = 'mce.theme';

/** Runs inline in <head> before paint. Keep it dependency free and in sync with `applyTheme`. */
export const THEME_INIT_SCRIPT = `(function(){try{var t=localStorage.getItem('${THEME_KEY}');var d=t==='dark'||(t!=='light'&&window.matchMedia('(prefers-color-scheme: dark)').matches);var r=document.documentElement;r.classList.toggle('dark',d);r.style.colorScheme=d?'dark':'light';}catch(e){}})();`;

export function readThemePreference(): ThemePreference {
  try {
    const value = window.localStorage.getItem(THEME_KEY);
    return value === 'light' || value === 'dark' ? value : 'system';
  } catch {
    return 'system';
  }
}

export function applyTheme(preference: ThemePreference): void {
  const dark = preference === 'dark' || (preference === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches);
  const root = document.documentElement;
  root.classList.toggle('dark', dark);
  root.style.colorScheme = dark ? 'dark' : 'light';
}

export function saveThemePreference(preference: ThemePreference): void {
  try {
    if (preference === 'system') window.localStorage.removeItem(THEME_KEY);
    else window.localStorage.setItem(THEME_KEY, preference);
  } catch {
    // Private mode or full storage: the choice applies to this page only.
  }
  applyTheme(preference);
}
