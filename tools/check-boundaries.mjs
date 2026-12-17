// Fails when a deliverable references legacy/ or harness/ code (T-05 acceptance).
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';

const ROOTS = ['business-module', 'engine'];
const SKIP = new Set(['node_modules', '.next', '__pycache__', '.venv', 'dist']);
const EXT = /\.(ts|tsx|js|mjs|cjs|py|json|sql|toml|cfg|txt)$|^Dockerfile$/;
// '@' catches the dev-only tsconfig aliases (@harness/*), which typecheck in the harness build.
const FORBIDDEN = /(^|[\s'"`(/.@])(legacy|harness)\//;

function* walk(dir) {
  for (const name of readdirSync(dir)) {
    if (SKIP.has(name)) continue;
    const p = join(dir, name);
    if (statSync(p).isDirectory()) yield* walk(p);
    else if (EXT.test(name)) yield p;
  }
}

const hits = [];
for (const root of ROOTS) {
  for (const file of walk(root)) {
    readFileSync(file, 'utf8').split('\n').forEach((line, i) => {
      if (FORBIDDEN.test(line)) hits.push(`${relative('.', file)}:${i + 1}: ${line.trim()}`);
    });
  }
}
if (hits.length) {
  console.error('Deliverables must not reference legacy/ or harness/:\n' + hits.join('\n'));
  process.exit(1);
}
console.log('boundaries ok');
