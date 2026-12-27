// Composition root of the harness: wires every Business port to a mock. Business has its own composition root.
import path from 'node:path';
import { authorizeReference, permissionScopeReference, type StudioDeps } from '@studio-kit/contracts';
import { DiskFileStorage } from '../mocks/files';
import {
  FixtureBrand,
  FixtureContent,
  MemoryAudit,
  MemoryUsage,
  MockEngineRunner,
  MockStudioAi,
  MockTranscriptionRunner,
  SwitchBudget,
  WindowRateLimiter,
  randomIds,
  systemClock,
} from '../mocks/ports';
import { harnessConfig } from './config';
import { withTransaction } from './db';

function build(): StudioDeps & { files: DiskFileStorage } {
  const filesDir = process.env.STUDIO_HARNESS_FILES_DIR || path.join(process.cwd(), '.harness-files');
  const files = new DiskFileStorage(filesDir, authorizeReference, randomIds);
  return {
    config: harnessConfig,
    authorize: authorizeReference,
    permissionScopeOf: permissionScopeReference,
    withTransaction,
    files,
    engine: new MockEngineRunner(files),
    transcription: new MockTranscriptionRunner(files),
    ai: new MockStudioAi(authorizeReference),
    brand: new FixtureBrand(authorizeReference),
    content: new FixtureContent(authorizeReference),
    usage: new MemoryUsage(),
    budget: new SwitchBudget(),
    rateLimit: new WindowRateLimiter(systemClock),
    audit: new MemoryAudit(),
    clock: systemClock,
    ids: randomIds,
    publishing: null,
  };
}

const globalForDeps = globalThis as unknown as { __studioHarnessDeps?: ReturnType<typeof build> };

/** One instance per server process (survives dev hot reloads). */
export function harnessDeps() {
  globalForDeps.__studioHarnessDeps ??= build();
  return globalForDeps.__studioHarnessDeps;
}
