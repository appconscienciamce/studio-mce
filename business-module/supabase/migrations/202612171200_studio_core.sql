-- supabase/migrations/202612171200_studio_core.sql  (PROPUESTA; MCE revisa, renumera y aplica). Fuente: master spec §8.1.
begin;

create table if not exists studio_projects (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references workspaces (id) on delete restrict,
  kind text not null check (kind in ('story_sequence', 'carousel', 'reel')),
  title text not null check (char_length(btrim(title)) between 1 and 200),
  status text not null default 'draft' check (status in ('draft', 'ready', 'exported', 'archived')),
  content_piece_id uuid,
  document jsonb,                                   -- null only for a reel before its first upload
  document_version int not null default 1 check (document_version >= 1),
  created_by_user_id uuid not null references users (id) on delete restrict,
  updated_by_user_id uuid not null references users (id) on delete restrict,
  archived_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (workspace_id, id),
  foreign key (workspace_id, content_piece_id) references content_pieces (workspace_id, id) on delete restrict,
  check ((status = 'archived') = (archived_at is not null)),
  check (document is not null or kind = 'reel'),
  -- safety net only: the 512 KB limit is checked in the use case over JSON.stringify bytes (jsonb text is longer)
  check (document is null or octet_length(document::text) <= 1048576)
);
create index if not exists studio_projects_list_idx on studio_projects (workspace_id, updated_at desc) where archived_at is null;
create index if not exists studio_projects_kind_idx on studio_projects (workspace_id, kind, updated_at desc) where archived_at is null;
create index if not exists studio_projects_piece_idx on studio_projects (workspace_id, content_piece_id) where content_piece_id is not null;
create index if not exists studio_projects_created_by_idx on studio_projects (created_by_user_id);
create index if not exists studio_projects_updated_by_idx on studio_projects (updated_by_user_id);

create table if not exists studio_jobs (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references workspaces (id) on delete restrict,
  project_id uuid,
  kind text not null check (kind in ('probe', 'extract_audio', 'transcribe', 'transcribe_local', 'rough_cut', 'render_reel', 'thumbnail')),
  status text not null default 'queued' check (status in ('queued', 'running', 'succeeded', 'failed', 'canceled', 'expired')),
  progress smallint not null default 0 check (progress between 0 and 100),
  stage text check (stage is null or stage ~ '^[a-z_]{1,40}$'),
  idempotency_key text not null check (idempotency_key ~ '^[A-Za-z0-9:_-]{8,128}$'),
  input_hash text not null check (input_hash ~ '^[0-9a-f]{64}$'),   -- sha256 of canonicalJson({projectId, kind, inputs, params, documentVersion})
  input jsonb not null check (octet_length(input::text) <= 1048576),   -- params.edl of a long video is large
  result jsonb check (result is null or octet_length(result::text) <= 65536),
  error_code text check (error_code is null or char_length(error_code) <= 40),
  error_message text check (error_message is null or char_length(error_message) <= 500),
  attempts int not null default 0 check (attempts >= 0),
  max_attempts int not null default 3 check (max_attempts between 1 and 5),
  cancel_requested_at timestamptz,
  dispatched_at timestamptz,                        -- set by the atomic claim; null = waiting for its turn
  heartbeat_at timestamptz,
  deadline_at timestamptz not null,
  runner_ref text check (runner_ref is null or char_length(runner_ref) <= 200),
  started_at timestamptz,
  finished_at timestamptz,
  created_by_user_id uuid not null references users (id) on delete restrict,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (workspace_id, id),
  unique (workspace_id, idempotency_key),
  foreign key (workspace_id, project_id) references studio_projects (workspace_id, id) on delete restrict,
  check ((finished_at is not null) = (status in ('succeeded', 'failed', 'canceled', 'expired'))),
  check (status <> 'running' or (dispatched_at is not null and heartbeat_at is not null and runner_ref is not null))
);
-- one engine job in flight (claimed or running) per business; transcription runs elsewhere and does not count
create unique index if not exists studio_jobs_one_in_flight_idx on studio_jobs (workspace_id)
  where dispatched_at is not null and status in ('queued', 'running') and kind <> 'transcribe';
create index if not exists studio_jobs_active_idx on studio_jobs (workspace_id, status, created_at) where status in ('queued', 'running');
create index if not exists studio_jobs_sweep_idx on studio_jobs (deadline_at) where status in ('queued', 'running');
create index if not exists studio_jobs_project_idx on studio_jobs (workspace_id, project_id, created_at desc);
create index if not exists studio_jobs_created_by_idx on studio_jobs (created_by_user_id);

create table if not exists studio_assets (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references workspaces (id) on delete restrict,
  project_id uuid,
  stored_file_id uuid not null,
  kind text not null check (kind in ('image', 'video', 'audio', 'subtitle', 'transcript', 'edl', 'render')),
  origin text not null check (origin in ('upload', 'export', 'engine', 'ai')),
  status text not null default 'pending' check (status in ('pending', 'ready', 'rejected')),
  content_type text not null check (char_length(content_type) between 3 and 100),
  size_bytes bigint not null check (size_bytes >= 1),
  width int check (width is null or width between 1 and 20000),
  height int check (height is null or height between 1 and 20000),
  duration_ms int check (duration_ms is null or duration_ms >= 0),
  sha256 text check (sha256 is null or sha256 ~ '^[0-9a-f]{64}$'),
  source_job_id uuid,
  metadata jsonb not null default '{}'::jsonb check (octet_length(metadata::text) <= 16384),
  created_by_user_id uuid references users (id) on delete restrict,   -- null when the engine created it
  archived_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (workspace_id, id),
  unique (workspace_id, stored_file_id),
  foreign key (workspace_id, stored_file_id) references stored_files (workspace_id, id) on delete restrict,
  foreign key (workspace_id, project_id) references studio_projects (workspace_id, id) on delete restrict,
  foreign key (workspace_id, source_job_id) references studio_jobs (workspace_id, id) on delete restrict,
  check (origin <> 'engine' or source_job_id is not null),
  check (case kind
    when 'image' then content_type like 'image/%'
    when 'video' then content_type like 'video/%'
    when 'audio' then content_type like 'audio/%'
    when 'render' then content_type = 'video/mp4'
    when 'subtitle' then content_type = 'text/vtt'
    else content_type = 'application/json' end)
);
create index if not exists studio_assets_list_idx on studio_assets (workspace_id, kind, created_at desc) where archived_at is null;
create index if not exists studio_assets_project_idx on studio_assets (workspace_id, project_id) where project_id is not null;
create index if not exists studio_assets_job_idx on studio_assets (workspace_id, source_job_id) where source_job_id is not null;
create index if not exists studio_assets_created_by_idx on studio_assets (created_by_user_id) where created_by_user_id is not null;

-- updated_at triggers (Business function)
drop trigger if exists studio_projects_set_updated_at on studio_projects;
create trigger studio_projects_set_updated_at before update on studio_projects for each row execute function set_updated_at();
drop trigger if exists studio_jobs_set_updated_at on studio_jobs;
create trigger studio_jobs_set_updated_at before update on studio_jobs for each row execute function set_updated_at();
drop trigger if exists studio_assets_set_updated_at on studio_assets;
create trigger studio_assets_set_updated_at before update on studio_assets for each row execute function set_updated_at();

-- deny-all for the browser roles
alter table studio_projects enable row level security;
alter table studio_jobs enable row level security;
alter table studio_assets enable row level security;
revoke all on table studio_projects, studio_jobs, studio_assets from anon, authenticated;

commit;
