-- ============================================================
-- 0026 · the owner can take a partner who has joined off the plan
--
-- Until now a partner, once joined (accept_pending_invite, 0008), stayed for
-- good: the owner could delete membership rows (members_owner_delete, 0002)
-- but had no way to know which row was whose, because auth.users is out of
-- reach. remove_partner() takes the address the owner invited, as the app
-- lists it, and removes that person's partner membership and the used invite,
-- so the address can't quietly rejoin. Inviting it again works as before.
--
-- Only the wedding's owner may call it, and never on their own row (the
-- role is 'owner', and the function only removes 'partner' rows). Additive:
-- nothing existing changes.
-- ============================================================

create or replace function public.remove_partner(p_wedding uuid, p_email text)
returns boolean
language plpgsql
security definer
set search_path = public, auth
as $$
declare
  v_email   text := lower(trim(coalesce(p_email, '')));
  v_removed int := 0;
begin
  if not exists (select 1 from public.weddings w where w.id = p_wedding and w.owner_id = auth.uid()) then
    raise exception 'only the owner can remove a partner' using errcode = '42501';
  end if;
  if v_email = '' then
    return false;
  end if;

  delete from public.wedding_members m
  using auth.users u
  where m.wedding_id = p_wedding
    and m.user_id = u.id
    and lower(u.email) = v_email
    and m.role = 'partner'
    and m.user_id <> auth.uid();
  get diagnostics v_removed = row_count;

  delete from public.wedding_invites i
  where i.wedding_id = p_wedding and lower(i.email) = v_email;

  return v_removed > 0;
end;
$$;

revoke all on function public.remove_partner(uuid, text) from public;
revoke all on function public.remove_partner(uuid, text) from anon;
grant execute on function public.remove_partner(uuid, text) to authenticated;
