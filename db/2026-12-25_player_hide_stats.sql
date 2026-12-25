-- 25.12.2026: «Скрыть статистику» игрока. Меняет только администратор; гостям отдаётся только список id
alter table public.player add column if not exists hide_stats boolean not null default false;
create or replace function public.hidden_players() returns text[] language sql stable security definer set search_path to '' as $$
  select coalesce(array_agg(id order by id), '{}') from public.player where hide_stats and merged_into is null;
$$;
revoke all on function public.hidden_players() from public;
grant execute on function public.hidden_players() to anon, authenticated;
create or replace function public.admin_hide_stats(p_id text, p_on boolean) returns void language plpgsql security definer set search_path to '' as $$
begin
  if not public.is_admin() then raise exception 'Только для администратора'; end if;
  update public.player set hide_stats = coalesce(p_on,false) where id = p_id;
  insert into public.admin_log(actor, action, details) values ((select auth.uid()), case when p_on then 'hide_stats' else 'show_stats' end, jsonb_build_object('player', p_id));
end $$;
revoke all on function public.admin_hide_stats(text, boolean) from public, anon;
grant execute on function public.admin_hide_stats(text, boolean) to authenticated;
