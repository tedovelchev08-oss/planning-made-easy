/**
 * What the store holds (the plan's shape), the demo and empty plans, and the
 * offline copy kept in localStorage. The store itself is store.tsx.
 */
import { FREE_STUDIO } from "../../api/_lib/studioDesigns";
import type { DesignData } from "../../api/_lib/studioDesigns";
import {
  BudgetCategory, CustomTemplate, Guest, MEALS, Plan, RegistryItem, RsvpEntry, SeatTable, Task, Vendor, Wedding, FloorObject,
  seedBudget, seedGuests, seedRegistry, seedRsvpLog, seedTables, seedTasks, seedVendors, seedWedding, seedVenueObjects,
} from "./data";
import { isSupabaseConfigured } from "./supabase";
import { localPhoto } from "./images";
import type { EntityKey } from "./api";

export interface InvitationConfig {
  templateId: string;
  names: string;
  line1: string;
  line2: string;
  venueLine: string;
  rsvp: boolean;
  meal: boolean;
  notes: boolean;
  photo: string | null;
  colors: { bg: string; ink: string; accent: string } | null;
  fontSerif: boolean | null;
  motion: { petals: "off" | "gentle" | "lush"; shimmer: boolean; type: boolean };
  /** uploadUrl: the song's public address in storage (media/<wedding>/music/…), saved as invitation_config.music_url */
  music: { track: "serene" | "golden" | "dance" | "upload"; uploadName: string | null; uploadUrl: string | null };
  /** open to guests. New invitations start closed: guests see "not open yet" until the couple shares it */
  live: boolean;
  /** what the owner's own designs show (dress code, schedule, FAQ...): invitation_config.design_data (0020) */
  designData?: DesignData;
}

export interface Db {
  wedding: Wedding;
  guests: Guest[];
  budget: BudgetCategory[];
  tasks: Task[];
  vendors: Vendor[];
  tables: SeatTable[];
  venueObjects: FloorObject[];
  registry: RegistryItem[];
  plan: Plan;
  invitation: InvitationConfig;
  customTemplates: CustomTemplate[];
  rsvpLog: RsvpEntry[];
}

export interface Toast {
  id: number;
  title: string;
  desc?: string;
  tone: "success" | "info" | "warn";
  action?: { label: string; run: () => void };
}

export interface User { name: string; email: string }

export type SyncStatus = "demo" | "booting" | "saved" | "saving" | "offline" | "error";
export interface SyncState {
  status: SyncStatus;
  lastSaved: number | null;
  pending: number;
  /** false when unsaved edits exist only in memory (storage full or blocked) */
  durable?: boolean;
  /** a change the server keeps rejecting — shown until it saves or is undone */
  problem?: string | null;
}

export type Mode = "demo" | "cloud";

/* ------------------------------ seeds & factories ------------------------------ */

/** The fully-populated workspace. Demo mode ONLY — real accounts start empty. */
export const seedDb: Db = {
  wedding: seedWedding,
  guests: seedGuests,
  budget: seedBudget,
  tasks: seedTasks,
  vendors: seedVendors,
  tables: seedTables,
  venueObjects: seedVenueObjects,
  registry: seedRegistry,
  plan: "celebration",
  invitation: {
    templateId: "studio:art-deco",
    names: "Maya & Theo",
    designData: {
      dressCode: "Black tie", dressCodeNote: "Something you can dance in",
      story1: "We met at a jazz bar on a night we had both nearly stayed home.",
      story2: "Seven years later we still argue about who spoke first. Come and hear both sides.",
      schedule: [
        { time: "16:30", icon: "fa-ring", title: "The ceremony", venue: "The palm court" },
        { time: "17:30", icon: "fa-champagne-glasses", title: "Cocktails", venue: "The terrace, over the river" },
        { time: "19:00", icon: "fa-utensils", title: "Dinner", venue: "The glass hall" },
        { time: "21:00", icon: "fa-music", title: "The band", venue: "Until late" },
      ],
      menu: [...MEALS],
      faq: [{ question: "Where can we stay?", answer: "There are hotels on every side of Hudson Yards; most are ten minutes on foot." }],
    },
    line1: "Together with their families",
    line2: "request the pleasure of your company",
    venueLine: "The Glasshouse · Hudson Yards, New York",
    rsvp: true,
    meal: true,
    notes: true,
    photo: null,
    colors: null,
    fontSerif: null,
    motion: { petals: "gentle", shimmer: true, type: true },
    music: { track: "serene", uploadName: null, uploadUrl: null },
    live: true,
  },
  customTemplates: [],
  rsvpLog: seedRsvpLog,
};

