-- ============================================================
-- Twofold · pgTAP · Block 25: families, and who sits apart (0028)
-- Run with: supabase test db
-- ============================================================

begin;
select plan(8);

create or replace function test_uuid(suffix text)
returns uuid
language sql immutable
as $$
  select ('00000000-0000-0000-0000-' || lpad(suffix, 12, '0'))::uuid;
$$;

-- fixtures, as postgres, before any role switch ------------------------
insert into auth.users (id, email, encrypted_password, email_confirmed_at)
values (test_uuid('2501'), 'b25@example.com', 'hashed', now()),
       (test_uuid('2502'), 'b25-other@example.com', 'hashed', now());
insert into weddings (id, owner_id, slug, names, date)
values (test_uuid('2500'), test_uuid('2501'), 'b25-live', 'Groups & Couple', now() + interval '1 year');
insert into wedding_members (wedding_id, user_id, role)
values (test_uuid('2500'), test_uuid('2501'), 'owner') on conflict do nothing;
insert into invitation_config (wedding_id, template_id, is_live) values (test_uuid('2500'), 'tp13', true);
insert into guests (id, wedding_id, name) values (test_uuid('2511'), test_uuid('2500'), 'Ava'), (test_uuid('2512'), test_uuid('2500'), 'Ben');

-- the couple -----------------------------------------------------------
set local role authenticated;
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000002501", "role": "authenticated"}';
select lives_ok(
  $$ update guests set household = 'The Secret Cousins', apart = array[test_uuid('2512')] where id = test_uuid('2511') $$,
  'a member gives a guest a family and someone to sit apart from'
);
select is((select household from guests where id = test_uuid('2511')), 'The Secret Cousins', 'the family is kept');
select is((select apart from guests where id = test_uuid('2511')), array[test_uuid('2512')], 'and who to keep apart');
select throws_ok(
  $$ update guests set household = repeat('x', 81) where id = test_uuid('2511') $$,
  '23514', null, 'a family name has a limit'
);
select throws_ok(
  $$ update guests set apart = array_fill(test_uuid('2512'), array[51]) where id = test_uuid('2511') $$,
  '23514', null, 'and so does the list'
);

-- someone else ---------------------------------------------------------
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000002502", "role": "authenticated"}';
select is((select count(*)::int from guests where household is not null), 0, 'another account sees none of it');

-- a guest --------------------------------------------------------------
set local role anon;
set local request.jwt.claims = '{"role": "anon"}';
select isnt(get_public_wedding('b25-live'), null, 'the invitation is open');
select unalike(get_public_wedding('b25-live')::text, '%Secret Cousins%', 'and says nothing about families');

select * from finish();
rollback;
