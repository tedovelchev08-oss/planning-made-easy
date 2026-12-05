-- ============================================================
-- Twofold · 0024: the founding list
--
-- Before payments open, couples can ask to be told when they can pay at the
-- founding price (docs/FOUNDER-FINDINGS.md, section 10). Visitors join from
-- /founding; signed-in couples from the upgrade window, which then records
-- the plan they wanted. We write to each address once, when payments open.
--
-- Nobody but the server touches it: RLS on, no policies, no grants. The
-- server (api/founding-list.ts, service role) adds or updates a row through
-- join_founding_list, one row per address whatever its capitals, so a second
-- visit updates the first instead of piling up. An account's row goes when
-- the account does (user_id cascades; delete-account also removes rows by
-- address). Additive and safe to run more than once.
-- ============================================================

create table if not exists founding_list (
  id           uuid primary key default gen_random_uuid(),
  email        text not null check (length(email) between 3 and 254 and position('@' in email) > 1),
  locale       text not null default 'en-US' check (length(locale) <= 16),
  wedding_date date,
  plan_wanted  text check (plan_wanted in ('celebration', 'luxe')),
  user_id      uuid references auth.users (id) on delete cascade,
  source       text not null check (source in ('page', 'upgrade')),
  consent_at   timestamptz not null,
  created_at   timestamptz not null default now()
);

create unique index if not exists founding_list_email_idx on founding_list (lower(email));

alter table founding_list enable row level security;
-- no policies: only the service role (which bypasses RLS) reads or writes
revoke all on table founding_list from public, anon, authenticated;

-- Adds an address, or updates the one already there. A later visit never
-- wipes what an earlier one gave (a wedding date, the plan wanted).
create or replace function join_founding_list(
  p_email text, p_locale text, p_wedding_date date, p_plan text, p_user uuid, p_source text
) returns void
language plpgsql security definer
set search_path = public
as $$
begin
  insert into founding_list (email, locale, wedding_date, plan_wanted, user_id, source, consent_at)
  values (trim(p_email), coalesce(p_locale, 'en-US'), p_wedding_date, p_plan, p_user, p_source, now())
  on conflict (lower(email)) do update set
    locale       = excluded.locale,
    wedding_date = coalesce(excluded.wedding_date, founding_list.wedding_date),
    plan_wanted  = coalesce(excluded.plan_wanted, founding_list.plan_wanted),
    user_id      = coalesce(excluded.user_id, founding_list.user_id),
    consent_at   = now();
end;
$$;

revoke all on function join_founding_list(text, text, date, text, uuid, text) from public, anon, authenticated;
grant execute on function join_founding_list(text, text, date, text, uuid, text) to service_role;

-- Forgets an address: for account deletion, and for anyone who asks to be
-- taken off. Returns how many rows went (0 or 1).
create or replace function leave_founding_list(p_email text) returns integer
language sql security definer
set search_path = public
as $$
  with gone as (delete from founding_list where lower(email) = lower(trim(p_email)) returning 1)
  select count(*)::int from gone;
$$;

revoke all on function leave_founding_list(text) from public, anon, authenticated;
grant execute on function leave_founding_list(text) to service_role;
