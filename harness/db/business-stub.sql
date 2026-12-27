-- Minimal stand-in for the MCE Business tables Studio references (master spec §8.3). Development only: never delivered.
-- Only the listed columns exist, so a query that touches anything else fails here before it fails in Business.
begin;

create extension if not exists pgcrypto;

do $$
begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then create role anon nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then create role authenticated nologin; end if;
end $$;

create or replace function set_updated_at() returns trigger language plpgsql set search_path = '' as $$
begin
  new.updated_at := now();
  return new;
end $$;

create table if not exists workspaces (
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null,
  kind text not null default 'business',
  slug text not null,
  name text not null,
  archived_at timestamptz,
  unique (org_id, id)
);

create table if not exists users (
  id uuid primary key default gen_random_uuid(),
  archived_at timestamptz
);

-- Already widened for Studio, as MCE will do in its own migration (§8.1 "Ampliación de stored_files").
create table if not exists stored_files (
  id uuid primary key default gen_random_uuid(),
  org_id uuid,
  workspace_id uuid references workspaces (id) on delete restrict,
  owner_user_id uuid references users (id) on delete restrict,
  purpose text not null,
  pathname text not null,
  content_type text not null,
  size_bytes bigint not null check (size_bytes >= 1),
  original_name text,
  status text not null default 'pending' check (status in ('pending', 'ready', 'rejected')),
  archived_at timestamptz,
  unique (workspace_id, id),
  check (purpose <> 'studio_media' or (org_id is not null and workspace_id is not null)),
  check (purpose <> 'studio_media' or content_type in (
    'image/jpeg', 'image/png', 'image/webp',
    'video/mp4', 'video/quicktime', 'video/webm',
    'audio/mpeg', 'audio/mp4', 'audio/wav', 'audio/aac', 'audio/ogg', 'audio/flac',
    'application/json', 'text/vtt')),
  check (purpose <> 'studio_media' or content_type not like 'image/%' or size_bytes <= 26214400)
);

create table if not exists content_pieces (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references workspaces (id) on delete restrict,
  title text not null,
  format text not null,
  status text not null,
  target_date date,
  archived_at timestamptz,
  unique (workspace_id, id)
);

commit;
