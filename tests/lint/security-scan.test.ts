import { spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { afterAll, describe, expect, it } from 'vitest';

const dir = mkdtempSync(join(tmpdir(), 'scan-'));
afterAll(() => rmSync(dir, { recursive: true, force: true }));

function scan(file: string, body: string) {
  const sub = mkdtempSync(join(dir, 'case-'));
  writeFileSync(join(sub, file), body);
  return spawnSync(process.execPath, ['tools/security-scan.mjs', sub], { encoding: 'utf8' });
}

describe('tools/security-scan.mjs', () => {
  it('passes on the real deliverables', () => {
    const r = spawnSync(process.execPath, ['tools/security-scan.mjs'], { encoding: 'utf8' });
    expect(r.status).toBe(0);
  });

  it.each([
    ['a.py', 'subprocess.run(cmd, shell=True)\n', 'shell-true'],
    ['b.ts', 'el.innerHTML = value;\n', 'inner-html'],
    ['b2.ts', 'el.innerHTML += value;\n', 'inner-html'],
    ['b3.js', "el['innerHTML'] = value;\n", 'inner-html'],
    ['c.tsx', '<div dangerouslySetInnerHTML={{ __html: x }} />\n', 'dangerously-set'],
    ['d.ts', 'new Client({ dangerouslyAllowBrowser: true });\n', 'browser-ai'],
    ['e.py', 'os.system("ls")\n', 'os-system'],
    ['f.ts', `const k = "${'sk-ant-'}${'a'.repeat(30)}";\n`, 'anthropic-key'],
    ['g.ts', `fetch("/x?api_key=${'b'.repeat(20)}");\n`, 'key-in-url'],
  ])('fails on %s', (file, body, rule) => {
    const r = scan(file, body);
    expect(r.status).toBe(1);
    expect(r.stderr).toContain(`[${rule}]`);
  });

  it('does not flag a comparison', () => {
    expect(scan('i.ts', 'if (el.innerHTML === "") { /* empty */ }\n').status).toBe(0);
  });

  it('honours an explicit allow marker', () => {
    expect(scan('h.ts', 'el.innerHTML = ""; // security-scan: allow (static reset)\n').status).toBe(0);
  });
});
