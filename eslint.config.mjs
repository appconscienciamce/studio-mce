// ESLint 9 flat config. Mirrors the Business module rules of master spec §4.2 for business-module/.
import tseslint from 'typescript-eslint';

const MODULE = 'business-module/src/modules/studio/**/*.{ts,tsx}';
const PAGES = 'business-module/src/app/**/*.{ts,tsx}';

/** R11: a 'use client' file never imports server code or the database client. */
const noServerInClient = {
  meta: { type: 'problem', messages: { server: "A 'use client' file cannot import server code ({{source}})." } },
  create(context) {
    let client = false;
    return {
      Program(node) {
        client = node.body.some((s) => s.type === 'ExpressionStatement' && s.directive === 'use client');
      },
      ImportDeclaration(node) {
        const source = String(node.source.value);
        if (client && (/(^|\/)server(\/|$)/.test(source) || source === 'pg' || source === 'server-only')) {
          context.report({ node, messageId: 'server', data: { source } });
        }
      },
    };
  },
};

const unsafeDom = [
  { selector: "JSXAttribute[name.name='dangerouslySetInnerHTML']", message: 'No dangerouslySetInnerHTML: render text as text.' },
  { selector: "AssignmentExpression[left.property.name=/^(innerHTML|outerHTML)$/]", message: 'No innerHTML/outerHTML.' },
  { selector: "AssignmentExpression[left.property.value=/^(innerHTML|outerHTML)$/]", message: 'No innerHTML/outerHTML.' },
  { selector: "CallExpression[callee.property.name='insertAdjacentHTML']", message: 'No insertAdjacentHTML.' },
  { selector: "CallExpression[callee.name='eval'], NewExpression[callee.name='Function']", message: 'No eval or new Function.' },
  { selector: "Property[key.name='dangerouslyAllowBrowser']", message: 'No AI SDK in the browser.' },
];

// legacy/ and harness/ by relative path or by the dev-only tsconfig aliases (@harness/*, @legacy/*).
const DEV_ONLY = ['**/legacy/**', '**/harness/**', '@harness', '@harness/**', '@legacy', '@legacy/**'];

// R3/R8 + providers + legacy: shared by every file of the module, the public index included.
const modulePaths = [
  { name: 'next', message: 'R3: no Next.js inside src/modules/studio.' },
  { name: 'server-only', message: 'R3: no server-only inside src/modules/studio.' },
  { name: 'react', importNames: ['cache'], message: 'R3: no React cache inside src/modules/studio.' },
];
const modulePatterns = [
  { group: ['next/*'], message: 'R3: no Next.js inside src/modules/studio.' },
  { group: ['@/modules/*/**', '!@/modules/studio/**'], message: 'R8: only the public index of another module.' },
  { group: DEV_ONLY, message: 'Deliverables never import legacy/ or harness/.' },
  { group: ['@anthropic-ai/*', 'openai', '@supabase/*', '@vercel/blob'], message: 'Providers are reached through ports.' },
];
// The same bans for import() and for reaching process through globalThis, which no-restricted-imports does not see.
const moduleSyntax = [
  {
    selector: "ImportExpression > Literal[value=/^(next|next\\/.*|server-only|openai|@anthropic-ai\\/.*|@supabase\\/.*|@vercel\\/blob)$/]",
    message: 'R3: no dynamic import of frameworks or providers inside src/modules/studio.',
  },
  { selector: "MemberExpression[object.name='globalThis'][property.name='process']", message: 'R5: config arrives by StudioDeps.config.' },
  { selector: "MemberExpression[object.type='MemberExpression'][object.property.name='process'][property.name='env']", message: 'R5: config arrives by StudioDeps.config.' },
];

export default tseslint.config(
  { ignores: ['**/node_modules/**', '**/.next/**', 'legacy/**', 'kit/**', 'engine/**', '**/*.d.ts'] },
  {
    files: ['**/*.{ts,tsx,js,mjs}'],
    extends: [tseslint.configs.recommended],
    plugins: { local: { rules: { 'no-server-in-client': noServerInClient } } },
    rules: {
      '@typescript-eslint/no-explicit-any': 'error',
      '@typescript-eslint/no-unused-vars': ['error', { argsIgnorePattern: '^_', varsIgnorePattern: '^_' }],
      'local/no-server-in-client': 'error',
      'no-restricted-syntax': ['error', ...unsafeDom],
    },
  },
  {
    // R3 + R8: the module is framework-free and talks to other modules only through injected ports.
    files: [MODULE],
    rules: {
      'no-restricted-imports': ['error', { paths: modulePaths, patterns: modulePatterns }],
      'no-restricted-syntax': ['error', ...unsafeDom, ...moduleSyntax],
      'no-restricted-properties': ['error', { object: 'process', property: 'env', message: 'R5: config arrives by StudioDeps.config.' }],
    },
  },
  {
    // R10: the public index never re-exports the Postgres adapter. Flat config replaces a rule's options per
    // block, so the module rules are repeated here instead of being lost for this file.
    files: ['business-module/src/modules/studio/index.ts'],
    rules: {
      'no-restricted-imports': [
        'error',
        {
          paths: modulePaths,
          patterns: [...modulePatterns, { group: ['./server', './server/**', '@/modules/studio/server', '@/modules/studio/server/**'], message: 'R10: server/ is not re-exported.' }],
        },
      ],
    },
  },
  {
    files: [PAGES],
    rules: {
      'no-restricted-imports': [
        'error',
        { patterns: [{ group: DEV_ONLY, message: 'Deliverables never import legacy/ or harness/.' }] },
      ],
    },
  },
);
