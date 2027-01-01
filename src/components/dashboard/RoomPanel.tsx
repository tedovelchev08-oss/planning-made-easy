/**
 * What can be put in the room, and what the room is: the two lists beside the
 * guests (on a phone under the room, sideways).
 */
import React from "react";
import type { FloorObjectKind, TableShape } from "../../lib/data";
import { smallPicture, viewPicture } from "../../lib/roomArt";
import { LOOKS, ROOM_PARTS, wholeRoom, type Look, type RoomLook } from "../../lib/looks";
import { THINGS, THING_GROUPS } from "../../lib/things";
import { useT } from "../../lib/i18n";
import { selectCls } from "../ui";
import { SHAPES } from "./SeatingParts";

export type Piece = { shape: TableShape } | { kind: FloorObjectKind };
/** what a dragged piece says it is */
export const PIECE = "application/x-twofold-piece";
export const readPiece = (d: DataTransfer): Piece | null => {
  const [a, b] = d.getData(PIECE).split(":");
  return a === "shape" && SHAPES.includes(b as TableShape) ? { shape: b as TableShape } : a === "kind" && b in THINGS ? { kind: b as FloorObjectKind } : null;
};

const SKETCH: Record<TableShape, string> = { round: "h-7 w-7 rounded-full", rect: "h-3.5 w-10", square: "h-7 w-7", head: "h-2.5 w-11", sweetheart: "h-2.5 w-5" };

/** its picture, or in the plain plan its outline */
function Sketch({ piece, room }: { piece: Piece; room: RoomLook | undefined }) {
  const name = !room ? "" : "shape" in piece ? `${room.table}-${piece.shape}` : piece.kind === "dance" ? `dance-${room.dance}` : piece.kind === "rows" ? `${room.chair}-rows` : piece.kind;
  const art = name ? smallPicture(name) : null;
  if (art) return <span aria-hidden="true" className="h-[50px] w-[75px] shrink-0 bg-no-repeat" style={art} />;
  const line = "border border-bronze/60 bg-lit/40";
  if ("shape" in piece) return <span aria-hidden="true" className="flex h-[50px] w-[75px] items-center justify-center"><span className={`${line} rounded-[2px] ${SKETCH[piece.shape]}`} /></span>;
  const k = THINGS[piece.kind], f = Math.min(46 / k.w, 34 / k.h);
  return <span aria-hidden="true" className="flex h-[50px] w-[75px] items-center justify-center"><span className={`${line} ${piece.kind === "entrance" ? "border-dashed" : ""} ${k.hug ? "rounded-full" : "rounded-[2px]"}`} style={{ width: k.w * f, height: k.h * f }} /></span>;
}

export function ThingsPanel({ room, phone, onAdd }: { room: RoomLook | undefined; phone: boolean; onAdd: (p: Piece) => void }) {
  const { t } = useT();
  const groups: { id: string; pieces: Piece[] }[] = [{ id: "tables", pieces: SHAPES.map((shape) => ({ shape })) }, ...THING_GROUPS.map((g) => ({ id: g.id, pieces: g.kinds.map((kind) => ({ kind })) }))];
  const one = (p: Piece) => {
    const id = "shape" in p ? `shape:${p.shape}` : `kind:${p.kind}`, name = t("shape" in p ? `se.shape.${p.shape}` : `se.obj.${p.kind}`);
    return (
      <button
        key={id} type="button" draggable={!phone} onDragStart={(e) => { e.dataTransfer.setData(PIECE, id); e.dataTransfer.effectAllowed = "copy"; }} onClick={() => onAdd(p)}
        aria-label={t("se.addPiece", { name })}
        className={`flex shrink-0 flex-col items-center gap-1 rounded-[3px] pb-1.5 pt-1 text-center transition hover:bg-tint/5 focus-visible:outline-2 focus-visible:outline-bronze cursor-pointer ${phone ? "w-[92px]" : "min-w-0"}`}
      >
        <Sketch piece={p} room={room} />
        <span className="w-full text-balance px-0.5 text-[12.5px] leading-tight">{name}</span>
      </button>
    );
  };
  if (phone) return (
    <div className="no-scrollbar flex items-start gap-1 overflow-x-auto px-3 pb-2 pt-1">
      {groups.map((g) => <React.Fragment key={g.id}>
        <span className="flex h-[72px] w-[84px] shrink-0 items-center justify-center text-balance border-l border-[var(--pl-line)] px-1 text-center font-accent text-[15px] italic leading-tight text-[var(--pl-ink-2)] first:border-0">{t(`se.group.${g.id}`)}</span>
        {g.pieces.map(one)}
      </React.Fragment>)}
    </div>
  );
  return (
    <div className="min-h-0 flex-1 overflow-y-auto px-3 pb-4">
      <p className="px-2 pb-1 pt-3 text-[13px] text-[var(--pl-ink-2)]">{t("se.things.hint")}</p>
      {groups.map((g) => (
        <div key={g.id} role="group" aria-label={t(`se.group.${g.id}`)}>
          <p className="px-2 pb-1 pt-3 font-display text-[20px] leading-none">{t(`se.group.${g.id}`)}</p>
          <div className="grid grid-cols-3 gap-0.5">{g.pieces.map(one)}</div>
        </div>
      ))}
    </div>
  );
}

