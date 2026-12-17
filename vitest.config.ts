import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vitest/config';

const root = (p: string) => fileURLToPath(new URL(p, import.meta.url));

export default defineConfig({
  resolve: {
    alias: {
      '@studio-kit/contracts': root('./kit/contracts/index.ts'),
      '@studio-kit/fixtures': root('./kit/fixtures'),
      '@studio-kit/engine': root('./kit/engine'),
    },
  },
  test: {
    include: ['tests/**/*.test.ts'],
    exclude: ['tests/integration/**', 'node_modules/**'],
  },
});
