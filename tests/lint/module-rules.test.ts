// The ESLint rules of master spec §4.2 must reject what they promise to reject (T-07 acceptance).
import { ESLint } from 'eslint';
import { describe, expect, it } from 'vitest';

const eslint = new ESLint({ cwd: process.cwd() });

async function messages(code: string, filePath: string): Promise<string[]> {
  const [result] = await eslint.lintText(code, { filePath });
  return (result?.messages ?? []).map((m) => `${m.ruleId}: ${m.message}`);
}

const MOD = 'business-module/src/modules/studio/domain/probe.ts';

describe('business-module lint rules', () => {
  it.each([
    ["import { redirect } from 'next/navigation';", 'R3'],
    ["import 'server-only';", 'R3'],
    ["import { cache } from 'react';", 'R3'],
    ["import { x } from '@/modules/billing/internal/thing';", 'R8'],
    ["import { x } from '../../../../legacy/estudio-mce/a';", 'legacy'],
    ["import Anthropic from '@anthropic-ai/sdk';", 'ports'],
    ["import { MockEngineRunner } from '@harness/mocks/ports';", 'harness'],
  ])('rejects %s inside src/modules/studio', async (code, hint) => {
    const out = await messages(`${code}\nexport const y = 1;\n`, MOD);
    expect(out.join('\n')).toContain(hint);
  });

  it('rejects reading process.env in the module', async () => {
    expect((await messages('export const k = process.env.KEY;\n', MOD)).join('\n')).toContain('R5');
  });

  it('allows the kit and another module public index', async () => {
    const out = await messages("import { z } from 'zod';\nimport type { AccessContext } from '@studio-kit/contracts';\nexport const s = z.string();\nexport type A = AccessContext;\n", MOD);
    expect(out).toEqual([]);
  });

  it('R10: index.ts cannot re-export server/', async () => {
    const out = await messages("export { createStudioService } from './server/service';\n", 'business-module/src/modules/studio/index.ts');
    expect(out.join('\n')).toContain('R10');
  });

  it('R10: index.ts cannot re-export server/ through the @ alias', async () => {
    const out = await messages("export { q } from '@/modules/studio/server/db';\n", 'business-module/src/modules/studio/index.ts');
    expect(out.join('\n')).toContain('R10');
  });

  it('pages cannot import the harness through its alias', async () => {
    const page = 'business-module/src/app/(app)/marketing/studio/_components/z.tsx';
    const out = await messages("import { MockEngineRunner } from '@harness/mocks/ports';\nexport const m = MockEngineRunner;\n", page);
    expect(out.join('\n')).toContain('harness');
  });

  it.each([
    ["import { redirect } from 'next/navigation';", 'R3'],
    ["import 'server-only';", 'R3'],
    ["import Anthropic from '@anthropic-ai/sdk';", 'ports'],
    ["import { x } from '../../../legacy/estudio-mce/a';", 'legacy'],
  ])('the public index keeps the module rules: rejects %s', async (code, hint) => {
    const out = await messages(`${code}\nexport const y = 1;\n`, 'business-module/src/modules/studio/index.ts');
    expect(out.join('\n')).toContain(hint);
  });

  it.each([
    ["export const h = async () => import('next/headers');\n", 'R3'],
    ["export const s = async () => import('@anthropic-ai/sdk');\n", 'R3'],
    ['export const k = globalThis.process.env.KEY;\n', 'R5'],
  ])('rejects the indirect form %s', async (code, hint) => {
    expect((await messages(code, MOD)).join('\n')).toContain(hint);
  });

  it('rejects innerHTML through a computed key', async () => {
    const page = 'business-module/src/app/(app)/marketing/studio/_components/y.tsx';
    expect((await messages("export function f(e: HTMLElement, s: string) { e['innerHTML'] = s; }\n", page)).join('\n')).toContain('innerHTML');
  });

  it('plain .js files are linted too', async () => {
    const out = await messages('export function f(e, s) { e.innerHTML = s; }\n', 'harness/src/x.js');
    expect(out.join('\n')).toContain('innerHTML');
  });

  it("R11: a 'use client' file cannot import server code", async () => {
    const out = await messages("'use client';\nimport { q } from '@/modules/studio/server/db';\nexport const a = q;\n", 'business-module/src/app/(app)/marketing/studio/_components/x.tsx');
    expect(out.join('\n')).toContain('local/no-server-in-client');
  });

  it('rejects dangerouslySetInnerHTML and innerHTML anywhere', async () => {
    const page = 'business-module/src/app/(app)/marketing/studio/_components/y.tsx';
    expect((await messages('export const A = (p: { h: string }) => <div dangerouslySetInnerHTML={{ __html: p.h }} />;\n', page)).join('\n')).toContain('dangerouslySetInnerHTML');
    expect((await messages('export function f(e: HTMLElement, s: string) { e.innerHTML = s; }\n', page)).join('\n')).toContain('innerHTML');
  });
});
