/** the wall's buttons, and which one a studio design hangs under (names are inv.mood.<mood>) */
export const MOODS = ["sky", "sea", "flower", "night", "gold"] as const;
export type Mood = (typeof MOODS)[number];

const HANGS: Record<Mood, string[]> = {
  sky: ["starlight", "sunrise", "paradise", "celestial"],
  sea: ["aegean", "tide", "undersea", "shore-dinner", "riviera", "amalfi", "map"],
  flower: ["passage", "wildflower", "rosewater", "in-bloom", "orange-grove"],
  night: ["palm-springs", "jackpot", "all-in", "cinema"],
  gold: ["art-deco", "mirror-palace", "liquid-gold", "inscription", "red-thread", "palm-shadow"],
};
export const moodOf = (id: string): Mood | undefined => MOODS.find((m) => HANGS[m].includes(id));

/** the order on the wall: neighbours differ in colour, the biggest worlds first */
export const WALL_ORDER = [
  "aegean", "starlight", "passage", "wildflower", "rosewater", "celestial", "sunrise", "jackpot", "tide", "palm-springs", "undersea", "paradise",
  "amalfi", "shore-dinner", "riviera", "art-deco", "cinema", "red-thread", "all-in", "in-bloom", "orange-grove", "mirror-palace", "inscription", "liquid-gold", "map", "palm-shadow",
];
