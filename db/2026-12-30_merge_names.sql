-- 30.12.2026: устройство клуба, открытое до объединения игроков, сохраняло турнир со старым именем. Теперь вместе с номером карточки ставится и имя оставленной карточки
create or replace function public.tournament_fix_merged() returns trigger language plpgsql security definer set search_path to 'public' as $function$
declare r record; fin text; txt text; ids text[]; n int; fins text[] := '{}'; pl jsonb;
begin
  if new.data is null or jsonb_typeof(new.data->'players') <> 'array' then return new; end if;
  select array_agg(x->>'id') into ids from jsonb_array_elements(new.data->'players') x where x->>'id' is not null;
  if ids is null then return new; end if;
  txt := new.data::text;
  for r in select p.id, p.merged_into from player p where p.id = any(ids) and p.merged_into is not null loop
    fin := r.merged_into; n := 0;
    while n < 10 and exists(select 1 from player q where q.id = fin and q.merged_into is not null) loop
      select q.merged_into into fin from player q where q.id = fin; n := n + 1;
    end loop;
    -- если оставленная карточка уже есть в турнире — не создаём двойника
    if fin = any(ids) then continue; end if;
    txt := public.result_ids_rename(replace(txt, '"' || r.id || '"', '"' || fin || '"')::jsonb, r.id, fin)::text;
    fins := fins || fin;
  end loop;
  if txt <> new.data::text then new.data := txt::jsonb; end if;
  -- имя: у только что переведённых и у тех, кто записан под именем убранной карточки
  select jsonb_agg(case when k.id is not null and coalesce(k.nm,'') <> '' and (e.p->>'name') is distinct from k.nm
      and (e.p->>'id' = any(fins) or exists(select 1 from player q where q.merged_into = k.id and lower(trim(q.data->>'name')) = lower(trim(e.p->>'name'))))
    then e.p || jsonb_build_object('last',k.l,'first',k.f,'name',k.nm) else e.p end order by e.o)
  into pl from jsonb_array_elements(new.data->'players') with ordinality e(p,o)
  left join lateral (select q.id, coalesce(q.data->>'last','') l, coalesce(q.data->>'first','') f, trim(coalesce(q.data->>'last','')||' '||coalesce(q.data->>'first','')) nm
    from player q where q.id = e.p->>'id' and q.merged_into is null) k on true;
  if pl is not null and pl is distinct from new.data->'players' then new.data := jsonb_set(new.data,'{players}',pl); end if;
  return new;
end $function$;
