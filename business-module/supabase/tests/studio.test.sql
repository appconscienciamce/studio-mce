-- pgTAP for the Studio core migration. Runs inside a transaction and rolls back.
-- Covers PS-STUDIO-07, 08, 16 and 29 plus the table rules of master spec §8.
begin;
create extension if not exists pgtap;
select * from no_plan();

-- synthetic data (two businesses of one org, one person)
insert into workspaces (id, org_id, kind, slug, name) values
  ('00000000-0000-4000-8000-000000000011', '00000000-0000-4000-8000-000000000001', 'business', 'negocio-demo', 'Negocio Demo'),
  ('00000000-0000-4000-8000-000000000012', '00000000-0000-4000-8000-000000000001', 'business', 'otro-negocio', 'Otro Negocio');
insert into users (id) values ('00000000-0000-4000-8000-000000000101');
insert into content_pieces (id, workspace_id, title, format, status) values
  ('00000000-0000-4000-8000-000000000201', '00000000-0000-4000-8000-000000000011', 'Pieza A', 'carousel', 'idea'),
  ('00000000-0000-4000-8000-000000000202', '00000000-0000-4000-8000-000000000012', 'Pieza B', 'carousel', 'idea');
insert into stored_files (id, org_id, workspace_id, owner_user_id, purpose, pathname, content_type, size_bytes, status) values
  ('00000000-0000-4000-8000-000000000501', '00000000-0000-4000-8000-000000000001', '00000000-0000-4000-8000-000000000011',
   '00000000-0000-4000-8000-000000000101', 'studio_media', 'w/11/501', 'image/jpeg', 1000, 'ready'),
  ('00000000-0000-4000-8000-000000000502', '00000000-0000-4000-8000-000000000001', '00000000-0000-4000-8000-000000000012',
   '00000000-0000-4000-8000-000000000101', 'studio_media', 'w/12/502', 'image/jpeg', 1000, 'ready');
insert into studio_projects (id, workspace_id, kind, title, document, created_by_user_id, updated_by_user_id) values
  ('00000000-0000-4000-8000-000000000301', '00000000-0000-4000-8000-000000000011', 'carousel', 'Carrusel A', '{}'::jsonb,
   '00000000-0000-4000-8000-000000000101', '00000000-0000-4000-8000-000000000101'),
  ('00000000-0000-4000-8000-000000000302', '00000000-0000-4000-8000-000000000012', 'carousel', 'Carrusel B', '{}'::jsonb,
   '00000000-0000-4000-8000-000000000101', '00000000-0000-4000-8000-000000000101');

-- ---- PS-STUDIO-29: every studio_* table is closed to browser roles ----------------------------
select bag_eq(
  $$select c.relname::text from pg_class c join pg_namespace n on n.oid = c.relnamespace
    where n.nspname = 'public' and c.relkind = 'r' and c.relname like 'studio\_%'$$,
  $$values ('studio_projects'), ('studio_jobs'), ('studio_assets')$$,
  'core migration creates exactly the three studio tables');
select is(
  (select count(*)::int from pg_class c join pg_namespace n on n.oid = c.relnamespace
   where n.nspname = 'public' and c.relkind = 'r' and c.relname like 'studio\_%' and not c.relrowsecurity),
  0, 'PS-STUDIO-29: RLS enabled on every studio table');
select is((select count(*)::int from pg_policies where tablename like 'studio\_%'), 0, 'PS-STUDIO-29: no policies');
select is(
  (select count(*)::int from information_schema.role_table_grants
   where table_name like 'studio\_%' and grantee in ('anon', 'authenticated')),
  0, 'PS-STUDIO-29: no grants to anon or authenticated');
select ok(not has_table_privilege('anon', 'studio_projects', 'select'), 'anon cannot read projects');
select ok(not has_table_privilege('authenticated', 'studio_jobs', 'insert'), 'authenticated cannot write jobs');

-- ---- PS-STUDIO-07: asset of another business inside a project ---------------------------------
select throws_ok(
  $$insert into studio_assets (workspace_id, project_id, stored_file_id, kind, origin, content_type, size_bytes)
    values ('00000000-0000-4000-8000-000000000012', '00000000-0000-4000-8000-000000000301',
            '00000000-0000-4000-8000-000000000502', 'image', 'upload', 'image/jpeg', 1000)$$,
  '23503', null, 'PS-STUDIO-07: asset cannot point to a project of another business');
select throws_ok(
  $$insert into studio_assets (workspace_id, project_id, stored_file_id, kind, origin, content_type, size_bytes)
    values ('00000000-0000-4000-8000-000000000011', '00000000-0000-4000-8000-000000000301',
            '00000000-0000-4000-8000-000000000502', 'image', 'upload', 'image/jpeg', 1000)$$,
  '23503', null, 'PS-STUDIO-07: asset cannot use a stored file of another business');
select lives_ok(
  $$insert into studio_assets (workspace_id, project_id, stored_file_id, kind, origin, content_type, size_bytes)
    values ('00000000-0000-4000-8000-000000000011', '00000000-0000-4000-8000-000000000301',
            '00000000-0000-4000-8000-000000000501', 'image', 'upload', 'image/jpeg', 1000)$$,
  'asset of the same business is accepted');

