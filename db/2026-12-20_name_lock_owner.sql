-- 20.12.2026: клуб, который сам добавил игрока в базу, может менять его имя, даже если игрок уже играл.
-- Для карточек, добавленных другим клубом, запрет остаётся: имя меняет только администратор kazbilliard.
-- Проверенных игроков (verified) клуб по-прежнему не меняет вовсе — это правило политики player_update.
create or replace function public.player_name_lock()
 returns trigger
 language plpgsql
 security definer
 set search_path to 'public'
as $function$
begin
  if auth.uid() is null then return new; end if; -- правки из базы/служебные
  if coalesce((select is_admin()), false) then return new; end if;
  if lower(coalesce(new.data->>'last','')||' '||coalesce(new.data->>'first',''))
     = lower(coalesce(old.data->>'last','')||' '||coalesce(old.data->>'first','')) then return new; end if;
  -- карточку добавил этот же клуб — имя менять можно
  if old.created_by is not null and old.created_by = (select my_club()) then return new; end if;
  if exists (select 1 from tournament t, jsonb_each(t.data->'results') e(k,v)
             where t.deleted_at is null and t.data::text like '%"'||old.id||'"%'
               and v->>'done'='true' and (v->>'a'=old.id or v->>'b'=old.id)) then
    new.data := new.data || jsonb_build_object('last',old.data->'last','first',old.data->'first','name',old.data->'name');
  end if;
  return new;
end $function$;
