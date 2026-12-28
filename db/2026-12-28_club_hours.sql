-- 28.12.2026: часы работы и цены клуба. Пусто — блока на странице клуба нет
alter table public.club add column if not exists hours jsonb not null default '{}'::jsonb;
alter table public.club add constraint club_hours_object check (jsonb_typeof(hours)='object' and pg_column_size(hours)<12000);
grant select (hours) on public.club to anon, authenticated;
grant update (hours) on public.club to authenticated;
