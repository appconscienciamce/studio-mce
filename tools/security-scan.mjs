// Fails when a deliverable contains a banned construct or something that looks like a secret (T-11).
// Complements ESLint (TS) with checks that also cover Python, SQL and config files.
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';

const ROOTS = process.argv.slice(2).length ? process.argv.slice(2) : ['business-module', 'engine', 'harness/src'];
const SKIP = new Set(['node_modules', '.next', '__pycache__', '.venv', '.pytest_cache', 'dist']);
const TEXT = /\.(ts|tsx|js|mjs|cjs|py|sql|json|toml|cfg|ya?ml|sh|md|txt|css|html)$|^Dockerfile$/;

const RULES = [
  { id: 'shell-true', re: /shell\s*=\s*True/, only: /\.py$/, why: 'subprocess with shell=True' },
  { id: 'os-system', re: /\bos\.(system|popen)\s*\(/, only: /\.py$/, why: 'os.system/os.popen' },
  { id: 'pkill', re: /\b(pkill|killall)\b/, why: 'process kill by name' },
  { id: 'inner-html', re: /(\.|\[\s*['"`])(innerHTML|outerHTML)(['"`]\s*\])?\s*\+?=(?!=)|insertAdjacentHTML\s*\(/, only: /\.(ts|tsx|js|mjs)$/, why: 'HTML injection sink' },
  { id: 'dangerously-set', re: /dangerouslySetInnerHTML/, only: /\.(ts|tsx|js|mjs)$/, why: 'dangerouslySetInnerHTML' },
  { id: 'browser-ai', re: /dangerouslyAllowBrowser/, why: 'AI SDK in the browser' },
  { id: 'eval', re: /(^|[^.\w])eval\s*\(|new Function\s*\(/, only: /\.(ts|tsx|js|mjs|py)$/, why: 'eval' },
  { id: 'runtime-install', re: /npx\s+--yes|pip\s+install(?!.*--require-hashes)/, only: /\.(py|ts|tsx|js|mjs)$/, why: 'package install at runtime' },
  { id: 'local-storage-key', re: /localStorage\.setItem\([^)]*(key|token|secret|llave)/i, why: 'secret in localStorage' },
  { id: 'private-key', re: /-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----/, why: 'private key' },
  { id: 'anthropic-key', re: /sk-ant-[A-Za-z0-9_-]{20,}/, why: 'Anthropic API key' },
  { id: 'openai-key', re: /\bsk-(proj-)?[A-Za-z0-9]{32,}/, why: 'API key' },
  { id: 'aws-key', re: /\bAKIA[0-9A-Z]{16}\b/, why: 'AWS key' },
  { id: 'github-token', re: /\bgh[pousr]_[A-Za-z0-9]{36,}\b/, why: 'GitHub token' },
  { id: 'meta-token', re: /\bEAA[A-Za-z0-9]{60,}\b/, why: 'Meta access token' },
  { id: 'key-in-url', re: /[?&](api_?key|token|k|key|secret)=[A-Za-z0-9_-]{16,}/i, why: 'secret in a URL' },
];

function* walk(dir) {
  let entries;
  try {
    entries = readdirSync(dir);
  } catch {
    return;
  }
  for (const name of entries) {
    if (SKIP.has(name)) continue;
    const p = join(dir, name);
    if (statSync(p).isDirectory()) yield* walk(p);
    else if (TEXT.test(name)) yield p;
  }
}

const hits = [];
for (const root of ROOTS) {
  for (const file of walk(root)) {
    const rel = relative('.', file).replaceAll('\\', '/');
    readFileSync(file, 'utf8').split('\n').forEach((line, i) => {
      if (/security-scan:\s*allow/.test(line)) return;
      for (const rule of RULES) {
        if (rule.only && !rule.only.test(file)) continue;
        if (rule.re.test(line)) hits.push(`${rel}:${i + 1} [${rule.id}] ${rule.why}`);
      }
    });
  }
}

if (hits.length) {
  console.error(`security scan failed (${hits.length}):\n` + hits.join('\n'));
  process.exit(1);
}
console.log(`security scan ok (${ROOTS.join(', ')})`);
