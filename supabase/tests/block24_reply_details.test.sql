-- ============================================================
-- Twofold · pgTAP · Block 24: more questions on the reply (0027)
-- Run with: supabase test db
-- ============================================================

begin;
select plan(17);

create or replace function test_uuid(suffix text)
returns uuid
language sql immutable
as $$
  select ('00000000-0000-0000-0000-' || lpad(suffix, 12, '0'))::uuid;
$$;

-- fixtures, as postgres, before any role switch ------------------------
insert into auth.users (id, email, encrypted_password, email_confirmed_at)
values (test_uuid('2401'), 'b24@example.com', 'hashed', now()),
       (test_uuid('2402'), 'b24-other@example.com', 'hashed', now());
insert into weddings (id, owner_id, slug, names, date)
values (test_uuid('2400'), test_uuid('2401'), 'b24-live', 'Live & Couple', now() + interval '1 year');
insert into wedding_members (wedding_id, user_id, role)
values (test_uuid('2400'), test_uuid('2401'), 'owner') on conflict do nothing;
insert into invitation_config (wedding_id, template_id, is_live) values (test_uuid('2400'), 'tp13', true);

-- who can send ---------------------------------------------------------
set local role anon;
set local request.jwt.claims = '{"role": "anon"}';
select throws_ok(
  $$ select submit_rsvp_verified(null, 'b24-live', 'Guest', 'yes', null, null, 'link', null, null, '{"seats": 1}') $$,
  '42501', null, 'anon cannot call the verified path'
);
select throws_ok(
  $$ select submit_rsvp_impl(null, 'b24-live', 'Guest', 'yes', null, null, 'link', null, null, 100000, '{"seats": 1}') $$,
  '42501', null, 'or the implementation behind it'
);

set local role service_role;
set local request.jwt.claims = '{"role": "service_role"}';
select lives_ok(
  $$ select submit_rsvp_verified(null, 'b24-live', 'Full Answer', 'yes', null, null, 'link', 'Plus One', null,
       '{"drinks": ["red", "beer"], "seats": 2, "allergies": "  nuts  ", "extra": "ignored"}') $$,
  'a full set of answers is accepted'
);
select lives_ok(
  $$ select submit_rsvp_verified(null, 'b24-live', 'Old Server', 'yes', null, null, 'link') $$,
  'a server that sends no details still works'
);
select lives_ok(
  $$ select submit_rsvp_verified(null, 'b24-live', 'Not Coming', 'no', null, null, 'link', null, null, '{"drinks": ["red"], "seats": 1}') $$,
  'a no is accepted whatever came with it'
);
select lives_ok(
  $$ select submit_rsvp_verified(null, 'b24-live', 'No Seat', 'yes', null, null, 'link', null, null, '{"seats": 0, "drinks": [], "allergies": ""}') $$,
  'no transfer and nothing else is an answer too'
);
select throws_ok(
  $$ select submit_rsvp_verified(null, 'b24-live', 'Guest', 'yes', null, null, 'link', null, null, '{"drinks": ["petrol"]}') $$,
  'P0003', null, 'an unknown drink is refused'
);
select throws_ok(
  $$ select submit_rsvp_verified(null, 'b24-live', 'Guest', 'yes', null, null, 'link', null, null, '{"seats": 99}') $$,
  'P0003', null, 'too many seats are refused'
);
select throws_ok(
  $$ select submit_rsvp_verified(null, 'b24-live', 'Guest', 'yes', null, null, 'link', null, null, '{"seats": -1}') $$,
  'P0003', null, 'and fewer than none'
);
select throws_ok(
  $$ select submit_rsvp_verified(null, 'b24-live', 'Guest', 'yes', null, null, 'link', null, null, jsonb_build_object('allergies', repeat('x', 201))) $$,
  'P0003', null, 'an essay about allergies is refused'
);
select throws_ok(
  $$ select submit_rsvp_verified(null, 'b24-live', 'Guest', 'yes', null, null, 'link', null, null, '["red"]') $$,
  'P0003', null, 'anything but an object is refused'
);

-- what the couple sees ---------------------------------------------------
set local role authenticated;
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000002401", "role": "authenticated"}';
select is(
  (select details from rsvps where name = 'Full Answer'),
  '{"drinks": ["red", "beer"], "seats": 2, "allergies": "nuts"}'::jsonb,
  'only the known answers are stored, trimmed'
);
select is((select details from rsvps where name = 'Old Server'), '{}'::jsonb, 'no details are an empty object');
select is((select details from rsvps where name = 'Not Coming'), '{}'::jsonb, 'a no keeps none');
select is((select details from rsvps where name = 'No Seat'), '{"seats": 0}'::jsonb, 'declining the transfer is kept');

-- the planner marks a reply as added by updating it: inserting stays blocked
update rsvps set synced = true where name = 'Full Answer';
select is((select synced from rsvps where name = 'Full Answer'), true, 'the couple can mark a reply as added');

set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000002402", "role": "authenticated"}';
select is((select count(*)::int from rsvps where wedding_id = test_uuid('2400')), 0, 'a stranger sees no replies');

select * from finish();
rollback;
