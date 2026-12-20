-- ============================================================
-- Twofold · 0027 · more questions on the reply
--
-- A couple can ask guests what they'd drink, whether they want a seat on
-- the transfer, and about allergies. Which questions are asked lives in
-- invitation_config.design_data (0020), already sent to guests; the answers
-- live in rsvps.details:
--   { "drinks": ["red", "none"], "seats": 2, "allergies": "nuts" }
-- Only those three keys are ever stored, each one bounded here.
--
-- submit_rsvp_impl and submit_rsvp_verified gain p_details, last and with a
-- default, so a server still sending the old arguments keeps working. The
-- shorter versions are dropped first: two overloads would make such a call
-- ambiguous. Grants are the same as 0011's: the service role only.
-- Additive and idempotent.
-- ============================================================

alter table rsvps add column if not exists details jsonb not null default '{}'::jsonb;

-- what a guest sent, checked and reduced to the keys we know
create or replace function clean_reply_details(p_details jsonb)
returns jsonb
language plpgsql immutable
set search_path = public
as $$
declare
  v_out       jsonb := '{}'::jsonb;
  v_allergies text;
begin
  if p_details is null or p_details = 'null'::jsonb then return v_out; end if;
  if jsonb_typeof(p_details) <> 'object' then
    raise exception 'those answers were not understood' using errcode = 'P0003';
  end if;

  if coalesce(jsonb_typeof(p_details -> 'drinks'), 'null') <> 'null' then
    if jsonb_typeof(p_details -> 'drinks') <> 'array' then
      raise exception 'unknown drink' using errcode = 'P0003';
    end if;
    if not (p_details -> 'drinks') <@ '["sparkling", "white", "red", "beer", "spirits", "none"]'::jsonb
       or jsonb_array_length(p_details -> 'drinks') > 6 then
      raise exception 'unknown drink' using errcode = 'P0003';
    end if;
    if jsonb_array_length(p_details -> 'drinks') > 0 then
      v_out := v_out || jsonb_build_object('drinks', p_details -> 'drinks');
    end if;
  end if;

  -- 0 means "no, thank you", which is an answer too
  if coalesce(jsonb_typeof(p_details -> 'seats'), 'null') <> 'null' then
    if jsonb_typeof(p_details -> 'seats') <> 'number' or (p_details ->> 'seats') !~ '^[0-9]{1,2}$' then
      raise exception 'unknown number of seats' using errcode = 'P0003';
    end if;
    if (p_details ->> 'seats')::int > 12 then
      raise exception 'too many seats' using errcode = 'P0003';
    end if;
    v_out := v_out || jsonb_build_object('seats', (p_details ->> 'seats')::int);
  end if;

  if coalesce(jsonb_typeof(p_details -> 'allergies'), 'null') <> 'null' then
    if jsonb_typeof(p_details -> 'allergies') <> 'string' then
      raise exception 'those allergies were not understood' using errcode = 'P0003';
    end if;
    v_allergies := btrim(p_details ->> 'allergies');
    if length(v_allergies) > 200 then
      raise exception 'those allergies are too long' using errcode = 'P0003';
    end if;
    if v_allergies <> '' then
      v_out := v_out || jsonb_build_object('allergies', v_allergies);
    end if;
  end if;

  return v_out;
end;
$$;

revoke all on function clean_reply_details(jsonb) from public, anon, authenticated;

drop function if exists submit_rsvp_verified(uuid, text, text, answer_t, text, text, text, text, text);
drop function if exists submit_rsvp_impl(uuid, text, text, answer_t, text, text, text, text, text, integer);

