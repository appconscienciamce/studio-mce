-- Every list query of Studio must use an index with 50 000 synthetic rows (T-10 acceptance). Rolls back.
begin;
create extension if not exists pgtap;
select * from no_plan();

insert into users (id) values ('00000000-0000-4000-8000-000000000101');
insert into workspaces (id, org_id, kind, slug, name)
select ('00000000-0000-4000-8000-' || lpad(to_hex(1000 + g), 12, '0'))::uuid,
       '00000000-0000-4000-8000-000000000001', 'business', 'n-' || g, 'Negocio ' || g
from generate_series(1, 50) g;

insert into studio_projects (workspace_id, kind, title, document, created_by_user_id, updated_by_user_id, updated_at)
select ('00000000-0000-4000-8000-' || lpad(to_hex(1000 + (g % 50) + 1), 12, '0'))::uuid,
       (array['story_sequence', 'carousel', 'reel'])[1 + g % 3], 'P ' || g, '{}'::jsonb,
       '00000000-0000-4000-8000-000000000101', '00000000-0000-4000-8000-000000000101',
       now() - (g || ' seconds')::interval
from generate_series(1, 50000) g;

insert into stored_files (org_id, workspace_id, purpose, pathname, content_type, size_bytes, status)
select '00000000-0000-4000-8000-000000000001', p.workspace_id, 'studio_media', 'x/' || p.id, 'image/jpeg', 1000, 'ready'
from studio_projects p;

insert into studio_assets (workspace_id, project_id, stored_file_id, kind, origin, content_type, size_bytes)
select f.workspace_id, p.id, f.id, 'image', 'upload', 'image/jpeg', 1000
from stored_files f join studio_projects p on f.pathname = 'x/' || p.id;

insert into studio_jobs (workspace_id, project_id, kind, status, idempotency_key, input_hash, input, deadline_at,
                         created_by_user_id, finished_at)
select p.workspace_id, p.id, 'thumbnail', 'succeeded', 'job:' || p.id, repeat('a', 64), '{}'::jsonb, now(),
       '00000000-0000-4000-8000-000000000101', now()
from studio_projects p;

analyze studio_projects;
analyze studio_assets;
analyze studio_jobs;

create function pg_temp.uses_index(q text) returns boolean language plpgsql as $$
declare
  line text;
  plan text := '';
begin
  for line in execute 'explain ' || q loop
    plan := plan || line || E'\n';
  end loop;
  return plan !~ 'Seq Scan on studio_' and plan ~ 'Index';
end $$;

select ok(pg_temp.uses_index($$
  select id, title from studio_projects
  where workspace_id = '00000000-0000-4000-8000-0000000003f0' and archived_at is null
  order by updated_at desc limit 20$$), 'project list uses an index');
select ok(pg_temp.uses_index($$
  select id from studio_projects
  where workspace_id = '00000000-0000-4000-8000-0000000003f0' and kind = 'reel' and archived_at is null
  order by updated_at desc limit 20$$), 'project list by kind uses an index');
select ok(pg_temp.uses_index($$
  select id from studio_assets
  where workspace_id = '00000000-0000-4000-8000-0000000003f0' and kind = 'image' and archived_at is null
  order by created_at desc limit 50$$), 'asset library uses an index');
select ok(pg_temp.uses_index($$
  select id from studio_assets
  where workspace_id = '00000000-0000-4000-8000-0000000003f0' and project_id = '00000000-0000-4000-8000-000000000301'$$),
  'assets of a project use an index');
select ok(pg_temp.uses_index($$
  select id from studio_jobs
  where workspace_id = '00000000-0000-4000-8000-0000000003f0' and project_id = '00000000-0000-4000-8000-000000000301'
  order by created_at desc limit 20$$), 'jobs of a project use an index');
select ok(pg_temp.uses_index($$
  select id from studio_jobs
  where workspace_id = '00000000-0000-4000-8000-0000000003f0' and status in ('queued', 'running')
  order by created_at$$), 'active jobs of a business use an index');
select ok(pg_temp.uses_index($$
  select id from studio_jobs where status in ('queued', 'running') and deadline_at < now()$$),
  'expired-job sweep uses an index');

-- guard against a vacuous check: an unindexed filter must be detected as a full scan
select ok(not pg_temp.uses_index($$select id from studio_projects where title = 'P 7'$$),
  'the check detects a sequential scan');

select * from finish();
rollback;
