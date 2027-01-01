-- ============================================================
-- Twofold · 0029 · the wedding day, hour by hour
--
-- What happens when, where and who does it: a list the couple writes for
-- themselves and the people who work that day. [{id, time, title, place, who}]
--
-- On weddings rather than in invitation_config.design_data on purpose:
-- get_public_wedding sends all of design_data to guests, and names the
-- columns it takes from weddings. Guests never get this.
-- Nullable: an older tab still open saves the wedding without it.
-- RLS and grants on weddings cover new columns as they are. Additive, idempotent.
-- ============================================================

alter table weddings add column if not exists run_sheet jsonb;

do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'weddings_run_sheet_shape') then
    alter table weddings add constraint weddings_run_sheet_shape check (
      run_sheet is null
      or case when jsonb_typeof(run_sheet) = 'array' then jsonb_array_length(run_sheet) <= 60 and length(run_sheet::text) <= 40000 else false end
    );
  end if;
end;
$$;
