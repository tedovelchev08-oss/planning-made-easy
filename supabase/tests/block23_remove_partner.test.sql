-- ============================================================
-- Twofold · pgTAP · Block 23: the owner can take a partner who has
-- joined off the plan (0026 remove_partner), and nobody else can
-- Run with: supabase test db
-- ============================================================

begin;
select plan(11);

create or replace function test_uuid(suffix text)
returns uuid
language sql immutable
as $$
  select ('00000000-0000-0000-0000-' || lpad(suffix, 12, '0'))::uuid;
$$;

insert into auth.users (id, email, encrypted_password, email_confirmed_at)
values (test_uuid('231'), 'owner23@example.com', 'hashed', now()),
       (test_uuid('232'), 'theo23@example.com', 'hashed', now()),
       (test_uuid('233'), 'stranger23@example.com', 'hashed', now());
insert into weddings (id, owner_id, slug, names, date)
values (test_uuid('2300'), test_uuid('231'), 'b23', 'Mila & Theo', now() + interval '1 year');
insert into wedding_members (wedding_id, user_id, role)
values (test_uuid('2300'), test_uuid('231'), 'owner');

-- the owner invites Theo, and Theo joins, as the app does it
set local role authenticated;
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000231", "role": "authenticated", "email": "owner23@example.com"}';
select lives_ok($$ select invite_partner(test_uuid('2300'), 'theo23@example.com') $$, 'the owner invites Theo');
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000232", "role": "authenticated", "email": "theo23@example.com", "email_verified": true}';
select is((accept_pending_invite() ->> 'claimed')::int, 1, 'Theo joins');
select is((select count(*)::int from weddings where id = test_uuid('2300')), 1, 'and can open the plan');

-- neither the partner nor a stranger can remove anyone
select throws_ok($$ select remove_partner(test_uuid('2300'), 'theo23@example.com') $$, '42501', null, 'a partner cannot remove themselves through it');
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000233", "role": "authenticated", "email": "stranger23@example.com"}';
select throws_ok($$ select remove_partner(test_uuid('2300'), 'theo23@example.com') $$, '42501', null, 'nor can a stranger');

-- the owner sees the used invite, as the app lists joined partners
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000231", "role": "authenticated", "email": "owner23@example.com"}';
select is((select string_agg(email, ',') from wedding_invites where accepted_at is not null), 'theo23@example.com', 'the owner sees Theo has joined');
select is(remove_partner(test_uuid('2300'), ' Theo23@Example.com'), true, 'the owner removes Theo, whatever the capitals');
select is(remove_partner(test_uuid('2300'), 'owner23@example.com'), false, 'the owner''s own row is never touched');

set local role postgres;
select is(
  (select string_agg(role::text, ',') from wedding_members where wedding_id = test_uuid('2300')),
  'owner', 'only the owner is left on the plan'
);
select is((select count(*)::int from wedding_invites where wedding_id = test_uuid('2300')), 0, 'and the used invite is gone');

set local role authenticated;
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000232", "role": "authenticated", "email": "theo23@example.com", "email_verified": true}';
select is((select count(*)::int from weddings where id = test_uuid('2300')), 0, 'Theo can no longer open the plan');

select * from finish();
rollback;
