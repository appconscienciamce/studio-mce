// engine.ts and kit/engine/*.schema.json must agree (T-06). If they ever differ, engine.ts wins
// (kit README rule 4) and the difference is logged in DECISIONS.md as a finding.
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import { describe, expect, it } from 'vitest';
import { ENGINE_ERROR_CODES, ENGINE_JOB_KINDS, ENGINE_JOB_SCHEMA, engineEventSchema, engineJobV1Schema } from '@studio-kit/contracts';
import jobSchema from '@studio-kit/engine/job.schema.json';
import eventsSchema from '@studio-kit/engine/events.schema.json';
import engineEvents from '@studio-kit/fixtures/engine-events-render-reel.json';
import engineJobProbe from '@studio-kit/fixtures/engine-job-probe.json';
import engineJobRender from '@studio-kit/fixtures/engine-job-render-reel.json';

const ajv = new Ajv2020({ allErrors: true, strict: false });
addFormats(ajv);
const validateJob = ajv.compile(jobSchema);
const validateEvent = ajv.compile(eventsSchema);

const clone = <T>(v: T): T => structuredClone(v);
type Json = Record<string, unknown>;

// Both validators must give the expected verdict, so they agree with each other and with the intent.
function agree(zodOk: boolean, ajvOk: boolean, label: string, expected: boolean) {
  expect({ label, zod: zodOk, jsonSchema: ajvOk }).toEqual({ label, zod: expected, jsonSchema: expected });
}

describe('engine contract: engine.ts vs JSON Schema', () => {
  it('job schema id and kinds match', () => {
    expect(jobSchema.properties.schema.const).toBe(ENGINE_JOB_SCHEMA);
    expect([...jobSchema.properties.kind.enum].sort()).toEqual([...ENGINE_JOB_KINDS].sort());
  });

  it('event error codes match', () => {
    const errorBranch = eventsSchema.oneOf.find((b) => (b.properties.type as { const?: string }).const === 'error') as
      | { properties: { code: { enum: string[] } } }
      | undefined;
    expect(errorBranch).toBeDefined();
    expect([...(errorBranch?.properties.code.enum ?? [])].sort()).toEqual([...ENGINE_ERROR_CODES].sort());
  });

  it('fixture jobs and events are valid for both', () => {
    for (const job of [engineJobProbe.job, engineJobRender.job]) {
      expect(validateJob(job), JSON.stringify(validateJob.errors)).toBe(true);
      expect(engineJobV1Schema.safeParse(job).success).toBe(true);
    }
    for (const ev of [...engineEvents.events, ...engineEvents.failureExample, ...engineEvents.canceledExample]) {
      expect(validateEvent(ev), JSON.stringify(validateEvent.errors)).toBe(true);
    }
  });

  const jobMutations: Array<[string, (j: Json) => void]> = [
    ['unchanged', () => {}],
    ['unknown kind', (j) => { j.kind = 'transcode'; }],
    ['wrong schema id', (j) => { j.schema = 'studio-engine/job@2'; }],
    ['extra top-level property', (j) => { j.extra = true; }],
    ['plain http input url', (j) => { (j.inputs as Json[])[0]!.url = 'http://example.test/a.mp4'; }],
    ['path traversal in input name', (j) => { (j.inputs as Json[])[0]!.name = '..'; }],
    ['uppercase input name', (j) => { (j.inputs as Json[])[0]!.name = 'Source.MP4'; }],
    ['no inputs', (j) => { j.inputs = []; }],
    ['maxSeconds above 3600', (j) => { (j.limits as Json).maxSeconds = 3601; }],
    ['maxSeconds below 5', (j) => { (j.limits as Json).maxSeconds = 4; }],
    ['extra limit', (j) => { (j.limits as Json).maxRam = 1; }],
  ];

  it.each(jobMutations)('job mutation agrees: %s', (label, mutate) => {
    for (const base of [engineJobProbe.job, engineJobRender.job]) {
      const job = clone(base) as Json;
      mutate(job);
      agree(engineJobV1Schema.safeParse(job).success, validateJob(job) as boolean, label, label === 'unchanged');
    }
  });

  const eventSamples: Array<[string, unknown]> = [
    ['progress ok', { type: 'progress', pct: 50, stage: 'rendering' }],
    ['progress over 100', { type: 'progress', pct: 101, stage: 'rendering' }],
    ['progress bad stage', { type: 'progress', pct: 1, stage: 'Rendering!' }],
    ['log ok', { type: 'log', level: 'info', message: 'started' }],
    ['log unknown level', { type: 'log', level: 'trace', message: 'x' }],
    ['log too long', { type: 'log', level: 'info', message: 'x'.repeat(501) }],
    ['unknown type', { type: 'heartbeat' }],
    ['extra property', { type: 'progress', pct: 1, stage: 'fetching', extra: 1 }],
    ['error unknown code', { type: 'error', code: 'boom', message: 'x', retryable: false }],
    ['result path outside out/', {
      type: 'result',
      outputs: [{ name: 'a.mp4', path: 'tmp/a.mp4', contentType: 'video/mp4', sizeBytes: 1, sha256: 'a'.repeat(64) }],
      metrics: { cpuSeconds: 1, wallSeconds: 1 },
    }],
    ['result ok', {
      type: 'result',
      outputs: [{ name: 'a.mp4', path: 'out/a.mp4', contentType: 'video/mp4', sizeBytes: 1, sha256: 'a'.repeat(64) }],
      metrics: { cpuSeconds: 1, wallSeconds: 1 },
    }],
  ];

  it.each(eventSamples)('event sample agrees: %s', (label, ev) => {
    agree(engineEventSchema.safeParse(ev).success, validateEvent(ev) as boolean, label, label.endsWith(' ok'));
  });
});
