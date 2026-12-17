// Against a real Postgres, through the harness Queryable/withTransaction. Every test rolls back.
import type { Queryable } from '@studio-kit/contracts';
import { Pool } from 'pg';
import { afterAll, beforeAll, describe, expect, inject, it } from 'vitest';
import { poolQueryable, withTransaction } from '../../harness/src/harness/db';

const WS_A = '00000000-0000-4000-8000-0000000000a1';
const WS_B = '00000000-0000-4000-8000-0000000000b2';
const ORG = '00000000-0000-4000-8000-0000000000c3';
const USER = '00000000-0000-4000-8000-000000000101';
const DOC = JSON.stringify({ schema: 'studio-carousel@1', slides: [] });
const HASH = 'a'.repeat(64);

class Rollback extends Error {}

let pool: Pool;
beforeAll(() => {
  pool = new Pool({ connectionString: inject('studioDbUrl'), max: 2 });
});
afterAll(async () => {
  await pool.end();
});

/** Runs the body in a transaction with seed rows, then always rolls it back. */
async function inRollback(body: (db: Queryable) => Promise<void>): Promise<void> {
  await withTransaction(poolQueryable(pool), async (db) => {
    await db.query(
      `insert into workspaces (id, org_id, slug, name) values ($1, $3, 'a', 'Negocio A'), ($2, $3, 'b', 'Negocio B')`,
      [WS_A, WS_B, ORG],
    );
    await db.query('insert into users (id) values ($1)', [USER]);
    await body(db);
    throw new Rollback();
  }).catch((e: unknown) => {
    if (!(e instanceof Rollback)) throw e;
  });
}

async function createProject(db: Queryable, workspaceId: string, title: string): Promise<string> {
  const { rows } = await db.query<{ id: string }>(
    `insert into studio_projects (workspace_id, kind, title, document, created_by_user_id, updated_by_user_id)
     values ($1, 'carousel', $2, $3::jsonb, $4, $4) returning id`,
    [workspaceId, title, DOC, USER],
  );
  return rows[0]!.id;
}

describe('studio tables on Postgres', () => {
  it('a project is only visible through its own workspace filter', () =>
    inRollback(async (db) => {
      const id = await createProject(db, WS_A, 'Lanzamiento');
      const sql = 'select id from studio_projects where workspace_id = $1 and id = $2';
      expect((await db.query(sql, [WS_A, id])).rows).toHaveLength(1);
      expect((await db.query(sql, [WS_B, id])).rows).toHaveLength(0);
    }));

  it('the composite FK refuses a job that points at another workspace project', () =>
    inRollback(async (db) => {
      const id = await createProject(db, WS_A, 'Del negocio A');
      const insertJob = (workspaceId: string) =>
        withTransaction(db, (tx) =>
          tx.query(
            `insert into studio_jobs (workspace_id, project_id, kind, idempotency_key, input_hash, input,
               deadline_at, created_by_user_id)
             values ($1, $2, 'probe', 'probe-key-1', $3, '{}'::jsonb, now() + interval '1 hour', $4)`,
            [workspaceId, id, HASH, USER],
          ),
        );
      // A nested withTransaction is a savepoint: the failed insert does not abort the outer transaction.
      await expect(insertJob(WS_B)).rejects.toThrow(/foreign key/i);
      await expect(insertJob(WS_A)).resolves.toMatchObject({ rowCount: 1 });
    }));

  it('archiving keeps the row, and status and archived_at cannot disagree', () =>
    inRollback(async (db) => {
      const id = await createProject(db, WS_A, 'Para archivar');
      await db.query(
        `update studio_projects set status = 'archived', archived_at = now() where workspace_id = $1 and id = $2`,
        [WS_A, id],
      );
      const { rows } = await db.query<{ status: string }>('select status from studio_projects where id = $1', [id]);
      expect(rows[0]!.status).toBe('archived');
      await expect(
        withTransaction(db, (tx) =>
          tx.query('update studio_projects set archived_at = null where workspace_id = $1 and id = $2', [WS_A, id]),
        ),
      ).rejects.toThrow(/check/i);
    }));

  it('nothing from earlier tests survives the rollback', async () => {
    const { rows } = await poolQueryable(pool).query<{ n: string }>(
      'select (select count(*) from studio_projects) + (select count(*) from workspaces) as n',
    );
    expect(Number(rows[0]!.n)).toBe(0);
  });
});