-- 0011's version, with p_details
create or replace function submit_rsvp_impl(
  p_token          uuid,
  p_slug           text,
  p_name           text,
  p_answer         answer_t,
  p_meal           text,
  p_note           text,
  p_source         text,
  p_plus_one       text,
  p_plus_one_meal  text,
  p_wedding_ceiling integer,
  p_details        jsonb default null
)
returns jsonb
language plpgsql security definer
set search_path = public
as $$
declare
  v_wedding uuid;
  v_guest   uuid;
  v_recent  int;
  v_source  text := coalesce(nullif(p_source, ''), 'link');
  v_name    text := btrim(coalesce(p_name, ''));
  v_plus    text := nullif(btrim(coalesce(p_plus_one, '')), '');
  v_details jsonb;
begin
  if p_token is not null then
    select wedding_id, id into v_wedding, v_guest
      from guests where rsvp_token = p_token;
    if v_wedding is null then
      raise exception 'invalid invitation token' using errcode = 'P0001';
    end if;
  else
    select id into v_wedding from weddings where slug = p_slug;
    if v_wedding is null then
      raise exception 'unknown wedding' using errcode = 'P0001';
    end if;
  end if;

  if not wedding_is_live(v_wedding) then
    raise exception 'this invitation is not open yet' using errcode = 'P0006';
  end if;

  -- what a guest can send, bounded
  if length(v_name) < 2 then
    raise exception 'a name is required' using errcode = 'P0003';
  end if;
  if length(v_name) > 120 or length(coalesce(v_plus, '')) > 120 then
    raise exception 'that name is too long' using errcode = 'P0003';
  end if;
  if length(coalesce(p_meal, '')) > 80 or length(coalesce(p_plus_one_meal, '')) > 80 then
    raise exception 'that meal choice is too long' using errcode = 'P0003';
  end if;
  if length(coalesce(p_note, '')) > 1000 then
    raise exception 'that note is too long' using errcode = 'P0003';
  end if;
  if v_source not in ('link', 'whatsapp', 'instagram', 'messenger', 'email') then
    raise exception 'unknown source' using errcode = 'P0003';
  end if;
  v_details := clean_reply_details(p_details);
  -- someone who isn't coming needs no drink and no seat
  if p_answer <> 'yes' then v_details := '{}'::jsonb; end if;

  -- 6 an hour per personal link; the open link's per-wedding ceiling is set
  -- by the caller (strict for the anonymous path, a backstop for the API)
  select count(*) into v_recent from rsvps
   where at > now() - interval '1 hour'
     and ((p_token is not null and guest_id = v_guest)
       or (p_token is null and wedding_id = v_wedding));
  if (p_token is not null and v_recent >= 6) or (p_token is null and v_recent >= p_wedding_ceiling) then
    raise exception 'too many submissions — try again shortly' using errcode = 'P0002';
  end if;

  insert into rsvps (wedding_id, guest_id, name, answer, meal, note, source, plus_one, plus_one_meal, details)
  values (v_wedding, v_guest, v_name, p_answer, p_meal, p_note, v_source, v_plus, p_plus_one_meal, v_details);

  return jsonb_build_object('ok', true);
end;
$$;

revoke all on function submit_rsvp_impl(uuid, text, text, answer_t, text, text, text, text, text, integer, jsonb)
  from public, anon, authenticated;

create or replace function submit_rsvp_verified(
  p_token         uuid,
  p_slug          text,
  p_name          text,
  p_answer        answer_t,
  p_meal          text,
  p_note          text,
  p_source        text,
  p_plus_one      text default null,
  p_plus_one_meal text default null,
  p_details       jsonb default null
)
returns jsonb
language sql security definer
set search_path = public
as $$
  select submit_rsvp_impl(p_token, p_slug, p_name, p_answer, p_meal, p_note, p_source, p_plus_one, p_plus_one_meal, 300, p_details);
$$;

revoke all on function submit_rsvp_verified(uuid, text, text, answer_t, text, text, text, text, text, jsonb)
  from public, anon, authenticated;
grant execute on function submit_rsvp_verified(uuid, text, text, answer_t, text, text, text, text, text, jsonb) to service_role;
