/**
 * "Good to know", as the couple writes it: where to stay, getting there,
 * children and gifts. On every design and every plan; guests see it under
 * the reply, and only what's filled in.
 */
import { Plus, Trash2 } from "lucide-react";
import { DETAIL_LIMITS as L, webLink, type GoodToKnow, type Stay } from "../../../api/_lib/guestDetails";
import type { InvitationConfig } from "../../lib/store";
import { useT } from "../../lib/i18n";
import { Field, inputCls } from "../ui";
import { Panel } from "./Panel";

const small = `${inputCls} !px-3 !py-2 !text-[14px]`;

export function GuestInfo({ cfg, setCfg }: { cfg: InvitationConfig; setCfg: (p: Partial<InvitationConfig>) => void }) {
  const { t } = useT();
  const info: GoodToKnow = cfg.designData?.goodToKnow ?? {};
  const stays = info.stays ?? [];
  const set = (p: Partial<GoodToKnow>) => setCfg({ designData: { ...(cfg.designData ?? {}), goodToKnow: { ...info, ...p } } });
  const setStay = (i: number, p: Partial<Stay>) => set({ stays: stays.map((s, j) => (j === i ? { ...s, ...p } : s)) });
  return (
    <Panel title={t("inv.k.title")}>
      <div className="space-y-4">
        <p className="text-[13px] text-[var(--pl-ink-2)]">{t("inv.k.help")}</p>
        <div className="space-y-3" role="group" aria-label={t("guest.know.stays")}>
          <p className="text-[13px] text-[rgb(28_26_23/.7)]">{t("guest.know.stays")}</p>
          {stays.map((s, i) => (
            <div key={i} className="space-y-2 border-t border-[var(--pl-line)] pt-3 first-of-type:border-t-0 first-of-type:pt-0">
              <div className="grid grid-cols-[1fr_auto] gap-2">
                <input className={small} maxLength={L.stayName} placeholder={t("inv.k.stay.ph")} aria-label={t("inv.k.stay", { n: i + 1 })} value={s.name ?? ""} onChange={(e) => setStay(i, { name: e.target.value })} />
                <button onClick={() => set({ stays: stays.filter((_, j) => j !== i) })} aria-label={t("inv.k.stay.remove", { n: i + 1 })} className="flex h-10 w-10 items-center justify-center rounded-full text-[var(--pl-ink-2)] transition hover:bg-[rgb(28_26_23/.05)] hover:text-[#a53d28] cursor-pointer"><Trash2 size={14} /></button>
              </div>
              <input className={small} maxLength={L.stayNote} placeholder={t("inv.k.stayNote.ph")} aria-label={t("inv.k.stayNote", { n: i + 1 })} value={s.note ?? ""} onChange={(e) => setStay(i, { note: e.target.value })} />
              <input className={small} inputMode="url" autoCapitalize="none" maxLength={L.url} placeholder={t("inv.k.stayUrl.ph")} aria-label={t("inv.k.stayUrl", { n: i + 1 })} value={s.url ?? ""} onChange={(e) => setStay(i, { url: e.target.value })} />
              {s.url?.trim() && !webLink(s.url) && <p role="status" className="text-[12.5px] text-[#a53d28]">{t("inv.k.stayUrl.bad")}</p>}
            </div>
          ))}
          {stays.length < L.stays && (
            <button onClick={() => set({ stays: [...stays, { name: "", note: "", url: "" }] })} className="pl-quiet w-full"><Plus size={14} /> {t("inv.k.addStay")}</button>
          )}
        </div>
        {(["travel", "children", "gifts"] as const).map((key) => (
          <Field key={key} label={t(`guest.know.${key}`)}>
            <textarea className={inputCls} rows={2} maxLength={L.text} placeholder={t(`inv.k.${key}.ph`)} value={info[key] ?? ""} onChange={(e) => set({ [key]: e.target.value })} />
          </Field>
        ))}
      </div>
    </Panel>
  );
}
