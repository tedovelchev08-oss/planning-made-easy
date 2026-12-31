import { STUDIO_DESIGNS, designPath, toInvitationData, type DesignData, type StudioDesign } from "../../api/_lib/studioDesigns";
import { translate } from "./i18n";

/** the designs on the home page's wall, in the order they hang: every one on offer */
const ORDER = [
  "celestial", "shore-dinner", "undersea", "red-thread", "palm-springs", "amalfi", "tide", "all-in", "riviera",
  "mirror-palace", "art-deco", "liquid-gold", "palm-shadow", "map", "cinema", "inscription",
];
const place = (d: StudioDesign) => { const i = ORDER.indexOf(d.id); return i < 0 ? ORDER.length : i; };
/** designs whose opening waits on a closed cover for a tap: shown from that cover, not skipped past it */
export const OPENS_ON_TAP = new Set(["orange-grove", "in-bloom"]);

export const GALLERY: StudioDesign[] = STUDIO_DESIGNS.filter((d) => !d.retired).sort((a, b) => place(a) - place(b));

export const SAMPLE_NAMES = ["Ana", "Boris"] as const;

/**
 * The sample couple's whole wedding, in the visitor's language: a story, a
 * day, questions, somewhere to stay. An empty sample made every design look
 * unfinished. No photos: designs show what a couple sees before adding theirs.
 * The story never says who is who, since visitors type names of their own.
 */
function sampleDetails(t: (key: string) => string): DesignData {
  const moment = (n: number, time: string, icon: string) => ({ time, icon, title: t(`sw.s${n}`), venue: t(`sw.s${n}.at`) });
  return {
    dressCode: t("sw.dress"), dressCodeNote: t("sw.dressNote"),
    rsvpDeadline: "2027-05-01",
    story1: t("sw.story1"), story2: t("sw.story2"),
    schedule: [
      moment(1, "16:00", "fa-ring"), moment(2, "17:00", "fa-champagne-glasses"), moment(3, "19:30", "fa-utensils"),
      moment(4, "21:30", "fa-music"), moment(5, "23:30", "fa-moon"),
    ],
    faq: [1, 2].map((n) => ({ question: t(`sw.q${n}`), answer: t(`sw.a${n}`) })),
    goodToKnow: {
      stays: [{ name: t("sw.stay"), note: t("sw.stay.note") }],
      travel: t("sw.travel"), children: t("sw.children"), gifts: t("sw.gifts"),
    },
    // each design takes the lines it has a place for
    texts: {
      storyHeadline: t("sw.headline"), dateCaptionText: t("sw.dayLine"),
      heroCity: "Lake Como", heroPlace: "Villa Lago, Lenno", celebrationAddress: t("sw.s3.at"),
    },
  };
}

/** a design filled in for a sample wedding, with the visitor's own names once they type them */
export function sampleInvitation(design: StudioDesign, a = "", b = "", locale = "en-GB") {
  const partnerA = a.trim() || SAMPLE_NAMES[0];
  const partnerB = b.trim() || SAMPLE_NAMES[1];
  const t = (key: string) => translate(locale, key);
  return toInvitationData({
    slug: "sample", names: `${partnerA} & ${partnerB}`, partnerA, partnerB,
    date: "2027-06-12T14:00:00Z", venue: "Villa Lago", location: "Via Regina 40, Lenno, Lake Como",
    timezone: "Europe/Rome", locale, plan: "luxe",
    invitation: { template_id: `studio:${design.id}`, collect_rsvp: true, design_data: sampleDetails(t) },
    registry: [{ name: t("sw.gift1") }, { name: t("sw.gift2") }],
  }, design);
}

/** hands the sample to the design's own page, on this device only; returns the page's address */
export function prepareSample(design: StudioDesign, a?: string, b?: string, locale?: string): string {
  try {
    localStorage.setItem("luma.designPreview", JSON.stringify({ design: design.id, invitation: sampleInvitation(design, a, b, locale) }));
  } catch { /* storage blocked: the page shows its own notice */ }
  return `${designPath(design)}?preview=1`;
}
