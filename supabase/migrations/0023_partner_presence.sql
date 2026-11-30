-- ============================================================
-- Twofold · 0023: "your partner is here"
--
-- The planner shows when the other partner has the plan open, and on which
-- page, through Supabase Realtime presence on a channel per wedding,
-- "presence:<wedding id>". Presence on an ordinary channel is open to anyone
-- who knows its name, so this one is PRIVATE: Realtime asks realtime.messages'
-- row-level security who may join, and these policies say only members of
-- that wedding, only for presence.
--
-- can_use_presence() holds the rule so it can be tested on its own; the
-- policies pass it the topic Realtime is checking (realtime.topic()).
-- Additive and safe to run more than once. Skipped where Realtime's
-- authorization table doesn't exist.
-- ============================================================

create or replace function public.can_use_presence(p_topic text)
returns boolean
language sql
stable
set search_path = public
as $$
  -- CASE, not AND: SQL may evaluate either side of an AND first, and the cast
  -- must never see a topic that isn't a uuid
  select case
    when coalesce(p_topic, '') ~ '^presence:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
      then is_wedding_member(substr(p_topic, length('presence:') + 1)::uuid)
    else false
  end;
$$;

revoke all on function public.can_use_presence(text) from public, anon;
grant execute on function public.can_use_presence(text) to authenticated;

do $$
begin
  if to_regclass('realtime.messages') is null then
    raise notice '0023: realtime.messages not found, presence policies skipped';
    return;
  end if;

  drop policy if exists "partners read presence" on realtime.messages;
  drop policy if exists "partners share presence" on realtime.messages;

  create policy "partners read presence" on realtime.messages
    for select to authenticated
    using (realtime.messages.extension = 'presence' and public.can_use_presence(realtime.topic()));

  create policy "partners share presence" on realtime.messages
    for insert to authenticated
    with check (realtime.messages.extension = 'presence' and public.can_use_presence(realtime.topic()));
end;
$$;
