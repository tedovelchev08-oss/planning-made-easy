-- ============================================================
-- Twofold · pgTAP · an invite can be taken back before it is used
-- Run with: supabase test db
--
-- The plan is shared with whoever signs up with the invited address, so a
-- mistyped one has to be removable, by the owner and nobody else.
-- ============================================================

begin;
select plan(8);

create or replace function test_uuid(suffix text)
returns uuid
language sql immutable
as $$
  select ('00000000-0000-0000-0000-' || lpad(suffix, 12, '0'))::uuid;
$$;

insert into auth.users (id, email, encrypted_password, email_confirmed_at)
values (test_uuid('241'), 'owner24@example.com', 'hashed', now()),
       (test_uuid('242'), 'teo24@example.com', 'hashed', now()),
       (test_uuid('243'), 'theo24@example.com', 'hashed', now());
insert into weddings (id, owner_id, slug, names, date)
values (test_uuid('2400'), test_uuid('241'), 'b24', 'Mila & Theo', now() + interval '1 year');
insert into wedding_members (wedding_id, user_id, role)
values (test_uuid('2400'), test_uuid('241'), 'owner');

set local role authenticated;
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000241", "role": "authenticated", "email": "owner24@example.com"}';
select lives_ok($$ select invite_partner(test_uuid('2400'), 'Teo24@example.com') $$, 'the owner invites a mistyped address');
select lives_ok($$ select invite_partner(test_uuid('2400'), 'theo24@example.com') $$, 'and the right one');
select is((select count(*)::int from wedding_invites where accepted_at is null), 2, 'the owner sees both');

-- someone else can neither see nor remove them
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000243", "role": "authenticated", "email": "theo24@example.com"}';
select is((select count(*)::int from wedding_invites), 0, 'a stranger sees no invites');
delete from wedding_invites where wedding_id = test_uuid('2400');

set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000241", "role": "authenticated", "email": "owner24@example.com"}';
select is((select count(*)::int from wedding_invites), 2, 'and removes none');

-- the owner removes the mistyped one, as the app does
delete from wedding_invites where wedding_id = test_uuid('2400') and email = 'teo24@example.com' and accepted_at is null;
select is((select string_agg(email, ',') from wedding_invites), 'theo24@example.com', 'the owner removes the mistyped one');

set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000242", "role": "authenticated", "email": "teo24@example.com", "email_verified": true}';
select is((accept_pending_invite() ->> 'claimed')::int, 0, 'that address can no longer join');
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000243", "role": "authenticated", "email": "theo24@example.com", "email_verified": true}';
select is((accept_pending_invite() ->> 'claimed')::int, 1, 'the right one still can');

select * from finish();
rollback;
