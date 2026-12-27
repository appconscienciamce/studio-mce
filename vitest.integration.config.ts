// pnpm test:integration — against a local Postgres (STUDIO_TEST_DATABASE_URL), never a shared one.
// Standalone on purpose: mergeConfig() would concatenate include/exclude with the unit config.
import { defineConfig } from 'vitest/config';
import base from './vitest.config';

export default defineConfig({
  resolve: base.resolve,
  test: {
    include: ['tests/integration/**/*.int.test.ts'],
    globalSetup: ['tests/integration/global-setup.ts'],
    fileParallelism: false,
  },
});
