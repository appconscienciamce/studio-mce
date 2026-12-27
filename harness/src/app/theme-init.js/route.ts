import { THEME_INIT_SCRIPT } from '@/shared/lib/theme';

export const dynamic = 'force-static';

export function GET() {
  return new Response(THEME_INIT_SCRIPT, {
    headers: { 'content-type': 'text/javascript; charset=utf-8', 'cache-control': 'no-cache' },
  });
}
