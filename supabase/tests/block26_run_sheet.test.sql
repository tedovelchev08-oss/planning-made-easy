-- ============================================================
-- Twofold · pgTAP · Block 26: the wedding day, hour by hour (0029)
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
values (test_uuid('2601'), 'b26@example.com', 'hashed', now()),
       (test_uuid('2602'), 'b26-other@example.com', 'hashed', now());
insert into weddings (id, owner_id, slug, names, date)
values (test_uuid('2600'), test_uuid('2601'), 'b26-live', 'Hours & Couple', now() + interval '1 year');
insert into wedding_members (wedding_id, user_id, role)
values (test_uuid('2600'), test_uuid('2601'), 'owner') on conflict do nothing;
insert into invitation_config (wedding_id, template_id, is_live) values (test_uuid('2600'), 'tp13', true);

-- the couple -----------------------------------------------------------
set local role authenticated;
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000002601", "role": "authenticated"}';
select lives_ok(
  $$ update weddings set run_sheet = '[{"id":"a","time":"09:00","title":"Hide the surprise fiddler","place":"","who":"Ben"}]' where id = test_uuid('2600') $$,
  'a member writes their day'
);
select is((select run_sheet->0->>'title' from weddings where id = test_uuid('2600')), 'Hide the surprise fiddler', 'it is kept');
select throws_ok(
  $$ update weddings set run_sheet = '{"not":"a list"}' where id = test_uuid('2600') $$,
  '23514', null, 'only a list'
);
select throws_ok(
  $$ update weddings set run_sheet = (select jsonb_agg(i) from generate_series(1, 61) i) where id = test_uuid('2600') $$,
  '23514', null, 'with an end to it'
);
select lives_ok($$ update weddings set run_sheet = run_sheet || '[]' where id = test_uuid('2600') $$, 'and it can be changed again');

-- someone else ---------------------------------------------------------
set local request.jwt.claims = '{"sub": "00000000-0000-0000-0000-000000002602", "role": "authenticated"}';
select is((select count(*)::int from weddings where run_sheet is not null), 0, 'another account sees none of it');

-- a guest --------------------------------------------------------------
set local role anon;
set local request.jwt.claims = '{"role": "anon"}';
select isnt(get_public_wedding('b26-live'), null, 'the invitation is open');
select unalike(get_public_wedding('b26-live')::text, '%surprise fiddler%', 'and never tells guests the running order');

select * from finish();
rollback;
