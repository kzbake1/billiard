-- 25.12.2026: копия всех таблиц сайта раз в неделю (понедельник, 05:00 по Алматы). Хранятся 4 последние копии.
create schema if not exists maintenance;
revoke all on schema maintenance from public, anon, authenticated;
create or replace function maintenance.weekly_backup() returns text
language plpgsql set search_path = '' as $f$
declare s text := 'wbackup_' || to_char(now() at time zone 'Asia/Almaty','YYYYMMDD'); r record; n int := 0;
begin
  if exists (select 1 from pg_catalog.pg_namespace where nspname = s) then return s || ' уже есть'; end if;
  execute format('create schema %I', s);
  execute format('revoke all on schema %I from public, anon, authenticated', s);
  for r in select tablename t from pg_catalog.pg_tables where schemaname = 'public' and tablename <> 'hit_limit' loop
    execute format('create table %I.%I as table public.%I', s, r.t, r.t);
    execute format('alter table %I.%I enable row level security', s, r.t);
    execute format('revoke all on %I.%I from public, anon, authenticated', s, r.t);
    n := n + 1;
  end loop;
  -- старше четырёх последних автоматических копий; ручные (backup_…) не трогаем
  for r in select nspname from pg_catalog.pg_namespace where nspname ~ '^wbackup_[0-9]{8}$' order by nspname desc offset 4 loop
    execute format('drop schema %I cascade', r.nspname);
  end loop;
  return s || ': таблиц ' || n;
end $f$;
revoke all on function maintenance.weekly_backup() from public, anon, authenticated;
select cron.schedule('kb-weekly-backup', '0 0 * * 1', 'select maintenance.weekly_backup()');
