import { useMemo } from "react";
import type { FloorObject, Guest, SeatTable } from "../../lib/data";
import { SEAT, objectIn, roomSize, tableReach, tableSize } from "../../lib/floor";
import { sitsAt } from "../../lib/seating";
import { useT } from "../../lib/i18n";
import { roomLayout } from "./SeatingParts";

/** a name on at most two lines, and a size at which the longer one fits */
function fit(name: string, width: number, size: number): { lines: string[]; size: number } {
  const words = name.trim().split(/\s+/);
  let lines = [words.join(" ")];
  if (lines[0].length * size * 0.52 > width && words.length > 1) {
    let best = Infinity;
    for (let i = 1; i < words.length; i++) {
      const two = [words.slice(0, i).join(" "), words.slice(i).join(" ")], long = Math.max(two[0].length, two[1].length);
      if (long < best) { best = long; lines = two; }
    }
  }
  const long = Math.max(...lines.map((l) => l.length), 1);
  return { lines, size: Math.min(size, width / (long * 0.52)) };
}

/**
 * The room from above, for paper: what the venue sets the tables out by.
 * The same places as on the screen, black on white, cut to what stands in it.
 */
export function RoomPlan({ tables, objects, guests }: { tables: SeatTable[]; objects: FloorObject[]; guests: Guest[] }) {
  const { t } = useT();
  const room = useMemo(() => roomSize(tables, objects), [tables, objects]);
  const placed = useMemo(() => roomLayout((sc) => tables.map((x) => {
    const r = tableReach(x);
    return { id: x.id, x: x.x, y: x.y, hw: r.hw * sc, hh: r.hh * sc, round: x.shape === "round" };
  }), room, 1, 0.8), [tables, room]);
  if (!tables.length) return null;

  const k = placed.scale;
  const at = tables.map((x) => {
    const p = placed.at.get(x.id) ?? x, z = tableSize(x), r = tableReach(x);
    return { table: x, x: (p.x / 100) * room.w, y: (p.y / 100) * room.h, w: z.w * k, h: z.h * k, hw: r.hw * k, hh: r.hh * k };
  });
  const things = objects.map((o) => {
    const s = objectIn(o, room);
    return { o, x: (o.x / 100) * room.w, y: (o.y / 100) * room.h, w: (s.w / 100) * room.w, h: (s.h / 100) * room.h };
  });
  const edge = (f: (b: { x: number; y: number; hw: number; hh: number }) => number, pick: (...n: number[]) => number) =>
    pick(...at.map(f), ...things.map((b) => f({ x: b.x, y: b.y, hw: b.w / 2, hh: b.h / 2 })));
  const left = edge((b) => b.x - b.hw, Math.min) - 14, right = edge((b) => b.x + b.hw, Math.max) + 14;
  const top = edge((b) => b.y - b.hh, Math.min) - 14, bottom = edge((b) => b.y + b.hh, Math.max) + 14;
  const w = right - left, h = bottom - top;
  // as large on paper in a big room as in a small one
  const text = Math.max(15, w * 0.0155);

  const label = (name: string, x: number, y: number, width: number, size: number, more?: string, italic = false) => {
    const f = fit(name, width, size), step = f.size * 1.08, rows = f.lines.length + (more ? 0.85 : 0);
    return (
      <text x={x} y={y - ((rows - 1) * step) / 2} textAnchor="middle" dominantBaseline="central" fontSize={f.size} fontStyle={italic ? "italic" : undefined}>
        {f.lines.map((l, i) => <tspan key={i} x={x} dy={i ? step : 0}>{l}</tspan>)}
        {more && <tspan x={x} dy={step * 0.95} fontSize={Math.min(f.size, size) * 0.8}>{more}</tspan>}
      </text>
    );
  };

  return (
    <svg className="sheet-plan" viewBox={`${left} ${top} ${w} ${h}`} role="img" aria-label={t("se.sheet.room")} fill="none" stroke="none">
      <rect x={left + 1} y={top + 1} width={w - 2} height={h - 2} stroke="#000" strokeWidth={2} />
      {things.map(({ o, x, y, w: ow, h: oh }) => (
        <g key={o.id}>
          <rect x={x - ow / 2} y={y - oh / 2} width={ow} height={oh} stroke="#555" strokeWidth={1.5} strokeDasharray="7 5" />
          <g fill="#000">{label(o.label || t(`se.obj.${o.kind}`), x, y, ow * 0.92, text, undefined, true)}</g>
        </g>
      ))}
      {at.map(({ table, x, y, w: tw, h: th }) => {
        const sweet = table.shape === "sweetheart", round = table.shape === "round", n = sweet ? 0 : table.capacity;
        const taken = guests.filter((g) => sitsAt(g, table.id)).length, r = SEAT * k * 0.3, first = Math.ceil(n / 2);
        const chair = (i: number) => {
          if (round) { const a = (i / n) * Math.PI * 2 - Math.PI / 2, d = tw / 2 + r * 1.9; return [x + Math.cos(a) * d, y + Math.sin(a) * d]; }
          const up = i < first, of = up ? first : n - first, j = up ? i : i - first;
          return [x - tw / 2 + ((j + 0.5) / of) * tw, y + (up ? -1 : 1) * (th / 2 + r * 1.9)];
        };
        return (
          <g key={table.id}>
            {Array.from({ length: n }, (_, i) => { const [cx, cy] = chair(i); return <circle key={i} cx={cx} cy={cy} r={r} stroke="#000" strokeWidth={1.4} />; })}
            {round ? <circle cx={x} cy={y} r={tw / 2} fill="#fff" stroke="#000" strokeWidth={2} /> : <rect x={x - tw / 2} y={y - th / 2} width={tw} height={th} rx={4} fill="#fff" stroke="#000" strokeWidth={2} />}
            <g fill="#000">{label(table.name, x, y, tw * (round ? 0.84 : 0.94), text, sweet ? undefined : `${taken}/${table.capacity}`)}</g>
          </g>
        );
      })}
    </svg>
  );
}
