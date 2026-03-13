-- IT Ticket System schema for Supabase (PostgreSQL)
-- Run this in Supabase SQL Editor.

create extension if not exists pgcrypto;

create table if not exists public.agents (
  id uuid primary key default gen_random_uuid(),
  agent_code text not null unique,
  name text not null,
  department text,
  specialization text,
  experience text,
  availability_status text default 'Available',
  total_assigned integer default 0,
  total_resolved integer default 0,
  open_tickets integer default 0,
  avg_resolution_time text default '0h',
  sla_success_rate numeric(5,2) default 0,
  csat_avg numeric(4,2) default 0,
  escalation_rate numeric(5,2) default 0,
  workload_percentage integer default 0,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.tickets (
  id uuid primary key default gen_random_uuid(),
  ticket_id text not null unique,
  title text not null,
  description text not null,
  category text not null,
  subcategory text,
  priority text not null,
  impact text,
  urgency text,
  status text not null default 'Open',
  assigned_agent text,
  reporter_name text,
  reporter_email text,
  reporter_department text,
  environment text,
  location text,
  tags jsonb not null default '[]'::jsonb,
  attachments jsonb not null default '[]'::jsonb,
  predicted_risk integer default 0,
  breach_probability numeric(6,4) default 0,
  breach_flag boolean default false,
  opened_at timestamptz not null default now(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  resolved_at timestamptz,
  sla_deadline timestamptz,
  csat_score numeric(4,2)
);

create index if not exists idx_tickets_created_at on public.tickets (created_at desc);
create index if not exists idx_tickets_status on public.tickets (status);
create index if not exists idx_tickets_priority on public.tickets (priority);
create index if not exists idx_tickets_category on public.tickets (category);
create index if not exists idx_tickets_assigned_agent on public.tickets (assigned_agent);

create or replace function public.set_updated_at()
returns trigger
language plpgsql
as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

-- Use separate trigger names per table.
drop trigger if exists trg_agents_updated_at on public.agents;
create trigger trg_agents_updated_at
before update on public.agents
for each row execute function public.set_updated_at();

drop trigger if exists trg_tickets_updated_at on public.tickets;
create trigger trg_tickets_updated_at
before update on public.tickets
for each row execute function public.set_updated_at();

-- Optional RLS baseline (service role bypasses this).
alter table public.agents enable row level security;
alter table public.tickets enable row level security;

-- Allow authenticated users to read and modify in this project context.
drop policy if exists "agents_authenticated_all" on public.agents;
create policy "agents_authenticated_all"
on public.agents
for all
to authenticated
using (true)
with check (true);

drop policy if exists "tickets_authenticated_all" on public.tickets;
create policy "tickets_authenticated_all"
on public.tickets
for all
to authenticated
using (true)
with check (true);
