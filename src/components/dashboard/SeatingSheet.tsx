import { useMemo } from "react";
import { fmtDate } from "../../lib/data";
import { mealName as nameOfMeal } from "../../lib/menu";
import { useApp } from "../../lib/store";
import { NO_MEAL, seatingManifest } from "../../lib/seating";
import { useT } from "../../lib/i18n";
import { RoomPlan } from "./RoomPlan";

/**
 * The printable seating chart.
 *
 * Lives in the DOM but is invisible on screen; @media print in index.css hides
 * the app and reveals this. Printing to PDF that way keeps real vector text —
 * a rasterising library would add a large dependency and make guest names
 * fuzzy at exactly the size a caterer needs to read them.
 *
 * Deliberately black on white with no brand colour: this gets printed on
 * whatever is in the venue office, and ink is not free.
 */
export default function SeatingSheet() {
  const { db } = useApp();
  const { t, locale } = useT();
  const m = useMemo(() => seatingManifest(db.tables, db.guests), [db.tables, db.guests]);
  // meals are stored in English and printed in the couple's language
  const mealName = (x: string) => (x === NO_MEAL ? t("se.sheet.noMeal") : nameOfMeal(x, t));
  const printedOn = new Date().toLocaleDateString(locale, {
    year: "numeric", month: "long", day: "numeric",
  });

  return (
    <div id="seating-sheet" aria-hidden="true">
      <header className="sheet-head">
        <h1>{db.wedding.names || t("se.sheet.title")}</h1>
        <p>
          {db.wedding.date ? fmtDate(db.wedding.date, { weekday: "long", day: "numeric", month: "long", year: "numeric" }) : ""}
          {db.wedding.venue ? ` · ${db.wedding.venue}` : ""}
          {db.wedding.location ? `, ${db.wedding.location}` : ""}
        </p>
        <p className="sheet-sub">
          {t("se.sheet.sub", { tables: m.totals.tables, seated: m.totals.seated })}
          {m.totals.unassignedConfirmed > 0 && ` · ${t("se.sheet.toSeat", { n: m.totals.unassignedConfirmed })}`}
        </p>
      </header>

      {/* where the tables stand: what the venue sets the room by */}
      {db.tables.length > 0 && (
        <section className="sheet-block">
          <h2>{t("se.sheet.room")}</h2>
          <RoomPlan tables={db.tables} objects={db.venueObjects ?? []} guests={db.guests} />
        </section>
      )}

      {/* Then the kitchen sheet: it is the page a caterer actually keeps. */}
      {(m.meals.length > 0 || m.dietary.length > 0) && (
        <section className="sheet-block">
          <h2>{t("se.sheet.kitchen")}</h2>
          {m.meals.length > 0 && (
            <ul className="sheet-inline">
              {m.meals.map((x) => (
                <li key={x.label}>
                  <strong>{x.count}</strong> {mealName(x.label)}
                </li>
              ))}
            </ul>
          )}
          {m.dietary.length > 0 && (
            <table className="sheet-table">
              <thead>
                <tr><th>{t("se.sheet.dietary")}</th><th>{t("se.sheet.guests")}</th></tr>
              </thead>
              <tbody>
                {m.dietary.map((d) => (
                  <tr key={d.note}>
                    <td className="nowrap"><strong>{d.note}</strong> ({d.names.length})</td>
                    <td>{d.names.join(", ")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      )}

      <section className="sheet-block">
        <h2>{t("se.sheet.tables")}</h2>
        <div className="sheet-tables">
          {m.tables.map((tb) => (
            <div key={tb.id} className="sheet-card">
              <h3>
                {tb.name}
                <span className="sheet-count">
                  {tb.seated.length}/{tb.capacity}
                  {tb.over && ` — ${t("se.sheet.over")}`}
                </span>
              </h3>
              {tb.seated.length === 0 ? (
                <p className="sheet-empty">{t("se.sheet.noOne")}</p>
              ) : (
                <ol>
                  {tb.seated.map((s, i) => (
                    <li key={`${s.name}-${i}`}>
                      {s.name}
                      {s.isPlusOne && <span className="sheet-tag">+1</span>}
                      {s.meal && <span className="sheet-meal"> · {mealName(s.meal)}</span>}
                      {s.dietary && <span className="sheet-diet"> · {s.dietary}</span>}
                    </li>
                  ))}
                </ol>
              )}
            </div>
          ))}
        </div>
      </section>

      {m.unassigned.length > 0 && (
        <section className="sheet-block">
          {/* This count includes guests who have not replied, so it is larger
              than the "confirmed still to seat" figure in the header. Saying so
              here stops the two numbers reading as a contradiction. */}
          <h2>{t("se.sheet.notSeated", { n: m.unassigned.length })}</h2>
          <p className="sheet-note">
            {t("se.sheet.includes", { n: m.totals.unassignedConfirmed })}
          </p>
          <p className="sheet-names">
            {m.unassigned.map((s) => s.name).join(" · ")}
          </p>
        </section>
      )}

      <footer className="sheet-foot">
        {t("se.sheet.printed", { date: printedOn })}
      </footer>
    </div>
  );
}
