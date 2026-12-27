import type { Metadata } from 'next';
import { headers } from 'next/headers';
import { ThemeSync } from '@/shared/ui/theme-sync';
import { Toaster } from '@/shared/ui/sonner';
import './globals.css';

export const metadata: Metadata = {
  title: 'Studio · harness de desarrollo',
  robots: { index: false, follow: false },
};

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const nonce = (await headers()).get('x-nonce') ?? undefined;
  return (
    <html lang="es-AR" suppressHydrationWarning>
      <head>
        {/* Applies the theme before paint. A file (theme-init.js/route.ts), not inline, carrying the CSP nonce. */}
        <script src="/theme-init.js" nonce={nonce} />
      </head>
      <body className="min-h-dvh bg-background text-foreground antialiased">
        <ThemeSync />
        {children}
        <Toaster />
      </body>
    </html>
  );
}
