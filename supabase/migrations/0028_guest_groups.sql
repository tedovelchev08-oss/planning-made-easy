-- ============================================================
-- Twofold · 0028 · families, and who sits apart
--
-- A guest can belong to a family or group (the couple's own words for it)
-- and be kept at another table from some guests. Both only help the couple
-- with seating: neither is ever sent to guests (get_public_wedding and
-- get_invited_guest name their columns).
--
-- apart holds guest ids. They aren't foreign keys: a guest who is removed
-- leaves an id nobody answers to, which the planner ignores.
-- Nullable on purpose: an older tab still open saves guests without them.
-- RLS and grants on guests cover new columns as they are. Additive, idempotent.
-- ============================================================

alter table guests add column if not exists household text;
alter table guests add column if not exists apart uuid[];

do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'guests_household_size') then
    alter table guests add constraint guests_household_size check (household is null or length(household) <= 80);
  end if;
  if not exists (select 1 from pg_constraint where conname = 'guests_apart_size') then
    alter table guests add constraint guests_apart_size check (apart is null or cardinality(apart) <= 50);
  end if;
end;
$$;
