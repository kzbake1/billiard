-- 28.12.2026: точки клуба — несколько адресов у одного клуба, у каждой точки свои столы. Пусто — клуб с одним адресом, как раньше
alter table public.club add column if not exists points jsonb not null default '[]'::jsonb;
alter table public.club add constraint club_points_array check (jsonb_typeof(points)='array' and jsonb_array_length(points)<=8 and pg_column_size(points)<8000);
grant select (points) on public.club to anon, authenticated;
grant update (points) on public.club to authenticated;
-- столов во всех точках вместе бывает больше 60 (в одной точке — до 60, проверяет сайт)
alter table public.club drop constraint club_tables_check;
alter table public.club add constraint club_tables_check check (tables between 1 and 480);