/** which room it is: the plain plan, or one of the three, and then its parts mixed */
export function LookPanel({ room, phone, note, onRoom }: { room: RoomLook | undefined; phone: boolean; note: React.ReactNode; onRoom: (r: RoomLook | undefined) => void }) {
  const { t } = useT();
  const whole = room && LOOKS.find((l) => ROOM_PARTS.every((p) => room[p] === l));
  const card = (l: Look | null) => {
    const on = l ? whole === l : !room;
    return (
      <button key={l ?? "plain"} type="button" aria-pressed={on} onClick={() => onRoom(l ? wholeRoom(l) : undefined)}
        className={`shrink-0 overflow-hidden rounded-[3px] text-left transition cursor-pointer ${phone ? "w-[124px]" : ""} ${on ? "ring-2 ring-bronze" : "ring-1 ring-[var(--pl-line)] hover:ring-tint/30"}`}>
        {l ? <span aria-hidden="true" className={`block w-full bg-cover bg-center ${phone ? "h-[58px]" : "h-[76px]"}`} style={{ backgroundImage: `url(${viewPicture(l)})` }} />
          : <span aria-hidden="true" className={`block w-full ${phone ? "h-[58px]" : "h-[76px]"}`} style={{ backgroundImage: "radial-gradient(rgb(122 92 40 / .3) 1px, transparent 1.2px), var(--floor)", backgroundSize: "12px 12px, auto" }} />}
        <span className="block px-2.5 py-1.5 text-[13px] leading-tight">{t(l ? `se.look.${l}` : "se.look.plain")}</span>
      </button>
    );
  };
  const mix = room && ROOM_PARTS.map((p) => (
    <label key={p} className={`flex items-center justify-between gap-3 text-[13.5px] ${phone ? "shrink-0 flex-col !items-start !gap-1" : ""}`}>
      <span className="text-[var(--pl-ink-2)]">{t(`se.part.${p}`)}</span>
      <select className={`${selectCls} ${phone ? "w-[130px]" : "w-[150px]"}`} value={room[p]} onChange={(e) => onRoom({ ...room, [p]: e.target.value as Look })}>
        {LOOKS.map((l) => <option key={l} value={l}>{t(`se.look.${l}`)}</option>)}
      </select>
    </label>
  ));
  if (phone) return <div>{note}<div className="no-scrollbar flex items-start gap-2.5 overflow-x-auto px-4 pb-3 pt-2">{[null, ...LOOKS].map(card)}{mix}</div></div>;
  return (
    <div className="min-h-0 flex-1 overflow-y-auto px-5 pb-5 pt-4">
      {note}
      <div className="grid grid-cols-2 gap-2.5">{[null, ...LOOKS].map(card)}</div>
      {mix && <><p className="pb-3 pt-6 font-display text-[20px] leading-none">{t("se.mix")}</p><div className="space-y-2.5">{mix}</div></>}
    </div>
  );
}
