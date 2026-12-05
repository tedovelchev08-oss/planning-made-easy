-- ============================================================
-- Twofold · pgTAP · Block 21: the founding list (0024)
-- Run with: supabase test db
--
-- Only the server can add to it or read it; one row per address whatever
-- its capitals; a later visit never wipes what an earlier one gave; and an
-- account's row goes with the account.
-- ============================================================

begin;
select plan(13);

insert into auth.users (id, email, encrypted_password, email_confirmed_at)
values ('00000000-0000-0000-0000-000000000211', 'ana21@example.com', 'hashed', now());

select has_table('public', 'founding_list', 'founding_list exists');

-- visitors and couples can't touch it ----------------------------------------
select ok(
  not has_table_privilege('anon', 'public.founding_list', 'select')
  and not has_table_privilege('anon', 'public.founding_list', 'insert')
  and not has_table_privilege('authenticated', 'public.founding_list', 'select')
  and not has_table_privilege('authenticated', 'public.founding_list', 'insert'),
  'neither visitors nor signed-in couples can read or add rows'
);
select ok(
  not has_function_privilege('anon', 'public.join_founding_list(text, text, date, text, uuid, text)', 'execute')
  and not has_function_privilege('authenticated', 'public.join_founding_list(text, text, date, text, uuid, text)', 'execute'),
  'nor call join_founding_list: only the server can'
);

-- the server adds and updates --------------------------------------------------
set local role service_role;
select lives_ok(
  $$ select join_founding_list('Boris@Example.com', 'fr-FR', '2027-06-12', null, null, 'page') $$,
  'a visitor joins from the page'
);
select lives_ok(
  $$ select join_founding_list('boris@example.com ', 'de-DE', null, 'luxe', null, 'upgrade') $$,
  'the same address again, other capitals and a stray space'
);
set local role postgres;
select is((select count(*)::int from founding_list where lower(email) = 'boris@example.com'), 1, 'one row per address');
select is(
  (select row(locale, wedding_date, plan_wanted)::text from founding_list where lower(email) = 'boris@example.com'),
  row('de-DE', '2027-06-12'::date, 'luxe')::text,
  'the later visit adds the plan and keeps the wedding date it didn''t give'
);

set local role service_role;
select throws_ok(
  $$ select join_founding_list('not-an-address', 'en-US', null, null, null, 'page') $$,
  '23514', null, 'something that isn''t an address is refused'
);
select throws_ok(
  $$ select join_founding_list('x@example.com', 'en-US', null, 'everything', null, 'page') $$,
  '23514', null, 'only plans that exist'
);

-- an account's row goes with it --------------------------------------------------
select lives_ok(
  $$ select join_founding_list('ana21@example.com', 'en-US', null, 'celebration', '00000000-0000-0000-0000-000000000211', 'upgrade') $$,
  'a signed-in couple joins from the upgrade window'
);
set local role postgres;
delete from auth.users where id = '00000000-0000-0000-0000-000000000211';
select is((select count(*)::int from founding_list where lower(email) = 'ana21@example.com'), 0, 'deleting the account removes the row');

-- anyone can be taken off by address --------------------------------------------
set local role service_role;
select is(leave_founding_list(' BORIS@example.com'), 1, 'leave_founding_list forgets an address, whatever its capitals');
set local role postgres;
select ok(
  not has_function_privilege('anon', 'public.leave_founding_list(text)', 'execute')
  and not has_function_privilege('authenticated', 'public.leave_founding_list(text)', 'execute'),
  'and only the server can call it'
);

select * from finish();
rollback;
