import { fmtDate, type RunStep } from "../../lib/data";
import { hourOf } from "../../lib/runSheet";
import { useApp } from "../../lib/store";
import { useT } from "../../lib/i18n";

/** The day on paper: the hours, then who to call. Shown only in print, like SeatingSheet. */
export default function DaySheet({ steps }: { steps: RunStep[] }) {
  const { db } = useApp();
  const { t, locale } = useT();
  const call = db.vendors.filter((v) => v.status === "Booked" && (v.phone || v.email || v.contact));
  return (
    <div id="day-sheet" aria-hidden="true">
      <header className="sheet-head">
        <h1>{db.wedding.names || t("dy.title")}</h1>
        <p>{[fmtDate(db.wedding.date, { weekday: "long", day: "numeric", month: "long", year: "numeric" }), db.wedding.venue, db.wedding.location].filter(Boolean).join(" · ")}</p>
      </header>
      <section>
        <h2>{t("dy.title")}</h2>
        <table className="sheet-table">
          <thead><tr><th>{t("dy.f.time")}</th><th>{t("dy.f.what")}</th><th>{t("dy.f.where")}</th><th>{t("dy.f.who")}</th></tr></thead>
          <tbody>
            {steps.map((s) => <tr key={s.id}><td className="nowrap"><strong>{s.time ? hourOf(s.time) : ""}</strong></td><td>{s.title}</td><td>{s.place}</td><td>{s.who}</td></tr>)}
          </tbody>
        </table>
      </section>
      {call.length > 0 && (
        <section className="sheet-block sheet-next">
          <h2>{t("dy.call")}</h2>
          <table className="sheet-table">
            <tbody>{call.map((v) => <tr key={v.id}><td><strong>{v.company}</strong></td><td>{v.contact}</td><td className="nowrap">{v.phone}</td><td>{v.email}</td></tr>)}</tbody>
          </table>
        </section>
      )}
      <footer className="sheet-foot">{t("se.sheet.printed", { date: new Date().toLocaleDateString(locale, { year: "numeric", month: "long", day: "numeric" }) })}</footer>
    </div>
  );
}
