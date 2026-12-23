begin;
create table public.orbit_counts (
  owner uuid primary key references auth.users(id) on delete cascade,
  counts jsonb not null check (jsonb_typeof(counts) = 'object')
);
alter table public.orbit_counts enable row level security;
revoke all on public.orbit_counts from public, anon, authenticated;
grant select, insert, update, delete on public.orbit_counts to authenticated;
create policy own_counts on public.orbit_counts for all to authenticated
  using (auth.uid() = owner) with check (auth.uid() = owner);
commit;