const defaultInvitation = (names: string, venue: string): InvitationConfig => ({
  templateId: FREE_STUDIO, names,
  line1: "Together with their families", line2: "request the pleasure of your company",
  venueLine: venue, rsvp: true, meal: true, notes: true,
  photo: null, colors: null, fontSerif: null,
  motion: { petals: "gentle", shimmer: true, type: true },
  music: { track: "serene", uploadName: null, uploadUrl: null },
  live: false,
});

export const emptyDb = (wedding: Wedding): Db => ({
  wedding,
  guests: [], budget: [], tasks: [], vendors: [], tables: [], venueObjects: [], registry: [],
  plan: "essential",
  invitation: defaultInvitation(wedding.names, [wedding.venue, wedding.location].filter(Boolean).join(" · ")),
  customTemplates: [],
  rsvpLog: [],
});

export const placeholderDb = (): Db =>
  emptyDb({
    names: "", partnerA: "", partnerB: "",
    date: new Date(Date.now() + 365 * 864e5).toISOString(),
    venue: "", location: "", timezone: "UTC",
    locale: typeof navigator !== "undefined" && navigator.language ? navigator.language : "en-US",
    currency: "USD", slug: "",
  });

/* ------------------------------ boot mode ------------------------------ */

/**
 * demo  → the seeded workspace, purely in-memory (?demo=1, the /demo route,
 *         or simply no Supabase env configured)
 * cloud → Supabase is the source of truth; localStorage is an offline cache
 */
export function bootMode(): Mode {
  if (typeof window !== "undefined") {
    if (window.location.search.includes("demo=1")) return "demo";
    if (window.location.pathname.startsWith("/demo")) return "demo";
  }
  return isSupabaseConfigured ? "cloud" : "demo";
}

/** Realtime table → the entity the store tracks versions under */
export const LIVE_ENTITY: Record<string, EntityKey> = {
  weddings: "wedding", guests: "guests", tables: "tables", venue_objects: "venueObjects",
  budget_categories: "budget", tasks: "tasks", vendors: "vendors", registry_items: "registry",
  custom_templates: "customTemplates", invitation_config: "invitation",
};

/** whether this planner holds that row (for deletes, which arrive for every wedding) */
export function hasRow(db: Db, entity: EntityKey, id: string): boolean {
  const rows: Record<string, { id: string }[] | undefined> = {
    guests: db.guests, tables: db.tables, venueObjects: db.venueObjects, budget: db.budget, tasks: db.tasks,
    vendors: db.vendors, registry: db.registry, customTemplates: db.customTemplates,
  };
  return entity in rows ? (rows[entity] ?? []).some((r) => r.id === id) : true;
}

const cacheKey = (uid: string) => `luma.cache.${uid}`;

export function readCache(uid: string): Db | null {
  try {
    const raw = localStorage.getItem(cacheKey(uid));
    if (!raw) return null;
    const parsed = JSON.parse(raw) as Db;
    if (!parsed || !parsed.wedding || !Array.isArray(parsed.guests)) return null;
    // A cache written before a collection existed comes back without it.
    // Backfill rather than reject, so a returning couple keeps their offline
    // copy instead of it being silently dropped.
    return {
      ...parsed,
      venueObjects: parsed.venueObjects ?? [],
      // photos chosen before they were self-hosted still hold the old address
      invitation: { ...parsed.invitation, photo: localPhoto(parsed.invitation?.photo ?? null) },
    };
  } catch { return null; }
}

export function writeCache(uid: string, db: Db) {
  try { localStorage.setItem(cacheKey(uid), JSON.stringify(db)); } catch { /* full — Supabase still has it */ }
}

export function clearCache(uid: string) {
  try { localStorage.removeItem(cacheKey(uid)); } catch { /* nothing to clear */ }
}

/** Put removed rows back where they stood, leaving every change made since alone. */
export function putBack<T extends { id: string }>(now: T[], before: T[], ids: Set<string>): T[] {
  const out = [...now];
  before.forEach((row, i) => {
    if (!ids.has(row.id) || out.some((x) => x.id === row.id)) return;
    let at = 0;
    for (let k = i - 1; k >= 0 && !at; k--) at = out.findIndex((x) => x.id === before[k].id) + 1;
    out.splice(at, 0, row);
  });
  return out;
}
