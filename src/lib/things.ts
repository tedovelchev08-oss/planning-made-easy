import type { FloorObject, FloorObjectKind } from "./data";
import type { RoomLook } from "./looks";

/**
 * How a thing grows when it is pulled: a floor to any size, a bar or a hedge in
 * lengths, chairs by the row, the rest only bigger or smaller.
 */
export type Way = "flat" | "long" | "rows" | "free";

export interface Thing {
  way: Way;
  /** in metres, as it comes */
  w: number;
  h: number;
  /** the lengths there are, in tenths of a metre */
  ns?: number[];
  /** how high it stands, for its shadow */
  tall: number;
  /** 0 lies on the floor under everything; 3 hangs over the rest */
  z?: 0 | 3;
  /** its frame is a circle */
  hug?: boolean;
  /** the picture its floor is cut from, and its border */
  pic?: string;
  edge?: string;
}

export const THINGS: Record<FloorObjectKind, Thing> = {
  dance: { way: "flat", w: 5, h: 5, tall: 0.05, z: 0 },
  stage: { way: "flat", w: 5, h: 3, tall: 0.4, z: 0, pic: "stage", edge: "#2b2019" },
  dj: { way: "free", w: 3.3, h: 1.32, tall: 1 },
  band: { way: "free", w: 3.03, h: 2.23, tall: 0.7 },
  piano: { way: "free", w: 1.42, h: 2.87, tall: 0.95 },
  speaker: { way: "free", w: 0.45, h: 0.43, tall: 1.4 },
  bar: { way: "long", ns: [24, 36, 48, 60], w: 3.6, h: 0.97, tall: 0.9 },
  buffet: { way: "long", ns: [22, 34, 46, 58], w: 3.4, h: 1.08, tall: 0.75 },
  sweets: { way: "free", w: 2.04, h: 0.93, tall: 0.8 },
  cake: { way: "free", w: 1.24, h: 1.29, tall: 0.9, hug: true },
  tower: { way: "free", w: 1.22, h: 1.17, tall: 0.9, hug: true },
  icecream: { way: "free", w: 2.02, h: 1.12, tall: 2 },
  rows: { way: "rows", w: 3.3, h: 3.8, tall: 0.5 },
  aisle: { way: "flat", w: 1.4, h: 6, tall: 0.01, z: 0, pic: "aisle" },
  arch: { way: "free", w: 3.42, h: 1.32, tall: 1.8, z: 3 },
  book: { way: "free", w: 1.35, h: 0.87, tall: 0.75 },
  gifts: { way: "free", w: 1.63, h: 0.94, tall: 0.8 },
  photo: { way: "free", w: 2.99, h: 3.01, tall: 1 },
  pedestal: { way: "free", w: 1.41, h: 1.42, tall: 1.1, hug: true },
  roses: { way: "long", ns: [12, 24, 36], w: 2.4, h: 0.8, tall: 0.5 },
  hedge: { way: "long", ns: [12, 24, 36, 48], w: 2.4, h: 0.62, tall: 0.8 },
  olive: { way: "free", w: 2.37, h: 2.42, tall: 1.7, z: 3, hug: true },
  topiary: { way: "free", w: 0.94, h: 0.94, tall: 0.9, hug: true },
  lanterns: { way: "free", w: 0.87, h: 0.74, tall: 0.4 },
  lounge: { way: "free", w: 4.04, h: 2.45, tall: 0.45 },
  pair: { way: "free", w: 2.57, h: 0.96, tall: 0.5 },
  bench: { way: "free", w: 1.73, h: 0.5, tall: 0.42 },
  rug: { way: "flat", w: 3, h: 2, tall: 0.02, z: 0, pic: "rug", edge: "#a2937c" },
  parasol: { way: "free", w: 3.02, h: 3.02, tall: 2.4, z: 3, hug: true },
  column: { way: "free", w: 0.75, h: 0.75, tall: 2.6 },
  high: { way: "free", w: 0.85, h: 0.86, tall: 1.05, hug: true },
  entrance: { way: "flat", w: 2.4, h: 0.9, tall: 0 },
};

/** as the panel offers them; the words are se.group.<name> and se.obj.<kind> */
export const THING_GROUPS: { id: string; kinds: FloorObjectKind[] }[] = [
  { id: "music", kinds: ["dance", "stage", "dj", "band", "piano", "speaker"] },
  { id: "food", kinds: ["bar", "buffet", "sweets", "cake", "tower", "icecream", "high"] },
  { id: "ceremony", kinds: ["rows", "aisle", "arch", "book", "gifts", "photo", "entrance"] },
  { id: "flowers", kinds: ["pedestal", "roses", "hedge", "olive", "topiary", "lanterns"] },
  { id: "comfort", kinds: ["lounge", "pair", "bench", "rug", "parasol", "column"] },
];

/** the white dance floor is round; the others are cut square */
export const roundDance = (o: Pick<FloorObject, "kind" | "look">, room: RoomLook | undefined): boolean =>
  o.kind === "dance" && !!room && (o.look ?? room.dance) === "lawn";
