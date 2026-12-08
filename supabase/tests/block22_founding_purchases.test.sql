-- ============================================================
-- Twofold · pgTAP · Block 22: founding prices at checkout (0025)
-- Run with: supabase test db
--
-- Seats are counted one per couple; a purchase refunded in full gives its
-- seat back; a founding couple is known as one; only the server may ask.
-- ============================================================

begin;
select plan(7);

insert into auth.users (id, email, encrypted_password, email_confirmed_at) values
  ('00000000-0000-0000-0000-000000000221', 'a22@example.com', 'hashed', now()),
  ('00000000-0000-0000-0000-000000000222', 'b22@example.com', 'hashed', now());
insert into weddings (id, owner_id, slug, names, date) values
  ('00000000-0000-0000-0000-0000000002a1', '00000000-0000-0000-0000-000000000221', 'b22-one', 'A & B', now() + interval '1 year'),
  ('00000000-0000-0000-0000-0000000002a2', '00000000-0000-0000-0000-000000000222', 'b22-two', 'C & D', now() + interval '1 year'),
  ('00000000-0000-0000-0000-0000000002a3', '00000000-0000-0000-0000-000000000222', 'b22-three', 'E & F', now() + interval '1 year');

select has_column('public', 'purchases', 'founding', 'purchases record whether they were at the founding price');

-- couple 1: Celebration at the founding price, then the founding upgrade to Luxe
insert into purchases (wedding_id, user_id, tier, stripe_payment_intent_id, amount, currency, founding) values
  ('00000000-0000-0000-0000-0000000002a1', '00000000-0000-0000-0000-000000000221', 'celebration', 'pi_b22_1', 3900, 'eur', true),
  ('00000000-0000-0000-0000-0000000002a1', '00000000-0000-0000-0000-000000000221', 'luxe', 'pi_b22_2', 4000, 'eur', true);
-- couple 2: founding, then refunded in full
insert into purchases (wedding_id, user_id, tier, stripe_payment_intent_id, amount, amount_refunded, currency, status, founding) values
  ('00000000-0000-0000-0000-0000000002a2', '00000000-0000-0000-0000-000000000222', 'celebration', 'pi_b22_3', 3900, 3900, 'eur', 'refunded', true);
-- couple 3: the usual price
insert into purchases (wedding_id, tier, stripe_payment_intent_id, amount, currency) values
  ('00000000-0000-0000-0000-0000000002a3', 'celebration', 'pi_b22_4', 4900, 'eur');

select is((select seats_taken from founding_status(null)), 1, 'one seat per couple; a full refund gives it back; the usual price takes none');
select is((select wedding_founding from founding_status('00000000-0000-0000-0000-0000000002a1')), true, 'a couple who bought at the founding price is a founding couple');
select is((select wedding_founding from founding_status('00000000-0000-0000-0000-0000000002a2')), false, 'not once refunded in full');
select is((select wedding_founding from founding_status('00000000-0000-0000-0000-0000000002a3')), false, 'nor a couple who paid the usual price');

select ok(
  not has_function_privilege('anon', 'public.founding_status(uuid)', 'execute')
  and not has_function_privilege('authenticated', 'public.founding_status(uuid)', 'execute'),
  'only the server can ask'
);
set local role service_role;
select lives_ok($$ select * from founding_status(null) $$, 'the server can');

select * from finish();
rollback;
