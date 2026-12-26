import { STUDIO_DESIGNS, designPath, toInvitationData, type StudioDesign } from "../../api/_lib/studioDesigns";

/** the designs on the home page's wall, in the order they hang: every one on offer */
const ORDER = [
  "celestial", "red-thread", "palm-springs", "amalfi", "tide", "all-in", "riviera",
  "mirror-palace", "art-deco", "liquid-gold", "palm-shadow", "map", "cinema", "inscription",
];
const place = (d: StudioDesign) => { const i = ORDER.indexOf(d.id); return i < 0 ? ORDER.length : i; };
/** designs whose opening waits on a closed cover for a tap: shown from that cover, not skipped past it */
export const OPENS_ON_TAP = new Set(["orange-grove", "in-bloom"]);

export const GALLERY: StudioDesign[] = STUDIO_DESIGNS.filter((d) => !d.retired).sort((a, b) => place(a) - place(b));

export const SAMPLE_NAMES = ["Ana", "Boris"] as const;

/** a design filled in for a sample wedding, with the visitor's own names once they type them */
export function sampleInvitation(design: StudioDesign, a = "", b = "", locale = "en-GB") {
  const partnerA = a.trim() || SAMPLE_NAMES[0];
  const partnerB = b.trim() || SAMPLE_NAMES[1];
  return toInvitationData({
    slug: "sample", names: `${partnerA} & ${partnerB}`, partnerA, partnerB,
    date: "2027-06-12T14:00:00Z", venue: "Villa Lago", location: "Via Regina 40, Lenno, Lake Como",
    timezone: "Europe/Rome", locale, plan: "luxe",
    invitation: { template_id: `studio:${design.id}`, collect_rsvp: true, design_data: {} },
  }, design);
}

/** hands the sample to the design's own page, on this device only; returns the page's address */
export function prepareSample(design: StudioDesign, a?: string, b?: string, locale?: string): string {
  try {
    localStorage.setItem("luma.designPreview", JSON.stringify({ design: design.id, invitation: sampleInvitation(design, a, b, locale) }));
  } catch { /* storage blocked: the page shows its own notice */ }
  return `${designPath(design)}?preview=1`;
}
