// Every kit fixture must parse against the contract it illustrates (T-06).
import { readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { z } from 'zod';
import {
  engineEventSchema,
  engineJobV1Schema,
  JOB_STATUSES,
  reelEditorInputSchema,
  reelEditV1Schema,
  STUDIO_JOB_KINDS,
  studioDocumentV1Schema,
  transcriptV1Schema,
  uuidSchema,
  WS_ROLES,
} from '@studio-kit/contracts';

import accessContexts from '@studio-kit/fixtures/access-contexts.json';
import brandContext from '@studio-kit/fixtures/brand-context.json';
import contentPieces from '@studio-kit/fixtures/content-pieces.json';
import engineEvents from '@studio-kit/fixtures/engine-events-render-reel.json';
import engineJobProbe from '@studio-kit/fixtures/engine-job-probe.json';
import engineJobRender from '@studio-kit/fixtures/engine-job-render-reel.json';
import organizations from '@studio-kit/fixtures/organizations.json';
import reelEdit from '@studio-kit/fixtures/reel-edit.json';
import reelEditorInput from '@studio-kit/fixtures/reel-editor-input.json';
import carousel from '@studio-kit/fixtures/studio-document-carousel.json';
import story from '@studio-kit/fixtures/studio-document-story.json';
import studioJobs from '@studio-kit/fixtures/studio-jobs.json';
import transcript from '@studio-kit/fixtures/transcript.json';
import untrustedCases from '@studio-kit/fixtures/untrusted-cases.json';
import users from '@studio-kit/fixtures/users.json';
import workspaces from '@studio-kit/fixtures/workspaces.json';

const COVERED = [
  'access-contexts.json', 'brand-context.json', 'content-pieces.json', 'engine-events-render-reel.json',
  'engine-job-probe.json', 'engine-job-render-reel.json', 'organizations.json', 'reel-edit.json',
  'reel-editor-input.json', 'studio-document-carousel.json', 'studio-document-story.json', 'studio-jobs.json',
  'transcript.json', 'untrusted-cases.json', 'users.json', 'workspaces.json',
];

// Shapes for fixtures whose contract is a TS type without a zod schema in the kit.
const syntheticId = uuidSchema.refine((v) => v.startsWith('00000000-0000-4000-8000-'), 'fixture ids are synthetic');
const roleMap = z.record(syntheticId, z.enum(WS_ROLES));
const accessContextShape = z.object({
  principal: z.discriminatedUnion('kind', [
    z.object({ kind: z.literal('user'), userId: syntheticId }),
    z.object({ kind: z.literal('agent'), agentKey: z.string(), runId: z.string(), onBehalfOfUserId: syntheticId }),
    z.object({ kind: z.literal('job'), jobKey: z.enum(['studio_engine', 'studio_sweep']), workspaceId: syntheticId }),
  ]),
  orgRoles: z.record(syntheticId, z.string()),
  workspaceRoles: roleMap,
});
const jobShape = z.looseObject({
  id: syntheticId,
  workspaceId: syntheticId,
  projectId: syntheticId,
  kind: z.enum(STUDIO_JOB_KINDS),
  status: z.enum(JOB_STATUSES),
});
const withIds = z.looseObject({ id: syntheticId });

describe('kit fixtures', () => {
  it('every fixture file is covered by this test', () => {
    const dir = fileURLToPath(new URL('../../kit/fixtures', import.meta.url));
    expect(readdirSync(dir).filter((f) => f.endsWith('.json')).sort()).toEqual([...COVERED].sort());
  });

  it('engine jobs parse with engineJobV1Schema', () => {
    expect(() => engineJobV1Schema.parse(engineJobProbe.job)).not.toThrow();
    expect(() => engineJobV1Schema.parse(engineJobRender.job)).not.toThrow();
  });

  it('engine events parse with engineEventSchema', () => {
    for (const ev of [...engineEvents.events, ...engineEvents.failureExample, ...engineEvents.canceledExample]) {
      expect(() => engineEventSchema.parse(ev), JSON.stringify(ev)).not.toThrow();
    }
  });

  it('studio documents parse with studioDocumentV1Schema', () => {
    expect(() => studioDocumentV1Schema.parse(carousel.document)).not.toThrow();
    expect(() => studioDocumentV1Schema.parse(story.document)).not.toThrow();
  });

  it('reel edit, transcript and reel editor input parse', () => {
    expect(() => reelEditV1Schema.parse(reelEdit.document)).not.toThrow();
    expect(() => transcriptV1Schema.parse(transcript.transcript)).not.toThrow();
    expect(() => reelEditorInputSchema.parse(reelEditorInput.input)).not.toThrow();
  });

  it('access contexts use known roles and synthetic ids', () => {
    for (const [name, ctx] of Object.entries(accessContexts.contexts)) {
      expect(() => accessContextShape.parse(ctx), name).not.toThrow();
    }
  });

  it('jobs use known kinds and statuses', () => {
    for (const job of studioJobs.jobs) expect(() => jobShape.parse(job)).not.toThrow();
  });

  it('entity fixtures only carry synthetic ids', () => {
    const rows = [
      ...organizations.organizations,
      ...workspaces.workspaces,
      ...users.users,
      ...contentPieces.pieces,
    ];
    expect(rows.length).toBeGreaterThan(0);
    for (const row of rows) expect(() => withIds.parse(row), JSON.stringify(row)).not.toThrow();
  });

  it('brand context and untrusted cases are present', () => {
    expect(brandContext.brand.renderedText.length).toBeGreaterThan(0);
    expect(untrustedCases.cases.length).toBeGreaterThan(0);
    for (const c of untrustedCases.cases) expect(typeof c.text).toBe('string');
  });
});
