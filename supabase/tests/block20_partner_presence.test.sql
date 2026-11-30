-- ============================================================
-- Twofold · pgTAP · Block 20: only a wedding's own members can see who
-- has its plan open (0023 can_use_presence, realtime.messages policies)
-- Run with: supabase test db
-- ============================================================

begin;
select plan(7);

create or replace function test_uuid(suffix text)
returns uuid
language sql immutable
as $$
  select ('00000000-0000-0000-0000-' || lpad(suffix, 12, '0'))::uuid;
$$;

insert into auth.users (id, email, encrypted_password, email_confirmed_at)
values (test_uuid('201'), 'owner20@example.com', 'hashed', now()),
       (test_uuid('202'), 'partner20@example.com', 'hashed', now()),
       (test_uuid('203'), 'stranger20@example.com', 'hashed', now());
insert into weddings (id, owner_id, slug, names, date)
values (test_uuid('2000'), test_uuid('201'), 'b20', 'Ana & Boris', now() + interval '1 year');
insert into wedding_members (wedding_id, user_id, role)
values (test_uuid('2000'), test_uuid('201'), 'owner'), (test_uuid('2000'), test_uuid('202'), 'partner');

select ok(
  exists (select 1 from pg_policies where schemaname = 'realtime' and tablename = 'messages' and policyname = 'partners read presence'),
  'realtime.messages has the read policy'
);
select ok(
  exists (select 1 from pg_policies where schemaname = 'realtime' and tablename = 'messages' and policyname = 'partners share presence'),
  'realtime.messages has the share policy'
);

set local role authenticated;

set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000201", "role": "authenticated"}';
select ok(public.can_use_presence('presence:00000000-0000-0000-0000-000000002000'), 'the owner may join their wedding''s presence');

set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000202", "role": "authenticated"}';
select ok(public.can_use_presence('presence:00000000-0000-0000-0000-000000002000'), 'so may the partner');

set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000203", "role": "authenticated"}';
select ok(not public.can_use_presence('presence:00000000-0000-0000-0000-000000002000'), 'a stranger may not, even knowing the wedding id');

set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000000201", "role": "authenticated"}';
select ok(not public.can_use_presence('wedding:00000000-0000-0000-0000-000000002000'), 'other channels are not presence');
select ok(not public.can_use_presence('presence:not-a-uuid'), 'a malformed topic is refused, not an error');

select * from finish();
rollback;