-- ---- PS-STUDIO-08: content piece of another business -----------------------------------------
select throws_ok(
  $$update studio_projects set content_piece_id = '00000000-0000-4000-8000-000000000202'
    where id = '00000000-0000-4000-8000-000000000301'$$,
  '23503', null, 'PS-STUDIO-08: piece of another business is rejected by the composite FK');
select lives_ok(
  $$update studio_projects set content_piece_id = '00000000-0000-4000-8000-000000000201'
    where id = '00000000-0000-4000-8000-000000000301'$$,
  'piece of the same business is accepted');

-- ---- PS-STUDIO-16: one engine job in flight per business --------------------------------------
insert into studio_jobs (id, workspace_id, project_id, kind, status, idempotency_key, input_hash, input,
                         dispatched_at, heartbeat_at, runner_ref, deadline_at, created_by_user_id)
values ('00000000-0000-4000-8000-000000000601', '00000000-0000-4000-8000-000000000011', '00000000-0000-4000-8000-000000000301',
        'probe', 'running', 'probe:0301:a', repeat('a', 64), '{}'::jsonb, now(), now(), 'runner-1', now() + interval '10 minutes',
        '00000000-0000-4000-8000-000000000101');
select lives_ok(
  $$insert into studio_jobs (workspace_id, project_id, kind, idempotency_key, input_hash, input, deadline_at, created_by_user_id)
    values ('00000000-0000-4000-8000-000000000011', '00000000-0000-4000-8000-000000000301', 'thumbnail', 'thumb:0301:a',
            repeat('b', 64), '{}'::jsonb, now() + interval '10 minutes', '00000000-0000-4000-8000-000000000101')$$,
  'PS-STUDIO-16: a second engine job may wait in queue (not dispatched)');
select throws_ok(
  $$update studio_jobs set dispatched_at = now() where idempotency_key = 'thumb:0301:a'$$,
  '23505', null, 'PS-STUDIO-16: the database refuses a second engine job in flight');
select lives_ok(
  $$insert into studio_jobs (workspace_id, project_id, kind, idempotency_key, input_hash, input, dispatched_at,
                             deadline_at, created_by_user_id)
    values ('00000000-0000-4000-8000-000000000011', '00000000-0000-4000-8000-000000000301', 'transcribe', 'tr:0301:a',
            repeat('c', 64), '{}'::jsonb, now(), now() + interval '10 minutes', '00000000-0000-4000-8000-000000000101')$$,
  'transcription runs elsewhere and does not take the engine slot');
select lives_ok(
  $$insert into studio_jobs (workspace_id, project_id, kind, idempotency_key, input_hash, input, dispatched_at,
                             deadline_at, created_by_user_id)
    values ('00000000-0000-4000-8000-000000000012', '00000000-0000-4000-8000-000000000302', 'probe', 'probe:0302:a',
            repeat('d', 64), '{}'::jsonb, now(), now() + interval '10 minutes', '00000000-0000-4000-8000-000000000101')$$,
  'another business has its own slot');
select throws_ok(
  $$insert into studio_jobs (workspace_id, project_id, kind, idempotency_key, input_hash, input, deadline_at, created_by_user_id)
    values ('00000000-0000-4000-8000-000000000011', '00000000-0000-4000-8000-000000000301', 'probe', 'probe:0301:a',
            repeat('e', 64), '{}'::jsonb, now() + interval '10 minutes', '00000000-0000-4000-8000-000000000101')$$,
  '23505', null, 'idempotency key is unique per business');
select throws_ok(
  $$update studio_jobs set status = 'succeeded' where id = '00000000-0000-4000-8000-000000000601'$$,
  '23514', null, 'a terminal status needs finished_at');

-- ---- table rules ------------------------------------------------------------------------------
select throws_ok(
  $$update studio_projects set status = 'archived' where id = '00000000-0000-4000-8000-000000000301'$$,
  '23514', null, 'archived status needs archived_at');
select throws_ok(
  $$insert into studio_projects (workspace_id, kind, title, created_by_user_id, updated_by_user_id)
    values ('00000000-0000-4000-8000-000000000011', 'carousel', 'Sin documento',
            '00000000-0000-4000-8000-000000000101', '00000000-0000-4000-8000-000000000101')$$,
  '23514', null, 'only a reel may start without a document');
select throws_ok(
  $$insert into studio_assets (workspace_id, stored_file_id, kind, origin, content_type, size_bytes)
    values ('00000000-0000-4000-8000-000000000011', '00000000-0000-4000-8000-000000000501', 'render', 'upload', 'image/jpeg', 1000)$$,
  '23514', null, 'asset kind must match its content type');
select throws_ok(
  $$insert into studio_assets (workspace_id, stored_file_id, kind, origin, content_type, size_bytes)
    values ('00000000-0000-4000-8000-000000000011', '00000000-0000-4000-8000-000000000501', 'image', 'engine', 'image/jpeg', 1000)$$,
  '23514', null, 'engine assets must name their source job');

-- every foreign key of a studio table is covered by an index that starts with its columns
select is(
  (select count(*)::int
   from pg_constraint fk
   join pg_class t on t.oid = fk.conrelid
   where fk.contype = 'f' and t.relname like 'studio\_%'
     and not exists (
       select 1 from pg_index i
       where i.indrelid = fk.conrelid
         and (i.indkey::int2[])[0:array_length(fk.conkey, 1) - 1] = fk.conkey)),
  0, 'every foreign key is indexed');

select * from finish();
rollback;
