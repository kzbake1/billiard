-- Отметка администратора «это разные люди»: пары записей игроков с одинаковым именем,
-- которые не надо предлагать к объединению. Только добавляет новое, существующие таблицы не меняет.
create table if not exists public.player_distinct (
  a text not null,
  b text not null,
  created_by uuid,
  created_at timestamptz not null default now(),
  primary key (a, b)
);
alter table public.player_distinct enable row level security;
revoke all on public.player_distinct from public, anon, authenticated;
grant select on public.player_distinct to authenticated;
drop policy if exists player_distinct_read on public.player_distinct;
create policy player_distinct_read on public.player_distinct for select to authenticated using ((select public.is_admin()));

create or replace function public.admin_players_distinct(p_ids text[])
returns void
language plpgsql
security definer
set search_path to ''
as $function$
declare
  n int := coalesce(array_length(p_ids, 1), 0);
  i int; j int;
begin
  if not public.is_admin() then raise exception 'Только для администратора'; end if;
  if n < 2 or n > 20 then raise exception 'Нужно от 2 до 20 записей'; end if;
  if (select count(distinct id) from public.player where id = any(p_ids) and merged_into is null) <> n then
    raise exception 'Запись игрока не найдена';
  end if;
  for i in 1..n loop
    for j in (i + 1)..n loop
      insert into public.player_distinct(a, b, created_by)
      values (p_ids[i], p_ids[j], (select auth.uid()))
      on conflict do nothing;
    end loop;
  end loop;
  insert into public.admin_log(actor, action, details)
  values ((select auth.uid()), 'players_distinct', jsonb_build_object('players', to_jsonb(p_ids)));
end $function$;
revoke all on function public.admin_players_distinct(text[]) from public, anon;
grant execute on function public.admin_players_distinct(text[]) to authenticated;
