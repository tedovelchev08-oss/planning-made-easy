/**
 * The owner's own invitation designs ("studio designs", Block 18), and how a
 * couple's Twofold wedding becomes the `invitationData` those designs read.
 *
 * Each design is a static page under public/designs/<id>/ running the
 * shared wedding-core engine. It asks /api/invitation for its data, which
 * returns toInvitationData(...) below, so the mapping lives in one place for
 * guests and for the couple's preview in the planner.
 *
 * Files starting with "_" under api/ are not routes.
 */

import { goodToKnowOf, menuOf, questionsOf, type GoodToKnow, type GuestQuestions } from "./guestDetails";

/** "essential" is the free plan: one design is on it (FREE_STUDIO) */
export type StudioPlan = "essential" | "celebration" | "luxe";

export interface StudioDesign {
  /** stored as invitation_config.template_id = "studio:<id>" */
  id: string;
  name: string;
  /** the plan a wedding needs for guests to see this design */
  plan: StudioPlan;
  /** no longer offered; a couple who already chose it keeps it, and so do their guests */
  retired?: boolean;
  /** one line for the planner's gallery */
  blurb: string;
  /** colours for the photo placeholder, matching the design */
  placeholder: { from: string; to: string; ink: string };
  /** the planner's card: a starfield, or a fine double frame */
  motif: "stars" | "frame";
  /** the design's own music; the shared STUDIO_TRACKS when absent, none when empty (no player) */
  tracks?: readonly StudioTrack[];
  /** until the couple adds a photo: their initials, or the design's own drawn plate */
  heroPlaceholder?: "initials" | "design";
  /** where the couple's main photo goes (default heroPhoto); a design whose hero is its own material puts it elsewhere */
  mainPhotoKey?: string;
  /** what this design shows beyond the shared details */
  extras?: {
    /** photos besides the main one (invitation_config.photo), by invitationData key */
    photos: { key: string; label: string; hint?: string }[];
    /** how many gallery photos, with captions (0: none) */
    gallery: number;
    /** wording only this design has; `fallback` is shown when left empty, otherwise it's hidden */
    texts: { key: string; label: string; max: number; placeholder: string; multiline?: boolean; fallback?: string }[];
    /** each moment of the day may carry the couple's own photo */
    schedulePhotos?: boolean;
    /** a pick from the design's own options (e.g. a backdrop); the first is the default */
    choices?: { key: string; label: string; options: { value: string; label: string }[] }[];
  };
}

export interface StudioTrack { id: string; name: string; composer: string }

