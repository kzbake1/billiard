-- 21.12.2026: страна из карточки игрока сама попадает в его записи в турнирах (применено в базе 21.12.2026, миграция player_country_sync).
-- Гости и табло трансляции базу игроков не читают, поэтому флаг берётся из копии участника в турнире;
-- без этого правка страны в карточке не была видна в уже созданных турнирах.
-- Копия обновляется, если в ней пусто или стоит прежнее значение карточки; страну, заданную в турнире вручную и отличную от карточки, не трогаем.
create or replace function public.player_country_sync() returns trigger language plpgsql security definer set search_path to 'public' as $f$
declare nc text := coalesce(trim(new.data->>'country'),''); oc text := coalesce(trim(old.data->>'country'),'');
begin
  if nc = oc or nc = '' then return new; end if;
  update tournament t set data = jsonb_set(jsonb_set(
      jsonb_set(t.data,'{players}',(select jsonb_agg(case when x->>'id'=new.id and coalesce(trim(x->>'country'),'') in ('',oc) then x || jsonb_build_object('country',nc) else x end order by o) from jsonb_array_elements(t.data->'players') with ordinality a(x,o))),
      '{_r}', to_jsonb(coalesce((t.data->>'_r')::int,0)+1)),
      '{_w}', to_jsonb('sync-'||floor(extract(epoch from clock_timestamp())*1000)::bigint::text))
  where t.deleted_at is null and jsonb_typeof(t.data->'players')='array'
    and exists(select 1 from jsonb_array_elements(t.data->'players') x where x->>'id'=new.id and coalesce(trim(x->>'country'),'') in ('',oc) and coalesce(trim(x->>'country'),'')<>nc);
  return new;
end $f$;
revoke all on function public.player_country_sync() from public, anon, authenticated;
drop trigger if exists player_country_sync on public.player;
create trigger player_country_sync after update of data on public.player for each row execute function player_country_sync();

-- Разовое заполнение пустых стран в турнирах из карточек (21.12.2026 затронуло одну запись: Нурислам Жомартхан в International GABER Cup).
