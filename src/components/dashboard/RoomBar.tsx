import React from "react";
import { Copy, Palette, Pencil, Trash2, Users, X } from "lucide-react";
import type { TableShape } from "../../lib/data";
import { sizeOf, type Item } from "../../lib/pulling";
import type { RoomLook } from "../../lib/looks";
import { useT } from "../../lib/i18n";
import { TableName } from "./SeatingParts";

const CHANGE: TableShape[] = ["round", "rect", "square", "head"];
const ICON: Record<string, string> = { round: "h-4 w-4 rounded-full", rect: "h-2 w-[22px] rounded-[1px]", square: "h-[15px] w-[15px] rounded-[1px]", head: "h-1.5 w-[22px] rounded-[1px] border-t-[3px]" };

/** what can be done with the table or thing that is chosen */
export function RoomBar({ item, name, room, phone, refit, onShape, onOpen, onLook, onCopy, onRemove, onClose }: {
  item: Item;
  name: string;
  room: RoomLook | undefined;
  phone: boolean;
  /** where the focus goes when it was chosen with the keyboard */
  refit: React.RefObject<HTMLButtonElement>;
  onShape: (s: TableShape) => void;
  onOpen: () => void;
  onLook: () => void;
  onCopy: () => void;
  onRemove: () => void;
  onClose: () => void;
}) {
  const { t } = useT();
  const size = sizeOf(item, room), sweet = item.table?.shape === "sweetheart";
  const act = `flex items-center whitespace-nowrap justify-center gap-1.5 rounded-[2px] text-[13px] transition hover:bg-tint/6 focus-visible:outline-2 focus-visible:outline-bronze cursor-pointer ${phone ? "h-12 min-w-0 flex-1 flex-col !gap-0.5 text-[12px]" : "h-10 px-3"}`;
  const look = !!room && (!!item.table || item.thing?.kind === "dance");
  return (
    <div role="toolbar" aria-label={name} className={phone ? "px-3 pb-2 pt-1" : "flex items-center gap-1 rounded-[4px] bg-[var(--pl-card)] p-1.5 pl-4 text-[var(--pl-ink)] shadow-[0_18px_40px_-16px_rgb(0_0_0/.55)] ring-1 ring-[var(--pl-line)]"}>
      <div className={`flex items-center gap-3 ${phone ? "h-11" : "pr-2"}`}>
        <p className="min-w-0 max-w-[190px] flex-1">
          <span className="block truncate font-display text-[20px] leading-tight"><TableName name={name} /></span>
          <span className="block truncate text-[12.5px] leading-tight text-[var(--pl-ink-2)]">{t(`se.size.${size.unit}`, { n: size.n, m: size.m ?? "" })}</span>
        </p>
        {item.table && !sweet && (
          <div role="group" aria-label={t("se.f.shape")} className="ml-auto flex shrink-0 rounded-full p-0.5 ring-1 ring-[var(--pl-line)]">
            {CHANGE.map((s) => (
              <button key={s} type="button" aria-pressed={item.table.shape === s} aria-label={t(`se.shape.${s}`)} title={t(`se.shape.${s}`)} onClick={() => onShape(s)}
                className={`flex h-9 w-10 items-center justify-center rounded-full transition cursor-pointer ${item.table.shape === s ? "bg-act text-on-act" : "hover:bg-tint/6"}`}>
                <span aria-hidden="true" className={`border-[1.5px] border-current ${ICON[s]}`} />
              </button>
            ))}
          </div>
        )}
        {phone && <button type="button" onClick={onClose} aria-label={t("se.close")} className={`flex h-11 w-9 shrink-0 items-center justify-center cursor-pointer ${item.table && !sweet ? "" : "ml-auto"}`}><X size={18} strokeWidth={1.6} /></button>}
      </div>
      <div className={`flex ${phone ? "border-t border-[var(--pl-line)]" : "border-l border-[var(--pl-line)] pl-1"}`}>
        <button ref={refit} type="button" onClick={onOpen} className={act}>{item.table ? <Users size={15} strokeWidth={1.6} aria-hidden="true" /> : <Pencil size={15} strokeWidth={1.6} aria-hidden="true" />}{t(item.table ? "se.act.guests" : "se.edit")}</button>
        {look && <button type="button" onClick={onLook} className={act}><Palette size={15} strokeWidth={1.6} aria-hidden="true" />{t("se.act.look")}</button>}
        {!sweet && <button type="button" onClick={onCopy} className={act}><Copy size={15} strokeWidth={1.6} aria-hidden="true" />{t("se.act.copy")}</button>}
        <button type="button" onClick={onRemove} className={`${act} text-no`}><Trash2 size={15} strokeWidth={1.6} aria-hidden="true" />{t("se.remove")}</button>
      </div>
    </div>
  );
}