export const STUDIO_DESIGNS: StudioDesign[] = [
  { id: "celestial", name: "Celestial", plan: "luxe", blurb: "The real sky above your venue on your wedding night: the stars, the moon, and the evening marked as the sky turns", motif: "stars", placeholder: { from: "#0B1026", to: "#1E2650", ink: "#E8C87E" } },
  {
    id: "mirror-palace", name: "Mirror Palace", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "Gilt, candlelight and mirrors, opening like palace doors",
    placeholder: { from: "#0A0A0A", to: "#1D1B1F", ink: "#C6B89C" },
    tracks: [
      { id: "aria", name: "Aria, Goldberg Variations", composer: "Bach" },
      { id: "prelude-ebm", name: "Prelude in E-flat minor", composer: "Bach" },
      { id: "prelude-csm", name: "Prelude in C-sharp minor", composer: "Bach" },
    ],
    extras: {
      photos: [
        { key: "storyPhotoOne", label: "A portrait of one of you", hint: "The two portraits slide together as guests scroll" },
        { key: "storyPhotoTwo", label: "A portrait of the other" },
        { key: "storyPhotoTogether", label: "The two of you", hint: "Appears as the portraits meet" },
        { key: "ceremonyPhoto", label: "The ceremony venue" },
        { key: "celebrationPhoto", label: "The celebration" },
      ],
      gallery: 5,
      texts: [
        { key: "heroCity", label: "City", max: 40, placeholder: "Florence" },
        { key: "heroQuote", label: "Opening lines", max: 120, multiline: true, placeholder: "Two lives. One reflection." },
        { key: "dateCaptionText", label: "A line about the day", max: 300, multiline: true, placeholder: "One afternoon in late August, we ask you to stand beside us…" },
        { key: "celebrationPlace", label: "The celebration", max: 60, placeholder: "Dinner · Music · Dancing", fallback: "Dinner · Music · Dancing" },
        { key: "celebrationAddress", label: "Where it is", max: 120, placeholder: "The Orangery, Villa Cora" },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
        { key: "closingMsg", label: "Closing words", max: 40, placeholder: "Until We Meet", fallback: "Until We Meet" },
      ],
    },
  },
  {
    id: "red-thread", name: "The Red Thread", plan: "essential", motif: "frame",
    blurb: "A red thread draws itself down the page and ties the two of you together",
    placeholder: { from: "#F6EFE1", to: "#E3D7BF", ink: "#9E2B3A" },
    tracks: [
      { id: "gnossienne", name: "Gnossienne No. 1", composer: "Satie" },
      { id: "clairdelune", name: "Clair de lune", composer: "Debussy" },
    ],
    extras: {
      photos: [],
      gallery: 4,
      texts: [
        { key: "heroPlace", label: "Where, in a few words", max: 60, placeholder: "Villa Serrano, Lake Como" },
        { key: "heroQuote", label: "Opening lines", max: 200, multiline: true, placeholder: "An old story says a red thread ties those who are meant to meet…", fallback: "An old story says a red thread ties those who are meant to meet. It may stretch. It may tangle. It never breaks." },
      ],
    },
  },
  {
    id: "riviera", name: "Riviera", plan: "luxe", motif: "frame",
    blurb: "A hand-made case opens on the deck of a boat, your names on the travel poster in its lid; then clear blue water, a lifebuoy with your date, a launch that sails your guests from hour to hour, and a leather label tied on for each guest who says yes",
    placeholder: { from: "#7FB4CC", to: "#C4703F", ink: "#FFF3DA" },
    tracks: [
      { id: "gnossienne", name: "Gnossienne No. 1", composer: "Satie" },
      { id: "clairdelune", name: "Clair de lune", composer: "Debussy" },
    ],
    extras: {
      photos: [],
      gallery: 4,
      texts: [
        { key: "heroPlace", label: "Where, in a few words (on the postmark)", max: 60, placeholder: "Portovenere, Liguria" },
        { key: "postcardGreeting", label: "The postcard's first line", max: 30, placeholder: "Dear you,", fallback: "Dear you," },
        { key: "postcardNote", label: "Your note on the back of the postcard", max: 220, multiline: true, placeholder: "We're getting married on Saturday the twelfth of June, at Villa Lago. Come and celebrate with us by the sea. (written from your date and venue if left empty)" },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "all-in", name: "All In", plan: "luxe", motif: "frame",
    blurb: "Your invitation is dealt: the two of you as Queen and King, your photo on the Ace",
    placeholder: { from: "#C0303A", to: "#8E2230", ink: "#F4ECDC" },
    tracks: [
      { id: "gnossienne", name: "Gnossienne No. 1", composer: "Satie" },
      { id: "clairdelune", name: "Clair de lune", composer: "Debussy" },
    ],
    extras: {
      photos: [],
      gallery: 4,
      texts: [
        { key: "heroPlace", label: "Where, in a few words", max: 60, placeholder: "Villa Aurelia, Rome" },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "glasshouse", name: "The Glasshouse", plan: "celebration", retired: true, motif: "frame", heroPlaceholder: "design", mainPhotoKey: "storyPhoto",
    blurb: "A morning under glass: palms, ferns and warm light, with your names over the canopy",
    placeholder: { from: "#DFE7E0", to: "#B9C9BD", ink: "#2E4A3A" },
    tracks: [
      { id: "gnossienne", name: "Gnossienne No. 1", composer: "Satie" },
      { id: "clairdelune", name: "Clair de lune", composer: "Debussy" },
    ],
    extras: {
      photos: [],
      gallery: 4,
      choices: [{
        key: "backdrop", label: "The glasshouse",
        options: [
          { value: "assets/backdrops/backdrop-3.jpg", label: "Palm canopy" },
          { value: "assets/backdrops/backdrop-1.jpg", label: "Misted panes" },
          { value: "assets/backdrops/backdrop-2.jpg", label: "Deep planting" },
        ],
      }],
      texts: [
        { key: "storyTitle", label: "Story heading", max: 80, placeholder: "It started with a plant neither of us could keep alive.", fallback: "How it began." },
        { key: "heroQuote", label: "Opening lines", max: 200, multiline: true, placeholder: "A glasshouse is where things are kept growing out of season…", fallback: "A glasshouse is where things are kept growing out of season. Come and stand in ours for an evening." },
        { key: "glassLine", label: "The big line under glass", max: 40, placeholder: "Your names (e.g. Warm in December)" },
        { key: "glassNote", label: "A small line under it", max: 40, placeholder: "Still growing" },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "liquid-gold", name: "Liquid Gold", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "Molten gold on black: your names cast like a ring, the story rising line by line",
    placeholder: { from: "#0B0907", to: "#2A2116", ink: "#D4AF6A" },
    tracks: [
      { id: "gnossienne", name: "Gnossienne No. 1", composer: "Satie" },
      { id: "clairdelune", name: "Clair de lune", composer: "Debussy" },
      { id: "pavane", name: "Pavane", composer: "Ravel" },
    ],
    extras: {
      photos: [],
      gallery: 5,
      texts: [
        { key: "heroQuote", label: "Opening line", max: 80, placeholder: "Two lives. One promise." },
        { key: "storyStatements", label: "The rising lines, one per line", max: 200, multiline: true, placeholder: "Left empty, this part isn't shown" },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "cinema", name: "The Picture House", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "Your wedding as a film: velvet curtains, a three-act story and a ticket to tear",
    placeholder: { from: "#120E0B", to: "#2A2018", ink: "#C99B4C" },
    tracks: [
      { id: "gnossienne", name: "Gnossienne No. 1", composer: "Satie" },
      { id: "clairdelune", name: "Clair de lune", composer: "Debussy" },
      { id: "pavane", name: "Pavane", composer: "Ravel" },
    ],
    extras: {
      photos: [
        { key: "storyPhotoOne", label: "A portrait of one of you", hint: "\"Starring\" in Act I" },
        { key: "storyPhotoTwo", label: "A portrait of the other" },
        { key: "storyPhotoTogether", label: "The two of you" },
      ],
      gallery: 6,
      texts: [
        { key: "heroEyebrow", label: "The opening slate", max: 60, placeholder: "Scene 01 — Ext. Lake Como — Dusk", fallback: "Scene 01 — The Wedding" },
      ],
    },
  },
  {
    id: "map", name: "The Crossing", plan: "celebration", motif: "frame", heroPlaceholder: "design",
    blurb: "A captain's desk by lamplight: your names written across the sea chart, your day as a passage, and replies sealed with wax",
    placeholder: { from: "#DFE9E6", to: "#C7DCD6", ink: "#14304F" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 5,
      schedulePhotos: true,
      texts: [
        { key: "fromPlace", label: "From (on the chart)", max: 40, placeholder: "Where you start, e.g. your town" },
        { key: "toPlace", label: "To (on the chart)", max: 40, placeholder: "Where you arrive, e.g. the venue" },
        { key: "chartTitle", label: "Above your names", max: 40, placeholder: "The outer islands" },
        { key: "storyHeadline", label: "Story headline", max: 80, placeholder: "They met queuing for the wrong boat." },
        { key: "scheduleHeading", label: "Schedule heading", max: 80, placeholder: "The day, as a passage.", fallback: "The day, as a passage." },
        { key: "scheduleLede", label: "A line under it", max: 200, multiline: true, placeholder: "Everything before dinner is walkable." },
        { key: "galleryHeading", label: "Photographs heading", max: 80, placeholder: "A few of ours.", fallback: "A few of ours." },
      ],
    },
  },
  {
    id: "inscription", name: "The Inscription", plan: "celebration", motif: "frame", heroPlaceholder: "design",
    blurb: "Your names cut in red into white marble, and each guest's name cut beside yours when they reply",
    placeholder: { from: "#E6E6E1", to: "#CFCFC8", ink: "#9E3B2C" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "inscriptionAbove", label: "The line above your names", max: 40, placeholder: "They are to be married", fallback: "They are to be married" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "She was cataloguing the wrong villa." },
        { key: "scheduleHeading", label: "Schedule heading", max: 60, placeholder: "From half past four (worked out from your first moment)" },
        { key: "galleryHeading", label: "Photographs heading", max: 60, placeholder: "Before any of it was arranged", fallback: "Before any of it was arranged" },
      ],
    },
  },
  {
    id: "orange-grove", name: "Orange Grove", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "A leather-bound garden book from 1714: it opens, its engraving colours itself in, and your day turns page by page",
    placeholder: { from: "#3B261B", to: "#1D120C", ink: "#E3C787" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 0,
      texts: [
        { key: "request", label: "The line under your names", max: 90, placeholder: "who request the pleasure of your company, together with their families,", fallback: "who request the pleasure of your company, together with their families," },
        { key: "follow", label: "The line under the place", max: 60, placeholder: "dinner and dancing to follow.", fallback: "dinner and dancing to follow." },
      ],
    },
  },
  {
    id: "in-bloom", name: "In Bloom", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "Redouté's peonies of 1827, sent as he sold them: loose plates in a printed pink wrapper with your names on it, each one colouring itself in as it is reached",
    placeholder: { from: "#E6C6BC", to: "#F6EEDC", ink: "#A8434F" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 0,
      texts: [
        { key: "request", label: "The line under your names", max: 90, placeholder: "who request the pleasure of your company, together with their families,", fallback: "who request the pleasure of your company, together with their families," },
        { key: "follow", label: "The line under the place", max: 60, placeholder: "dinner and dancing to follow.", fallback: "dinner and dancing to follow." },
      ],
    },
  },
  {
    id: "plaster", name: "Plaster", plan: "celebration", retired: true, motif: "frame", heroPlaceholder: "design",
    blurb: "A sealed envelope on a sunlit terracotta wall: the wax breaks, the flap lifts and your card rises out",
    placeholder: { from: "#E7B79F", to: "#C4826F", ink: "#B8296B" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "storyHeadline", label: "Story headline", max: 120, placeholder: "A wrong turn, and a flat tyre outside somebody else's olive grove." },
        { key: "scheduleHeading", label: "Schedule heading", max: 60, placeholder: "Saturday, from five o'clock (worked out from your first moment)" },
        { key: "galleryHeading", label: "Photographs heading", max: 60, placeholder: "Before any of this was arranged", fallback: "Before any of this was arranged" },
      ],
    },
  },
  {
    id: "tide", name: "The Tide", plan: "celebration", motif: "frame", heroPlaceholder: "design",
    blurb: "A wave runs up the beach at sunset and draws back, and there are your names, written in the sand; your guests write theirs at the water’s edge",
    placeholder: { from: "#D9B8AE", to: "#8A5F49", ink: "#2A120A" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "cardAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "cardLine", label: "A line at the foot of the card", max: 90, placeholder: "We met on a beach in the wrong season, and never really left." },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "It started on a beach in the wrong season." },
        { key: "scheduleHeading", label: "Schedule heading", max: 60, placeholder: "From five o'clock, as the tide comes in (worked out from your first moment)" },
        { key: "galleryHeading", label: "Photographs heading", max: 60, placeholder: "A few of ours", fallback: "A few of ours" },
        { key: "closingLine", label: "The last line, under your names in the sand", max: 60, placeholder: "We can't wait to celebrate with you", fallback: "We can't wait to celebrate with you" },
      ],
    },
  },
  {
    id: "undersea", name: "Under the Surface", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "The water closes over the lens and there are your names, written in light; a shoal of fish swims into the shape of your day, a manta crosses the hours as the blue grows deep, and shells on the sea bed open on a pearl for every guest who says yes",
    placeholder: { from: "#5AA5B2", to: "#063247", ink: "#F4FFFD" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "cardAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "It started on a beach in the wrong season." },
        { key: "closingLine", label: "The last line, back above the water", max: 60, placeholder: "Come up for air. We’ll be there.", fallback: "Come up for air. We’ll be there." },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "shore-dinner", name: "Dinner on the Shore", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "A long table by the sea at dusk: the candles catch one after another and there are your names, sewn into the linen; the day is a menu on a plate, a candle burns down through the hours, and every guest who takes a seat lights a candle",
    placeholder: { from: "#C46E7C", to: "#1B1C36", ink: "#FFF2E0" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "cardAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "It started on a beach in the wrong season." },
        { key: "closingLine", label: "The last line, over the late table", max: 60, placeholder: "Come hungry. Stay late.", fallback: "Come hungry. Stay late." },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "starlight", name: "Starlight", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "Marble steps climb through the night to a golden gate; it opens, the light runs down the steps and your names shine above it, every hour is a step whose lantern catches as you reach it, and guests reply by lighting a star",
    placeholder: { from: "#0C1536", to: "#C98A3C", ink: "#FFE3A6" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "cardAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "It began under a sky like this one." },
        { key: "closingLine", label: "The last line, at the open gate", max: 60, placeholder: "The gate is open. Come in.", fallback: "The gate is open. Come in." },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "sunrise", name: "Sunrise", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "The sun comes up behind a golden gate and white doves fly out over your names; the sky goes through your whole day, from first light to the stars, and guests reply by letting a dove fly",
    placeholder: { from: "#A32140", to: "#F08A2A", ink: "#FFF6E8" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "cardAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "It dawned on both of us at once." },
        { key: "closingLine", label: "The last line, at the open gate", max: 60, placeholder: "Come and stand in the light with us.", fallback: "Come and stand in the light with us." },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "paradise", name: "Paradise", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "Roses grow up the steps and over a golden gate as it opens under your names; there is a rose for every hour that opens as you come to it, and guests reply by touching a bud into bloom",
    placeholder: { from: "#8D4A9C", to: "#E0686C", ink: "#FFF4F2" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "cardAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "It started with one rose." },
        { key: "closingLine", label: "The last line, at the open gate", max: 60, placeholder: "Come in. Everything is in bloom.", fallback: "Come in. Everything is in bloom." },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "passage", name: "Passage", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "A rowing boat slips under a curtain of wisteria, and every scroll takes it further down the tunnel, from noon to sunset and out on to the lake; a lantern lights for every hour, and guests reply by taking an oar",
    placeholder: { from: "#6A4BB0", to: "#E07A9A", ink: "#FBF6FF" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "cardAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "It started on the water." },
        { key: "closingLine", label: "The last line, out on the lake", max: 60, placeholder: "Out into the evening, together.", fallback: "Out into the evening, together." },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "wildflower", name: "Wildflower", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "Up out of the grass into a meadow at noon: every hour of your day is a field of its own, from red poppies to daisies under the stars, your story is pressed on paper, and guests reply by picking a flower into a jar",
    placeholder: { from: "#1F6FD0", to: "#E8477E", ink: "#FFFFFF" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "cardAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "It grew like a wildflower." },
        { key: "closingLine", label: "The last line", max: 60, placeholder: "See you among the flowers.", fallback: "See you among the flowers." },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "rosewater", name: "Rosewater", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "A rosebud as big as a house, alone on a lake under the stars: it lights up, and as guests scroll it opens while the night turns to dawn and then to a blue morning, your hours shine in the sky and in the water, and guests reply by pulling a petal",
    placeholder: { from: "#1B1450", to: "#D31F3C", ink: "#FFFFFF" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "cardAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "It opened slowly." },
        { key: "closingLine", label: "The last line", max: 60, placeholder: "Until then, with love.", fallback: "Until then, with love." },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "aegean", name: "Aegean", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "A bell rings over a white village by the sea: guests walk down through its houses with your words painted on the walls, the light turns from noon to sunset to lit windows with the hours of your day, and they reply by ringing a bell for each of them",
    placeholder: { from: "#1C6FD8", to: "#F4F4F0", ink: "#0C3F95" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "cardAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "It began on a white terrace." },
        { key: "closingLine", label: "The last line", max: 60, placeholder: "Until the bells ring.", fallback: "Until the bells ring." },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  {
    id: "jackpot", name: "Jackpot", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "A neon heart lights, the reels of a great slot machine fly and land on your names: scrolling spins them on to every hour of your day while the room changes colour, and guests reply by turning a coin for each of them and pulling the lever",
    placeholder: { from: "#C4101F", to: "#F3E8CE", ink: "#8E0A18" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "cardAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "What were the odds?" },
        { key: "closingLine", label: "The last line", max: 60, placeholder: "Luck had nothing to do with it.", fallback: "Luck had nothing to do with it." },
        { key: "rsvpEmailText", label: "Contact for questions", max: 80, placeholder: "An email or phone number, if you'd like" },
      ],
    },
  },
  { id: "amalfi", name: "Amalfi", plan: "celebration", blurb: "Lunch under the lemon trees: down through the branches to a painted plate with your names on it, the day on the label of a bottle, the hours as a menu, and a painted tile in your wall for every guest who says yes", motif: "frame", placeholder: { from: "#EFE9DC", to: "#7FB2CC", ink: "#1F55A6" } },
  { id: "art-deco", name: "Art Deco", plan: "celebration", blurb: "Brass doors slide apart onto an ivory hall: your names inlaid in gold, black marble and a brass sun, in the spirit of 1925", motif: "frame", placeholder: { from: "#F5F1E8", to: "#C9A15A", ink: "#17130F" } },
  {
    id: "palm-springs", name: "Palm Springs", plan: "luxe", motif: "frame", heroPlaceholder: "design",
    blurb: "An ocean drive at sundown: your names catch in neon over the wet road, a pink convertible cruises past a hotel for every hour of the day, and guests reply by taking a seat in it",
    placeholder: { from: "#D83C86", to: "#2A0B4A", ink: "#FFE9F2" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "inviteAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "inviteLine", label: "Under your names", max: 70, placeholder: "request the pleasure of your company, poolside", fallback: "request the pleasure of your company, poolside" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "It started with a borrowed umbrella." },
        { key: "scheduleHeading", label: "Above the order of the day", max: 40, placeholder: "Itinerary", fallback: "Itinerary" },
        { key: "galleryHeading", label: "Photographs heading", max: 40, placeholder: "A few of ours", fallback: "A few of ours" },
        { key: "closingLine", label: "Under your names at the end", max: 40, placeholder: "Until then", fallback: "Until then" },
      ],
    },
  },
  {
    id: "palm-shadow", name: "Palm Shadow", plan: "celebration", motif: "frame", heroPlaceholder: "design",
    blurb: "Your names fall as shadow in a window of late sun, the hours are read off a sundial, and guests reply by opening the shutters",
    placeholder: { from: "#D9B083", to: "#705C49", ink: "#38230F" },
    tracks: [],
    extras: {
      photos: [],
      gallery: 6,
      texts: [
        { key: "cardAbove", label: "Above your names", max: 40, placeholder: "Together with their families", fallback: "Together with their families" },
        { key: "storyHeadline", label: "Story headline", max: 100, placeholder: "It started on a slow afternoon." },
        { key: "scheduleHeading", label: "Above the order of the day", max: 40, placeholder: "The order of the day", fallback: "The order of the day" },
        { key: "galleryHeading", label: "Photographs heading", max: 40, placeholder: "A few of ours", fallback: "A few of ours" },
        { key: "closingLine", label: "Under your names at the end", max: 60, placeholder: "Until then" },
      ],
    },
  },
];

export const STUDIO_PREFIX = "studio:";

export function studioDesignOf(templateId: string | null | undefined): StudioDesign | null {
  if (!templateId || !templateId.startsWith(STUDIO_PREFIX)) return null;
  return STUDIO_DESIGNS.find((d) => d.id === templateId.slice(STUDIO_PREFIX.length)) ?? null;
}

/** the designs a couple can choose from: everything on offer, plus a retired one they already have */
export const designsFor = (templateId: string | null | undefined) =>
  STUDIO_DESIGNS.filter((d) => !d.retired || templateId === `${STUDIO_PREFIX}${d.id}`);

const RANK: Record<string, number> = { essential: 0, celebration: 1, luxe: 2 };
/** whether a wedding on `plan` may show `design` to its guests */
export const planAllows = (plan: string | null | undefined, design: StudioDesign) => (RANK[plan ?? "essential"] ?? 0) >= RANK[design.plan];

/** the design every plan includes (owner, 2026-12-31), and the one a new wedding starts on */
export const FREE_STUDIO = `${STUDIO_PREFIX}red-thread`;

/**
 * The studio design guests get: the couple's, or the free one while theirs
 * isn't on their plan yet. Null for a classic design or their own upload,
 * which Twofold's own invitation page shows.
 */
export function guestDesign(templateId: string | null | undefined, plan: string | null | undefined): StudioDesign | null {
  const chosen = studioDesignOf(templateId);
  return !chosen || planAllows(plan, chosen) ? chosen : studioDesignOf(FREE_STUDIO);
}

/** The wedding as its plan sends it: photos and an uploaded song start on Celebration. The planner's own preview shows everything. */
export function asSent(w: PublicWedding): PublicWedding {
  if (w.plan !== "essential" || !w.invitation) return w;
  const dd = w.invitation.design_data ?? {};
  return {
    ...w,
    invitation: {
      ...w.invitation, photo: null, music: {},
      design_data: { ...dd, photos: {}, gallery: [], schedule: (dd.schedule ?? []).map((s) => ({ ...s, photo: undefined })) },
    },
  };
}

/** the page itself, named in full: Vercel's SPA rewrite must never get a say */
export const designPath = (design: StudioDesign) => `/designs/${design.id}/index.html`;

/** a guest's link to a studio design: the same token, slug and source as Twofold's own invitation link */
export function studioInviteUrl(design: StudioDesign, link: { token?: string | null; slug?: string | null; src?: string | null }): string {
  const q = new URLSearchParams();
  if (link.token) q.set("token", link.token);
  if (link.slug) q.set("slug", link.slug);
  if (link.src) q.set("src", link.src);
  return `${designPath(design)}?${q.toString()}`;
}

/* ------------------------------ the mapping ------------------------------ */

/** What get_public_wedding returns for an open invitation (the parts used here). */
export interface PublicWedding {
  slug: string;
  names: string;
  partnerA?: string | null;
  partnerB?: string | null;
  date: string;
  venue?: string | null;
  location?: string | null;
  timezone?: string | null;
  locale?: string | null;
  plan?: string | null;
  invitation?: {
    template_id?: string | null;
    photo?: string | null;
    collect_rsvp?: boolean | null;
    /** whether guests are asked to choose a dish; only once the couple has written a menu */
    collect_meal?: boolean | null;
    music?: { track?: string | null; uploadName?: string | null; url?: string | null } | null;
    design_data?: DesignData | null;
  } | null;
  /** 0021: the couple's registry, on every live invitation */
  registry?: { name: string; store?: string | null; url?: string | null; purchased?: boolean | null }[] | null;
}

/** The couple's details for a studio design (invitation_config.design_data). */
export interface DesignData {
  hashtag?: string;
  dressCode?: string;
  dressCodeNote?: string;
  rsvpDeadline?: string;
  /** "How we met": up to two short paragraphs */
  story1?: string;
  story2?: string;
  /** one of the design's own tracks, or "none"; ignored when the couple uploaded a song */
  musicTrack?: string;
  /** the design's extra photos (extras.photos), by key: public addresses of uploads */
  photos?: Record<string, string>;
  /** the design's own wording (extras.texts), by key */
  texts?: Record<string, string>;
  /** the design's gallery (extras.gallery) */
  gallery?: { photo?: string; caption?: string }[];
  /** the design's choices (extras.choices), by key */
  choices?: Record<string, string>;
  schedule?: { time?: string; title?: string; venue?: string; icon?: string; photo?: string }[];
  faq?: { question?: string; answer?: string }[];
  /** on every design, not only the studio ones: extra questions on the reply, and what guests should know */
  questions?: GuestQuestions;
  goodToKnow?: GoodToKnow;
  /** the couple's own dishes, in their words */
  menu?: string[];
}

/** the designs' own music (public domain / CC0, see public/designs/_shared/audio/CREDITS.txt) */
export const STUDIO_TRACKS = [
  { id: "clairdelune", name: "Clair de lune", composer: "Debussy" },
  { id: "nocturne", name: "Nocturne in E-flat", composer: "Chopin" },
  { id: "gnossienne", name: "Gnossienne No. 1", composer: "Satie" },
  { id: "traumerei", name: "Träumerei", composer: "Schumann" },
  { id: "pavane", name: "Pavane", composer: "Ravel" },
] as const;

/** the music a design offers */
export const tracksOf = (design: StudioDesign): readonly StudioTrack[] => design.tracks ?? STUDIO_TRACKS;

/** a photo address a guest's browser may load: uploads (https) and the planner's own preview copies (blob:) */
const photoUrl = (v: unknown): string => (typeof v === "string" && /^(https:\/\/|blob:)/.test(v) ? v : "");

/** what the couple can write for a studio design: the editor's limits, well inside 0020's 32 KB */
export const DESIGN_LIMITS = {
  hashtag: 40, dressCode: 60, dressCodeNote: 80, rsvpDeadline: 40, story: 600,
  items: 12, time: 20, title: 60, venue: 80, question: 120, answer: 500,
} as const;

function partners(w: PublicWedding): [string, string] {
  if (w.partnerA || w.partnerB) return [w.partnerA ?? "", w.partnerB ?? ""];
  const [a = "", b = ""] = (w.names ?? "").split(/\s*(?:&|and|и)\s*/i);
  return [a, b];
}

/** the wedding's day and time, in the couple's own time zone and language */
function dayAndTime(iso: string, timezone?: string | null, locale?: string | null): { date: string; time: string } {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return { date: iso.slice(0, 10), time: "" };
  const tz = timezone || "UTC";
  const parts = new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(d);
  const get = (t: string) => parts.find((p) => p.type === t)?.value ?? "";
  let time: string;
  try {
    time = new Intl.DateTimeFormat(locale || "en-GB", { timeZone: tz, hour: "numeric", minute: "2-digit" }).format(d);
  } catch {
    // an unknown locale tag: fall back rather than fail the invitation
    time = new Intl.DateTimeFormat("en-GB", { timeZone: tz, hour: "numeric", minute: "2-digit" }).format(d);
  }
  return { date: `${get("year")}-${get("month")}-${get("day")}`, time };
}

const escapeXml = (s: string) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&apos;" }[c]!));

/**
 * Until the couple uploads a photo: a quiet placeholder in the design's own
 * colours with their initials. Never a stock photograph (licensing).
 */
export function placeholderPhoto(design: StudioDesign, a: string, b: string): string {
  const first = (n: string) => escapeXml((n.trim()[0] ?? "").toUpperCase());
  const initials = `${first(a)} &amp; ${first(b)}`;
  const { from, to, ink } = design.placeholder;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 1000"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${from}"/><stop offset="1" stop-color="${to}"/></linearGradient></defs><rect width="800" height="1000" fill="url(#g)"/><circle cx="400" cy="500" r="170" fill="none" stroke="${ink}" stroke-opacity=".55" stroke-width="2"/><text x="400" y="525" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-size="78" fill="${ink}" letter-spacing="4">${initials}</text></svg>`;
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
}

/** The design's `invitationData`, built from the couple's Twofold wedding. */
export function toInvitationData(w: PublicWedding, design: StudioDesign): Record<string, unknown> {
  const [partner1, partner2] = partners(w);
  const { date, time } = dayAndTime(w.date, w.timezone, w.locale);
  const dd = w.invitation?.design_data ?? {};
  const music = w.invitation?.music ?? {};
  // a design without a player (no tracks) plays nothing, the couple's song included
  const uploaded = music.url && music.track === "upload" && tracksOf(design).length > 0;
  // silent unless the couple picked one of the design's tracks (as the designs ship)
  const track = tracksOf(design).some((t) => t.id === dd.musicTrack) ? dd.musicTrack! : null;

  return {
    partner1,
    partner2,
    hashtag: dd.hashtag ?? "",
    date,
    time,
    venueName: w.venue ?? "",
    venueAddress: w.location ?? "",
    dressCode: dd.dressCode ?? "",
    dressCodeNote: dd.dressCodeNote ?? "",
    rsvpDeadline: dd.rsvpDeadline ?? "",
    story1: dd.story1 ?? "",
    story2: dd.story2 ?? "",
    music: uploaded
      ? { enabled: true, track: "couple", coupleUrl: music.url, coupleName: music.uploadName ?? "Our song" }
      : { enabled: !!track, track: track ?? tracksOf(design)[0]?.id ?? "" },
    // the design's own sample photos are never shown: only the couple's
    gallery: [],
    schedule: (dd.schedule ?? []).slice(0, 12).map((s, i) => ({
      id: i + 1, time: s.time ?? "", icon: s.icon ?? "fa-heart", venue: s.venue ?? "", title: s.title ?? "",
      ...(design.extras?.schedulePhotos ? { photo: photoUrl(s.photo) } : {}),
    })),
    faq: (dd.faq ?? []).slice(0, 12).map((f, i) => ({ id: i + 1, question: f.question ?? "", answer: f.answer ?? "" })),
    // the couple's own photo; until then their initials, or the design's own drawn plate
    heroPhoto: (design.mainPhotoKey ?? "heroPhoto") !== "heroPhoto" ? ""
      : photoUrl(w.invitation?.photo) || (design.heroPlaceholder === "design" ? "" : placeholderPhoto(design, partner1, partner2)),
    ...(design.mainPhotoKey && design.mainPhotoKey !== "heroPhoto" ? { [design.mainPhotoKey]: photoUrl(w.invitation?.photo) } : {}),
    ...extrasOf(design, dd),
    rsvpOpen: w.invitation?.collect_rsvp !== false,
    // shown under the reply by luma-bridge.js; only web links survive
    registry: (w.registry ?? []).slice(0, 40).map((r) => ({
      name: String(r.name ?? "").slice(0, 120),
      store: String(r.store ?? "").slice(0, 80),
      url: /^https?:\/\//i.test(r.url ?? "") ? r.url : "",
      given: !!r.purchased,
    })),
    // asked on the reply form and shown under it by luma-bridge.js
    questions: w.plan === "essential" ? null : questionsOf(dd.questions),
    menu: w.plan === "essential" || w.invitation?.collect_meal === false ? [] : menuOf(dd.menu),
    // a note with the reply is part of Celebration: luma-bridge.js puts the field away
    notes: w.plan !== "essential",
    goodToKnow: goodToKnowOf(dd.goodToKnow),
    isGuestView: true,
    // the invitation's language: luma-bridge.js translates the design's own words and dates
    locale: w.locale || "en-US",
  };
}

/** a design's own photos, gallery and wording, each declared in its extras and nothing else */
function extrasOf(design: StudioDesign, dd: DesignData): Record<string, unknown> {
  const x = design.extras;
  if (!x) return {};
  const out: Record<string, unknown> = {};
  for (const slot of x.photos) out[slot.key] = photoUrl(dd.photos?.[slot.key]);
  for (const t of x.texts) {
    const v = typeof dd.texts?.[t.key] === "string" ? dd.texts[t.key].trim().slice(0, t.max) : "";
    out[t.key] = v || t.fallback || "";
  }
  for (const c of x.choices ?? []) {
    const v = dd.choices?.[c.key];
    out[c.key] = c.options.some((o) => o.value === v) ? v : c.options[0].value;
  }
  if (x.gallery > 0) {
    out.gallery = (dd.gallery ?? [])
      .map((g) => ({ photo: photoUrl(g.photo), caption: typeof g.caption === "string" ? g.caption.slice(0, 60) : "" }))
      .filter((g) => g.photo)
      .slice(0, x.gallery)
      .map((g, i) => ({ id: `g-${i + 1}`, ...g }));
  }
  return out;
}
