-- ============================================================
-- Twofold · pgTAP · Block 27: the seating room as a real place (0030)
-- Run with: supabase test db
-- ============================================================

begin;
select plan(12);

create or replace function test_uuid(suffix text)
returns uuid
language sql immutable
as $$
  select ('00000000-0000-0000-0000-' || lpad(suffix, 12, '0'))::uuid;
$$;

-- fixtures, as postgres, before any role switch ------------------------
insert into auth.users (id, email, encrypted_password, email_confirmed_at)
values (test_uuid('2701'), 'b27@example.com', 'hashed', now()),
       (test_uuid('2702'), 'b27-other@example.com', 'hashed', now());
insert into weddings (id, owner_id, slug, names, date)
values (test_uuid('2700'), test_uuid('2701'), 'b27-live', 'Barn & Couple', now() + interval '1 year');
insert into wedding_members (wedding_id, user_id, role)
values (test_uuid('2700'), test_uuid('2701'), 'owner') on conflict do nothing;
insert into invitation_config (wedding_id, template_id, is_live) values (test_uuid('2700'), 'tp13', true);

-- the couple -----------------------------------------------------------
set local role authenticated;
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000002701", "role": "authenticated"}';
select lives_ok(
  $$ update weddings set room = '{"floor":"barn","table":"barn","chair":"hall","dance":"lawn"}' where id = test_uuid('2700') $$,
  'a member chooses their room'
);
select is((select room->>'chair' from weddings where id = test_uuid('2700')), 'hall', 'it is kept');
select throws_ok($$ update weddings set room = '["barn"]' where id = test_uuid('2700') $$, '23514', null, 'only an object');
select lives_ok(
  $$ insert into tables (id, wedding_id, name, shape, capacity, angle, look) values (test_uuid('2710'), test_uuid('2700'), 'Table 1', 'square', 12, 45, 'lawn') $$,
  'a square table, turned, with a look of its own'
);
select lives_ok(
  $$ insert into tables (id, wedding_id, name) values (test_uuid('2711'), test_uuid('2700'), 'Table 2') $$,
  'an older tab saves a table without the new columns'
);
select is((select angle from tables where id = test_uuid('2711')), 0::numeric, 'and it stands straight');
select throws_ok($$ update tables set angle = 360 where id = test_uuid('2710') $$, '23514', null, 'an angle is under a full turn');
select throws_ok($$ update tables set look = 'castle' where id = test_uuid('2710') $$, '23514', null, 'only the looks there are');
select lives_ok(
  $$ insert into venue_objects (wedding_id, kind, angle) select test_uuid('2700'), k, 90 from unnest(array['dance', 'entrance', 'piano', 'rows', 'parasol', 'column']) k $$,
  'old and new things stand in the room'
);
select throws_ok(
  $$ insert into venue_objects (wedding_id, kind) values (test_uuid('2700'), 'helicopter') $$,
  '23514', null, 'but not just anything'
);

-- someone else ---------------------------------------------------------
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000002702", "role": "authenticated"}';
select is((select count(*)::int from venue_objects where wedding_id = test_uuid('2700')), 0, 'another account sees none of it');

-- a guest --------------------------------------------------------------
set local role anon;
set local request.jwt.claims = '{"role": "anon"}';
select unalike(get_public_wedding('b27-live')::text, '%"room"%', 'guests are not sent the room');

select * from finish();
rollback;
