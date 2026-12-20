/**
 * What a classic invitation shows beside the basics, for guests and in the
 * planner's preview: the couple's extra questions on the reply, and "Good to
 * know" under it. The studio designs draw the same from luma-bridge.js.
 */
import { DETAIL_LIMITS, DRINKS, toggleDrink, type Drink, type GoodToKnowShown, type GuestQuestions, type ReplyDetails } from "../../api/_lib/guestDetails";

type T = (key: string, vars?: Record<string, string | number>) => string;
interface Colors { bg: string; ink: string; accent: string }

const label = "mb-1.5 block text-caption font-extrabold uppercase tracking-label opacity-60";

/** what the form holds: `transfer` stays null until they answer */
export interface AskState { drinks: Drink[]; transfer: boolean | null; allergies: string }
export const NO_ANSWERS: AskState = { drinks: [], transfer: null, allergies: "" };

/** the form's answers as they're sent, only for what the couple asks; `party` is how many are coming */
export function answersOf(a: AskState, asks: Required<GuestQuestions> | null, party: number): ReplyDetails | null {
  if (!asks) return null;
  const out: ReplyDetails = {
    ...(asks.drinks && a.drinks.length ? { drinks: a.drinks } : {}),
    ...(asks.transfer && a.transfer !== null ? { seats: a.transfer ? party : 0 } : {}),
    ...(asks.allergies && a.allergies.trim() ? { allergies: a.allergies.trim() } : {}),
  };
  return Object.keys(out).length ? out : null;
}

export function ReplyQuestions({ asks, value, onChange, colors, t }: {
  asks: Required<GuestQuestions>; value: AskState; onChange: (v: AskState) => void; colors: Colors; t: T;
}) {
  const chip = (on: boolean) => ({
    className: `min-h-[40px] rounded-full border px-4 py-1.5 text-caption font-bold transition cursor-pointer ${on ? "" : "opacity-70 hover:opacity-100"}`,
    style: on ? { background: colors.ink, color: colors.bg, borderColor: colors.ink } : { borderColor: `${colors.accent}55` },
  });
  return (
    <>
      {asks.drinks && (
        <div className="mt-4" role="group" aria-label={t("guest.drinks")}>
          <p className={label}>{t("guest.drinks")}</p>
          <div className="flex flex-wrap gap-1.5">
            {DRINKS.map((d) => {
              const on = value.drinks.includes(d);
              return (
                <button key={d} type="button" aria-pressed={on} onClick={() => onChange({ ...value, drinks: toggleDrink(value.drinks, d) })} {...chip(on)}>
                  {t(`drink.${d}`)}
                </button>
              );
            })}
          </div>
        </div>
      )}
      {asks.transfer && (
        <div className="mt-4" role="group" aria-label={t("guest.transfer")}>
          <p className={label}>{t("guest.transfer")}</p>
          <div className="flex flex-wrap gap-1.5">
            {([true, false] as const).map((v) => (
              <button key={String(v)} type="button" aria-pressed={value.transfer === v} onClick={() => onChange({ ...value, transfer: v })} {...chip(value.transfer === v)}>
                {t(v ? "guest.transfer.yes" : "guest.transfer.no")}
              </button>
            ))}
          </div>
        </div>
      )}
      {asks.allergies && (
        <label className="mt-4 block">
          <span className={label}>{t("guest.allergies")}</span>
          <input
            value={value.allergies} maxLength={DETAIL_LIMITS.allergies} placeholder={t("guest.allergies.ph")}
            onChange={(e) => onChange({ ...value, allergies: e.target.value })}
            className="w-full rounded-xl border bg-transparent px-4 py-3 text-body placeholder:opacity-40 focus:outline-none focus:ring-2"
            style={{ borderColor: `${colors.accent}55` }}
          />
        </label>
      )}
    </>
  );
}

export function GoodToKnow({ info, colors, serif, t }: { info: GoodToKnowShown; colors: Colors; serif: boolean; t: T }) {
  const rule = { borderTop: `1px solid ${colors.accent}33` };
  const lines = ([["travel", info.travel], ["children", info.children], ["gifts", info.gifts]] as const).filter(([, text]) => text);
  return (
    <section className="mt-12 px-1 text-center" aria-label={t("guest.know")}>
      <h2 className="text-[1.9rem] leading-tight sm:text-[2.2rem]" style={{ fontWeight: serif ? 500 : 700 }}>{t("guest.know")}</h2>
      <div className="mx-auto mt-6 max-w-md text-left">
        {info.stays.length > 0 && (
          <div className="py-4" style={rule}>
            <h3 className="text-body font-bold">{t("guest.know.stays")}</h3>
            <ul className="mt-2 space-y-3">
              {info.stays.map((s, i) => (
                <li key={`${s.name}-${i}`} className="flex items-baseline gap-4">
                  <span className="min-w-0 flex-1 break-words">
                    <span className="block text-body">{s.name}</span>
                    {s.note && <span className="block text-caption opacity-70">{s.note}</span>}
                  </span>
                  {s.url && (
                    <a href={s.url} target="_blank" rel="noopener noreferrer" aria-label={t("guest.viewItem", { name: s.name })}
                      className="shrink-0 py-1 text-caption underline underline-offset-4" style={{ textDecorationColor: colors.accent }}>{t("guest.view")}</a>
                  )}
                </li>
              ))}
            </ul>
          </div>
        )}
        {lines.map(([key, text]) => (
          <div key={key} className="py-4" style={rule}>
            <h3 className="text-body font-bold">{t(`guest.know.${key}`)}</h3>
            <p className="mt-1 whitespace-pre-line break-words text-body leading-relaxed opacity-80">{text}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
