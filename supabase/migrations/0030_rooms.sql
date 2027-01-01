-- ============================================================
-- Twofold · 0030 · the seating room as a real place
--
-- · weddings.room: which floor, tables, chairs and dance floor the room is
--   drawn with ({floor, table, chair, dance}); null is the plain plan. On
--   weddings, so guests never get it: get_public_wedding names its columns.
-- · tables and venue_objects can be turned (angle, in degrees) and can look
--   different from the rest of their room (look).
-- · a square table, and many more things to put in the room.
--
-- Showing the room as a real place belongs to Luxe. As with 0006, that is the
-- planner's business only: the values are decoration and open nothing.
-- RLS and grants cover new columns as they are. Additive, idempotent.
-- ============================================================

alter type table_shape_t add value if not exists 'square';

alter table weddings add column if not exists room jsonb;
alter table tables add column if not exists angle numeric not null default 0;
alter table tables add column if not exists look text;
alter table venue_objects add column if not exists angle numeric not null default 0;
alter table venue_objects add column if not exists look text;

do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'weddings_room_shape') then
    alter table weddings add constraint weddings_room_shape
      check (room is null or (jsonb_typeof(room) = 'object' and length(room::text) <= 300));
  end if;
  if not exists (select 1 from pg_constraint where conname = 'tables_angle_check') then
    alter table tables add constraint tables_angle_check check (angle >= 0 and angle < 360);
  end if;
  if not exists (select 1 from pg_constraint where conname = 'tables_look_check') then
    alter table tables add constraint tables_look_check check (look in ('lawn', 'barn', 'hall'));
  end if;
  if not exists (select 1 from pg_constraint where conname = 'venue_objects_angle_check') then
    alter table venue_objects add constraint venue_objects_angle_check check (angle >= 0 and angle < 360);
  end if;
  if not exists (select 1 from pg_constraint where conname = 'venue_objects_look_check') then
    alter table venue_objects add constraint venue_objects_look_check check (look in ('lawn', 'barn', 'hall'));
  end if;
end;
$$;

alter table venue_objects drop constraint if exists venue_objects_kind_check;
alter table venue_objects add constraint venue_objects_kind_check check (kind in (
  'dance', 'stage', 'bar', 'entrance', 'cake', 'photo',
  'high', 'dj', 'band', 'piano', 'speaker',
  'buffet', 'sweets', 'tower', 'icecream',
  'rows', 'aisle', 'arch', 'book', 'gifts',
  'pedestal', 'roses', 'hedge', 'olive', 'topiary', 'lanterns',
  'lounge', 'pair', 'bench', 'rug', 'parasol', 'column'
));
