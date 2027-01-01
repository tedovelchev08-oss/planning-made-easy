/** the rooms a seating plan can be drawn as; each has its own floor, tables, chairs and dance floor, and they can be mixed */
export type Look = "lawn" | "barn" | "hall";
export const LOOKS: Look[] = ["lawn", "barn", "hall"];
export type RoomPart = "floor" | "table" | "chair" | "dance";
export const ROOM_PARTS: RoomPart[] = ["floor", "table", "chair", "dance"];
export type RoomLook = Record<RoomPart, Look>;

export const wholeRoom = (look: Look): RoomLook => ({ floor: look, table: look, chair: look, dance: look });

/** a saved room, or nothing if it isn't one we know */
export function readRoom(v: unknown): RoomLook | undefined {
  const r = v as Partial<RoomLook> | null | undefined;
  return r && typeof r === "object" && ROOM_PARTS.every((p) => LOOKS.includes(r[p] as Look))
    ? { floor: r.floor!, table: r.table!, chair: r.chair!, dance: r.dance! } : undefined;
}
