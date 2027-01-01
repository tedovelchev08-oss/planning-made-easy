import React from "react";
import { AlertTriangle, Plus } from "lucide-react";
import { initials, type Guest, type SeatTable } from "../../lib/data";
import { M, SEAT, chairSpots, tableForm, turned } from "../../lib/floor";
import { chairs } from "../../lib/seating";
import type { RoomLook } from "../../lib/looks";
import { useT } from "../../lib/i18n";
import { Picture, useDrafted, type Draft } from "./RoomItem";
import { SKIN, TableName, TableNode, skinOf } from "./SeatingParts";

/**
 * A table on the floor with its guests: drawn by hand in the plain plan, its
 * own picture in a real room. Every seat is a button, whichever it is.
 */
export function RoomTable({ table: saved, guests, room, draft, scale, far, phone, picked, justSeated, couple, red, onTable, onSeat, onGuestDrop, ...node }: Omit<React.ComponentProps<typeof TableNode>, "table" | "children"> & {
  /** where it is drawn, which can be a little beside where it was put */
  table: SeatTable;
  guests: Guest[];
  room: RoomLook | undefined;
  draft: Draft;
  /** px on the screen to a px of the plan */
  scale: number;
  /** the whole of a big room at once: its chairs are dots */
  far: boolean;
  phone: boolean;
  picked: Guest | null;
  justSeated: string | null;
  couple: [string, string];
  /** it stands on something */
  red: boolean;
  onTable: (byKey: boolean) => void;
  onSeat: (i: number, holder: Guest | undefined) => void;
  onGuestDrop: (id: string) => void;
}) {
  const { t } = useT();
  const table = useDrafted(draft, saved.id)?.table ?? saved;
  const sweet = table.shape === "sweetheart", f = tableForm(table), w = f.w * M, h = f.h * M;
  // everyone sat here gets a chair to be seen in, numbered or not
  const sat = sweet ? [] : chairs(table, guests);
  const n = sat.filter(Boolean).length, over = !sweet && n > table.capacity;
  const spots = chairSpots(table, sweet ? 2 : sat.length);
  const hot = !!picked && !sweet && n < table.capacity;
  const skin = SKIN[skinOf(table)], circle = f.as === "round";
  const [ax, ay] = turned(w, h, table.angle), [bx, by] = turned(w, -h, table.angle);
  const box = circle ? { w, h } : { w: Math.max(Math.abs(ax), Math.abs(bx)), h: Math.max(Math.abs(ay), Math.abs(by)) };
  // as wide as the table is at its middle; a name on paper may also reach over its edge a little
  const r = ((table.angle ?? 0) * Math.PI) / 180, across = Math.min(w / Math.max(0.001, Math.abs(Math.cos(r))), h / Math.max(0.001, Math.abs(Math.sin(r))));
  const along = Math.max(circle ? w * 0.86 : across * 0.94, room ? 134 : 72);
  const at = (p: { x: number; y: number }, size: number) => ({ left: p.x * M - size / 2, top: p.y * M - size / 2, width: size, height: size });
  return (
    <TableNode table={table} {...node}>
      <div className="relative" style={{ width: box.w * scale, height: box.h * scale }}
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => { e.preventDefault(); const id = e.dataTransfer.getData("text/plain"); if (id) onGuestDrop(id); }}>
        {room && <Picture item={{ table }} room={room} letters="" sat={sat.length} s={M * scale} />}
        <div className="absolute left-1/2 top-1/2" style={{ transform: `scale(${scale})`, transformOrigin: "0 0" }}>
          <button
            type="button" data-table={table.id} onClick={(e) => onTable(e.detail === 0)}
            aria-label={picked && !sweet ? t("se.seatAt", { guest: picked.name, table: table.name }) : sweet ? t("se.couple", { a: couple[0], b: couple[1] }) : t(over ? "se.openTable.over" : "se.openTable", { table: table.name, n, cap: table.capacity })}
            className={`absolute cursor-pointer transition-shadow ${circle ? "rounded-full" : "rounded-[6px]"}`}
            style={{
              left: -w / 2, top: -h / 2, width: w, height: h, transform: `rotate(${table.angle ?? 0}deg)`,
              ...(room ? { boxShadow: hot ? "0 0 0 2.5px #c9a86a" : over || red ? "0 0 0 2.5px var(--color-no-dot)" : undefined } : {
                background: sweet ? "linear-gradient(145deg,#1c1a17,#0f0e0d)" : skin.surface,
                boxShadow: `0 0 0 ${hot || red ? 2 : 1}px ${hot ? "#c9a86a" : over || red ? "var(--color-no-dot)" : sweet ? "rgb(201 168 106 / .55)" : skin.ring}, 0 16px 26px -18px rgb(60 40 15 / .55), inset 0 1px 0 var(--table-shine)`,
              }),
            }}
          />
          <span className={`pointer-events-none absolute flex -translate-x-1/2 -translate-y-1/2 flex-col items-center text-center ${room ? `rounded-[14px] bg-[var(--pl-card)]/90 ${far ? "px-3 py-1" : "px-2.5 py-0.5"}` : ""}`} style={{ maxWidth: along, width: "max-content" }}>
            {sweet ? (
              <span className={`max-w-full truncate font-accent italic leading-tight ${room ? "" : "text-[var(--pl-gold)]"}`} style={{ fontSize: far ? 21 : 15 }}>{couple[0]} &amp; {couple[1]}</span>
            ) : (
              <>
                <span className="max-w-full truncate font-display leading-tight" style={{ color: room ? undefined : skin.ink, fontSize: far ? 27 : room ? 17 : 19 }}><TableName name={table.name} /></span>
                <span className="flex items-center gap-1 tabular-nums leading-tight" style={{ color: over ? "var(--color-no)" : room ? "var(--pl-ink-2)" : skin.sub, fontSize: far ? 22 : Math.max(12, Math.min(16, 12 / scale)) }}>
                  {over && <AlertTriangle size={11} aria-hidden="true" />}
                  {t("se.nOf", { n, cap: table.capacity })}{over && <span> · {t("se.tooMany")}</span>}
                </span>
              </>
            )}
          </span>
          {sweet && spots.map((p, i) => <span key={i} aria-hidden="true" className="pointer-events-none absolute flex items-center justify-center rounded-full bg-[var(--pl-onyx)] text-[11.5px] font-medium text-[var(--pl-gold)]" style={at(p, SEAT - 4)}>{far ? null : initials(couple[i])}</span>)}
          {!sweet && spots.map((p, i) => {
            const g = sat[i], extra = i >= table.capacity;
            return (
              <button
                key={i} type="button"
                onClick={() => onSeat(i, g)}
                aria-label={g ? `${t("se.seat.taken", { i: i + 1, table: table.name, name: g.name })}${g.plusOneOf ? ` ${t("se.seat.plusOne")}` : ""}${g.dietary ? `, ${g.dietary}` : ""}` : picked ? t("se.seat.pick", { guest: picked.name, i: i + 1, table: table.name }) : t("se.seat.empty", { i: i + 1, table: table.name })}
                title={g ? `${g.name}${g.dietary ? ` · ${g.dietary}` : ""}` : undefined}
                className={`absolute z-10 flex items-center justify-center rounded-full text-[11.5px] font-medium transition-transform hover:scale-110 ${g && g.id === justSeated ? "pl-seat-in" : ""} ${phone ? "before:absolute before:-inset-[5px] before:content-['']" : ""} focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bronze cursor-pointer ${
                  g
                    ? `${extra ? "bg-[#7c2f22] text-[#f6e3dc]" : "bg-seat text-on-seat"} ${g.plusOneOf ? "ring-2 ring-plus-one" : ""}`
                    : hot ? "bg-[rgb(201_168_106/.2)] ring-2 ring-[var(--pl-gold)]"
                    // in a real room an empty chair is simply an empty chair
                    : room ? "hover:bg-[var(--pl-card)]/80 hover:ring-[1.4px] hover:ring-bronze" : "bg-seat-free ring-[1.4px] ring-bronze/60"
                }`}
                style={at(p, room && g ? SEAT - 5 : SEAT)}
              >
                {far ? null : g ? (g.plusOneOf ? "+1" : initials(g.name)) : <Plus size={12} className={`text-bronze ${room && !hot ? "opacity-0 hover:opacity-100" : ""}`} aria-hidden="true" />}
              </button>
            );
          })}
        </div>
      </div>
    </TableNode>
  );
}
