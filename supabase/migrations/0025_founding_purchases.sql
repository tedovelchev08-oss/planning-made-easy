-- ============================================================
-- Twofold · 0025: founding prices at checkout
--
-- The first 50 couples who pay, or anyone until 31 March 2027, pay the
-- founding price (src/lib/plans.ts FOUNDING, api/create-checkout.ts). A
-- purchase made at that price is marked `founding`, set by the Stripe
-- webhook from the session's metadata, which only the server writes.
--
-- founding_status(wedding) tells the server how many seats are taken (one
-- per couple, a purchase refunded in full gives its seat back) and whether
-- this wedding is already a founding couple (then an upgrade is priced at
-- the founding difference too, even after the offer ends). Service role
-- only. Additive and safe to run more than once.
-- ============================================================

alter table purchases add column if not exists founding boolean not null default false;

create or replace function founding_status(p_wedding uuid)
returns table (seats_taken integer, wedding_founding boolean)
language sql stable security definer
set search_path = public
as $$
  select
    (select count(distinct coalesce(wedding_id::text, id::text))::int
       from purchases where founding and status <> 'refunded'),
    exists (select 1 from purchases
             where founding and status <> 'refunded' and wedding_id = p_wedding);
$$;

revoke all on function founding_status(uuid) from public, anon, authenticated;
grant execute on function founding_status(uuid) to service_role;
