// Queryable + WithTransaction over `pg`, the same shape as Business's wrapper (kit/contracts/ports.ts).
import { Pool, type PoolClient } from 'pg';
import type { Queryable, WithTransaction } from '@studio-kit/contracts';

export function createPool(url: string): Pool {
  return new Pool({ connectionString: url, max: 5 });
}

class ClientQueryable implements Queryable {
  constructor(
    readonly client: PoolClient,
    readonly depth: number,
  ) {}

  async query<R = Record<string, unknown>>(text: string, params?: readonly unknown[]) {
    const res = await this.client.query(text, params as unknown[] | undefined);
    return { rows: res.rows as R[], rowCount: res.rowCount };
  }
}

/** BEGIN/COMMIT on a pool; SAVEPOINT when already inside a transaction (tests roll back this way). */
export const withTransaction: WithTransaction = async (db, work) => {
  if (db instanceof ClientQueryable) {
    const name = `sp_${db.depth + 1}`;
    await db.client.query(`savepoint ${name}`);
    try {
      const out = await work(new ClientQueryable(db.client, db.depth + 1));
      await db.client.query(`release savepoint ${name}`);
      return out;
    } catch (e) {
      await db.client.query(`rollback to savepoint ${name}`);
      throw e;
    }
  }
  if (!(db instanceof Pool)) throw new Error('withTransaction needs a pg Pool or a transaction');
  const client = await db.connect();
  try {
    await client.query('begin');
    const out = await work(new ClientQueryable(client, 0));
    await client.query('commit');
    return out;
  } catch (e) {
    await client.query('rollback');
    throw e;
  } finally {
    client.release();
  }
};

export function poolQueryable(pool: Pool): Queryable {
  return pool as unknown as Queryable;
}
