// Creates a fresh database, then applies the Business stub and every Studio migration twice (idempotency).
import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import pg from 'pg';
import type { TestProject } from 'vitest/node';

declare module 'vitest' {
  export interface ProvidedContext {
    studioDbUrl: string;
  }
}

const DB = 'studio_integration';

export function databaseUrl(): string {
  const url = process.env.STUDIO_TEST_DATABASE_URL;
  if (!url) {
    throw new Error('STUDIO_TEST_DATABASE_URL is not set: point it at a local Postgres 17 (see README)');
  }
  const host = new URL(url).hostname;
  if (!['localhost', '127.0.0.1', '::1', '[::1]'].includes(host)) {
    throw new Error('integration tests only run against a local Postgres');
  }
  return url;
}

function withDatabase(url: string, name: string): string {
  const u = new URL(url);
  u.pathname = `/${name}`;
  return u.toString();
}

export default async function setup(project: TestProject): Promise<() => Promise<void>> {
  const admin = new pg.Client({ connectionString: databaseUrl() });
  await admin.connect();
  await admin.query(`drop database if exists ${DB} with (force)`);
  await admin.query(`create database ${DB}`);
  await admin.end();

  const url = withDatabase(databaseUrl(), DB);
  const client = new pg.Client({ connectionString: url });
  await client.connect();
  await client.query(readFileSync('harness/db/business-stub.sql', 'utf8'));
  const dir = 'business-module/supabase/migrations';
  const files = readdirSync(dir).filter((f) => f.endsWith('.sql')).sort();
  for (let pass = 0; pass < 2; pass++) {
    for (const f of files) await client.query(readFileSync(join(dir, f), 'utf8'));
  }
  await client.end();
  project.provide('studioDbUrl', url);

  return async () => {
    const drop = new pg.Client({ connectionString: databaseUrl() });
    await drop.connect();
    await drop.query(`drop database if exists ${DB} with (force)`);
    await drop.end();
  };
}
