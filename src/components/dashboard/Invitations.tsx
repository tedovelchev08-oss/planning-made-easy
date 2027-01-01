import React, { useCallback, useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Check, Compass, Eye, Image as ImageIcon, LayoutTemplate, Lock, MessageCircle, Monitor, Music, Palette, Share2, Smartphone, Sparkles, Tablet, Trash2, Type, X } from "lucide-react";
import { seedTemplates } from "../../lib/data";
import { IMAGES } from "../../lib/images";
import { useApp } from "../../lib/store";
import { usePrefersReducedMotion } from "../../lib/hooks";
import { FEATURES, PLANS, can, type Feature } from "../../lib/plans";
import { deleteDesign, deletePhoto, isUploadedPhoto } from "../../lib/api";
import { PhotoUpload } from "./PhotoUpload";
import { Lining, Panel } from "./Panel";
import { joinNames, splitNames } from "./Editable";
import { studioEditPatch } from "./studioEdit";
import { gatePlanName, sendGate } from "../../lib/sendGate";
import { GuideField, GuideSwitch, InviteGuide, guideSeen, markGuideSeen, type GuideStep } from "./InviteGuide";
import { playChime } from "../../lib/sound";
import { DesignFrame, Field, PlanTag, inputCls } from "../ui";
import { FREE_STUDIO, designPath, studioDesignOf, tracksOf } from "../../../api/_lib/studioDesigns";
import { StudioDetails, openStudioPreview, writePreview } from "./StudioDesigns";
import { useT } from "../../lib/i18n";
import { menuOf, type GuestQuestions } from "../../../api/_lib/guestDetails";
import { MenuWindow } from "./MenuWindow";
import { GuestInfo } from "./GuestInfo";
import { InviteArt, resolveColors, type InviteEdit } from "./InviteArt";
import { LivePreview } from "./LivePreview";
import { ShareCard } from "./ShareCard";
import { LuxeStudio } from "./LuxeStudio";
import { DesignWall } from "./DesignWall";
import { ImportDesignsModal } from "./ImportDesigns";

/* ------------------------------ palette & font presets ------------------------------ */

/** colour presets; names are inv.pal.<id> */
const PALETTES = [
  { id: "champagne", colors: { bg: "#FFF8F0", ink: "#332B31", accent: "#D4AF37" } },
  { id: "blush", colors: { bg: "#FFE7EC", ink: "#5C4F55", accent: "#E98BA0" } },
  { id: "sage", colors: { bg: "#E7F0E3", ink: "#3E4A38", accent: "#74996B" } },
  { id: "lavender", colors: { bg: "#EEE8F9", ink: "#4A4152", accent: "#A78BD4" } },
  { id: "noir", colors: { bg: "#332B31", ink: "#FFF8F0", accent: "#FFB5C2" } },
  { id: "ivory", colors: { bg: "#FFFFFF", ink: "#1E1A1D", accent: "#D4AF37" } },
];

/** built-in photos; names are inv.ph.<id> */
const PHOTO_CHOICES = [
  { id: "garden", src: IMAGES.invGarden },
  { id: "modern", src: IMAGES.invModern },
  { id: "editorial", src: IMAGES.invEditorial },
  { id: "couple", src: IMAGES.couple },
  { id: "hands", src: IMAGES.hands },
];

/* ------------------------------ main module ------------------------------ */

export default function Invitations() {
  const { db, patch, toast, openUpgrade, mode, weddingId } = useApp();
  /** t names a template here, so translation is tr */
  const { t: tr } = useT();
  const [device, setDevice] = useState<"desktop" | "tablet" | "mobile">("desktop");
  const [live, setLive] = useState(false);
  const [importOpen, setImportOpen] = useState(false);
  const reduced = usePrefersReducedMotion();

  const cfg = db.invitation;
  const activeCustom = db.customTemplates.find((c) => c.id === cfg.templateId) ?? null;
  const isHtmlDesign = !!activeCustom?.html;
  /** one of the owner's own designs (Block 18): a page of its own, previewed in its own tab */
  const studio = studioDesignOf(cfg.templateId);

  // an open preview tab follows the couple's edits (luma-bridge.js reloads on change)
  useEffect(() => { if (studio) writePreview(db, studio); }, [studio, db]);
  const template = seedTemplates.find((t) => t.id === cfg.templateId) ?? seedTemplates[0];
  const colors = resolveColors(template, cfg.colors);
  const serif = cfg.fontSerif ?? template.serif;
  const isLuxeTemplate = !!template.luxe;
  const luxeUnlocked = can(db.plan, "premiumDesigns");
  // every design can be tried, moving, with the couple's own details; guests see it once it's on their plan
  const animated = isLuxeTemplate;
  /** what's on the invitation that the plan doesn't send yet (a design, own colours or photo) */
  const gate = sendGate(db);
  const gateWhat = gate ? (gate.design ? tr("inv.gate.design", { name: gate.design }) : tr("inv.gate.look")) : "";

  const setCfg = (p: Partial<typeof cfg>) => patch({ invitation: { ...cfg, ...p } });
  /** a change only paid plans make: applies it, or explains the upgrade */
  const setPaid = (feature: Feature, p: Partial<typeof cfg>) => (can(db.plan, feature) ? setCfg(p) : openUpgrade(feature));

  const [sheet, setSheet] = useState<string | null>(null);
  const [menuOpen, setMenuOpen] = useState(false);
  const closeSheet = useCallback(() => setSheet(null), []);

  /* a studio design on the stage is edited on the design itself: luma-bridge.js
     posts each change here, from this page's own frame only */
  const stageFrame = useRef<HTMLIFrameElement>(null);
  const latest = useRef({ db, studio });
  latest.current = { db, studio };
  useEffect(() => {
    const onMessage = (e: MessageEvent) => {
      if (e.origin !== window.location.origin || e.source !== stageFrame.current?.contentWindow) return;
      const msg = e.data as { type?: string; key?: string; value?: unknown } | null;
      const { db: now, studio: design } = latest.current;
      if (!msg || msg.type !== "twofold:edit" || typeof msg.key !== "string" || !design) return;
      const change = studioEditPatch(now, design, msg.key, msg.value);
      if (change) patch(change);
    };
    window.addEventListener("message", onMessage);
    return () => window.removeEventListener("message", onMessage);
  }, [patch]);

  /* editing on the invitation itself: the same fields as the Wording sheet */
  const inviteEdit: InviteEdit = {
    set: (p) => setCfg(p),
    onDate: (day) => {
      // keep the time of day; only the day changes
      const time = db.wedding.date.length > 10 ? db.wedding.date.slice(10) : "";
      patch({ wedding: { ...db.wedding, date: day + time } });
    },
    onPhoto: () => setSheet("photo"),
    onReplies: () => setSheet("replies"),
    onAddReplies: () => setCfg({ rsvp: true }),
  };

  /* the first-time walk-through (A + C, step 4): offered once per wedding on
     this device, for the designs the couple can write on; "Guide me" in the
     bar opens it again */
  const guidable = !activeCustom;
  const [guiding, setGuiding] = useState(() => guidable && !guideSeen(weddingId));
  const stageFloor = useRef<HTMLDivElement>(null);
  const pointing = useRef<string[]>([]);
  const shown = useRef("");
  const closeGuide = useCallback(() => {
    markGuideSeen(weddingId);
    setGuiding(false);
  }, [weddingId]);
  const point = useCallback((keys: string[], smooth = true) => {
    pointing.current = keys;
    const isStudio = !!latest.current.studio;
    // a studio design is pointed at by the bridge inside its frame
    stageFrame.current?.contentWindow?.postMessage({ type: "twofold:guide", keys, smooth }, window.location.origin);
    const floor = stageFloor.current;
    if (!floor) return;
    floor.classList.toggle("pl-guiding", keys.length > 0 && !isStudio);
    let firstHere: HTMLElement | null = null;
    floor.querySelectorAll<HTMLElement>("[data-guide]").forEach((el) => {
      const here = keys.includes(el.dataset.guide ?? "");
      el.classList.toggle("pl-guide-here", here);
      if (here && !firstHere) firstHere = el;
    });
    const target = isStudio ? floor : firstHere;
    // arriving on the page moves nothing, so its title and tools stay in view: only another step does
    const another = shown.current !== "" && shown.current !== keys.join("|");
    if (keys.length) shown.current = keys.join("|");
    if (target && keys.length && another) {
      const narrow = window.innerWidth < 1024;
      // already in full view under the top bar: leave the page where it is
      const at = (target as HTMLElement).getBoundingClientRect();
      // a whole design is taller than the window: in view once its top is
      if (isStudio && at.top > 60 && at.top < window.innerHeight * 0.45) return;
      if (!narrow && at.top > 72 && at.bottom < window.innerHeight - 90) return;
      (target as HTMLElement).scrollIntoView({ block: narrow || isStudio ? "start" : "center", behavior: smooth && !reduced ? "smooth" : "auto" });
    }
  }, [reduced]);
  useEffect(() => { if (!guiding) point([]); }, [guiding, point]);
  // the frame reloads as the couple types: point again once it's back
  useEffect(() => {
    const onReady = (e: MessageEvent) => {
      if (e.origin !== window.location.origin || e.source !== stageFrame.current?.contentWindow) return;
      if ((e.data as { type?: string } | null)?.type === "twofold:ready" && pointing.current.length) {
        stageFrame.current?.contentWindow?.postMessage({ type: "twofold:guide", keys: pointing.current, smooth: false }, window.location.origin);
      }
    };
    window.addEventListener("message", onReady);
    return () => window.removeEventListener("message", onReady);
  }, []);

  const studioSet = (key: string) => (v: string) => {
    if (!studio) return;
    const change = studioEditPatch(db, studio, key, v);
    if (change) patch(change);
  };
  const [nameA, nameB] = studio ? [db.wedding.partnerA ?? "", db.wedding.partnerB ?? ""] : splitNames(cfg.names);
  const guideSteps: GuideStep[] = [
    {
      id: "names",
      question: tr("inv.g.names.q"),
      help: tr("inv.g.names.help"),
      point: studio ? ["partner1", "partner2"] : ["names"],
      body: (
        <>
          <GuideField label={tr("inv.art.firstName")} value={nameA} maxLength={40} onChange={studio ? studioSet("partner1") : (v) => setCfg({ names: joinNames(v, nameB) })} />
          <GuideField label={tr("inv.art.secondName")} value={nameB} maxLength={40} onChange={studio ? studioSet("partner2") : (v) => setCfg({ names: joinNames(nameA, v) })} />
        </>
      ),
    },
    ...(studio ? [] : [{
      id: "lines",
      question: tr("inv.g.lines.q"),
      help: tr("inv.g.lines.help"),
      point: ["lines"],
      body: (
        <>
          <GuideField label={tr("inv.art.opening")} value={cfg.line1} placeholder={tr("inv.art.opening.ph")} onChange={(v) => setCfg({ line1: v })} />
          <GuideField label={tr("inv.art.line")} value={cfg.line2} placeholder={tr("inv.art.line.ph")} onChange={(v) => setCfg({ line2: v })} />
        </>
      ),
    }]),
    {
      id: "day",
      question: tr("inv.g.day.q"),
      help: studio ? tr("inv.g.day.helpStudio") : tr("inv.g.day.help"),
      point: studio ? ["venueName", "venueAddress"] : ["day"],
      body: (
        <>
          <GuideField label={tr("inv.f.date")} type="date" value={db.wedding.date.slice(0, 10)} onChange={inviteEdit.onDate} />
          {studio ? (
            <>
              <GuideField label={tr("inv.art.venue")} value={db.wedding.venue ?? ""} placeholder="Villa Cimbrone" onChange={studioSet("venueName")} />
              <GuideField label={tr("inv.f.address")} value={db.wedding.location ?? ""} placeholder="Via Santa Chiara 26, Ravello" onChange={studioSet("venueAddress")} />
            </>
          ) : (
            <GuideField label={tr("inv.art.venue")} value={cfg.venueLine} placeholder={tr("inv.art.venue.ph")} onChange={(v) => setCfg({ venueLine: v })} />
          )}
        </>
      ),
    },
    ...(studio ? [{
      id: "story",
      question: tr("inv.g.story.q"),
      help: tr("inv.g.story.help"),
      point: ["story1", "story", "storyHeadline"],
      body: <GuideField label={tr("inv.f.story")} multiline value={cfg.designData?.story1 ?? ""} placeholder={tr("inv.f.story.ph")} onChange={studioSet("story1")} />,
    }] : []),
    {
      id: "replies",
      question: tr("inv.g.replies.q"),
      help: tr("inv.g.replies.help"),
      point: ["rsvp"],
      body: <GuideSwitch label={studio ? tr("inv.replyForm") : tr("inv.replyButton")} on={cfg.rsvp} onToggle={() => setCfg({ rsvp: !cfg.rsvp })} />,
    },
    {
      id: "share",
      question: tr("inv.g.share.q"),
      help: tr("inv.g.share.help"),
      point: [],
    },
  ];

  /* what each tool in the floating bar opens */
  const wordsBody = studio ? <StudioDetails cfg={cfg} setCfg={setCfg} design={studio} /> : isHtmlDesign ? (
            <Panel title={tr("inv.own.title")}>
              <p className="text-[14px] leading-relaxed text-[var(--pl-ink-2)]">
                {tr("inv.own.body")}
              </p>
            </Panel>
  ) : (
          <Panel title={tr("inv.wording")}>
            <div className="space-y-3.5">
              <Field label={tr("inv.f.names")}><input className={inputCls} value={cfg.names} onChange={(e) => setCfg({ names: e.target.value })} /></Field>
              <Field label={tr("inv.art.opening")}><input className={inputCls} value={cfg.line1} onChange={(e) => setCfg({ line1: e.target.value })} /></Field>
              <Field label={tr("inv.art.line")}><input className={inputCls} value={cfg.line2} onChange={(e) => setCfg({ line2: e.target.value })} /></Field>
              <Field label={tr("inv.f.venueLine")}><input className={inputCls} value={cfg.venueLine} onChange={(e) => setCfg({ venueLine: e.target.value })} /></Field>
            </div>
          </Panel>
  );
  // every design, the couple's own included, can say where to stay and how to get there
  const wordingBody = <>{wordsBody}<GuestInfo cfg={cfg} setCfg={setCfg} /></>;
  const questions: GuestQuestions = cfg.designData?.questions ?? {};
  const hasMenu = menuOf(cfg.designData?.menu).length > 0;
  const coloursBody = studio || isHtmlDesign ? null : (
          <Panel title={tr("inv.colours.title")} aside={!can(db.plan, "customize") ? <PlanTag plan="celebration" /> : undefined}>
            <div className="flex flex-wrap gap-3">
              <button onClick={() => setCfg({ colors: null })} aria-label={tr("inv.colours.own")} aria-pressed={cfg.colors === null}
                className={`h-9 w-9 rounded-full transition cursor-pointer ${cfg.colors === null ? "ring-2 ring-bronze ring-offset-2 ring-offset-[var(--pl-card)]" : "ring-1 ring-[var(--pl-line)] hover:ring-tint/35"}`}
                style={{ background: `linear-gradient(135deg, ${template.bg} 50%, ${template.accent} 50%)` }} />
              {PALETTES.map(({ id, colors: p }) => {
                const on = !!cfg.colors && cfg.colors.bg === p.bg && cfg.colors.accent === p.accent;
                const name = tr(`inv.pal.${id}`);
                return (
                  <button key={id} onClick={() => setCfg({ colors: p })} aria-label={tr("inv.colours.named", { name })} aria-pressed={on} title={name}
                    className={`h-9 w-9 rounded-full transition cursor-pointer ${on ? "ring-2 ring-bronze ring-offset-2 ring-offset-[var(--pl-card)]" : "ring-1 ring-[var(--pl-line)] hover:ring-tint/35"}`}
                    style={{ background: `linear-gradient(135deg, ${p.bg} 45%, ${p.accent} 45%)` }} />
                );
              })}
            </div>
            <div className="pl-seg mt-5 flex w-full" role="group" aria-label={tr("inv.lettering")}>
              <button onClick={() => setCfg({ fontSerif: true })} aria-pressed={serif} className="flex-1">{tr("inv.serif")}</button>
              <button onClick={() => setCfg({ fontSerif: false })} aria-pressed={!serif} className="flex-1">{tr("inv.sans")}</button>
            </div>
          </Panel>
  );
  const repliesBody = (
          <Panel title={tr("inv.replies")}>
            <div className="-my-1.5">
              {/* studio designs ask for names, party size and notes in their own form */}
              {(studio ? [["rsvp", tr("inv.replyForm")], ...(cfg.rsvp ? [["meal", tr("inv.mealChoice")] as const] : [])] as const : [["rsvp", tr("inv.replyButton")], ["meal", tr("inv.mealChoice")], ["notes", tr("inv.noteToYou")]] as const).map(([key, label]) => {
                // what guests will actually see: meal and notes need Celebration
                const paid = key !== "rsvp";
                // and a choice of meal needs something to choose from
                const on = cfg[key] && (!paid || can(db.plan, "rsvpDetails")) && (key !== "meal" || hasMenu);
                return (
                  <button key={key}
                    onClick={() => (key === "meal" && !hasMenu && can(db.plan, "rsvpDetails") ? setMenuOpen(true) : paid ? setPaid("rsvpDetails", { [key]: !on } as Partial<typeof cfg>) : setCfg({ rsvp: !cfg.rsvp }))}
                    aria-pressed={on}
                    className="pl-row flex min-h-[48px] w-full items-center justify-between gap-3 py-2 text-left text-[14.5px] cursor-pointer">
                    <span className="flex flex-wrap items-center gap-x-3 gap-y-1">{label} {paid && !can(db.plan, "rsvpDetails") && <PlanTag plan="celebration" />}</span>
                    <span className="pl-switch" aria-hidden="true" />
                  </button>
                );
              })}
              {/* on every design; the answers add up under Replies */}
              {cfg.rsvp && ([["drinks", "inv.ask.drinks"], ["transfer", "inv.ask.transfer"], ["allergies", "inv.ask.allergies"]] as const).map(([key, label]) => {
                const included = can(db.plan, "rsvpDetails");
                const on = !!questions[key] && included;
                return (
                  <button key={key}
                    onClick={() => setPaid("rsvpDetails", { designData: { ...(cfg.designData ?? {}), questions: { ...questions, [key]: !on } } })}
                    aria-pressed={on}
                    className="pl-row flex min-h-[48px] w-full items-center justify-between gap-3 py-2 text-left text-[14.5px] cursor-pointer">
                    <span className="flex flex-wrap items-center gap-x-3 gap-y-1">{tr(label)} {!included && <PlanTag plan="celebration" />}</span>
                    <span className="pl-switch" aria-hidden="true" />
                  </button>
                );
              })}
            </div>
            {cfg.rsvp && (
              <button type="button" onClick={() => setMenuOpen(true)} className="pl-row flex min-h-[48px] w-full items-center justify-between gap-3 py-2 text-left text-[14.5px] cursor-pointer">
                <span>{tr("mn.title")}</span>
                <span className="min-w-0 truncate text-[13px] text-bronze underline underline-offset-4">{tr(hasMenu ? "gu.menu.edit" : "gu.menu.write")}</span>
              </button>
            )}
            {cfg.rsvp && <p className="mt-4 text-[13px] text-[var(--pl-ink-2)]">{tr("inv.ask.help")}</p>}
          </Panel>
  );
  // a studio design without music (no player) has no song to upload either
  const musicBody = !studio || tracksOf(studio).length > 0 ? <LuxeStudio cfg={cfg} setCfg={setCfg} unlocked={luxeUnlocked} songOnly={!!studio} /> : null;
  const photoBody = !studio && template.photo ? (
            <Panel title={tr("inv.photo")} aside={!can(db.plan, "customize") ? <PlanTag plan="celebration" /> : undefined}>
              <div className="grid grid-cols-3 gap-2">
                {PHOTO_CHOICES.map((p) => (
                  <button key={p.id} onClick={() => {
                    // a built-in photo replaces an uploaded one, whose file is then removed
                    if (isUploadedPhoto(cfg.photo) && mode === "cloud" && weddingId) void deletePhoto(weddingId, cfg.photo).catch(() => {});
                    setCfg({ photo: p.src });
                  }} aria-label={tr("inv.photo.use", { name: tr(`inv.ph.${p.id}`) })} aria-pressed={cfg.photo === p.src} title={tr(`inv.ph.${p.id}`)}
                    className={`overflow-hidden rounded-[2px] transition cursor-pointer ${cfg.photo === p.src ? "ring-2 ring-[var(--pl-gold)] ring-offset-2 ring-offset-[var(--pl-card)]" : "opacity-85 hover:opacity-100"}`}>
                    <img src={p.src} alt="" className="h-14 w-full object-cover" loading="lazy" />
                  </button>
                ))}
              </div>
              <div className="mt-4">
                <PhotoUpload photo={cfg.photo} onChange={(photo) => setCfg({ photo: photo ?? template.photo ?? null })} />
              </div>
            </Panel>
  ) : null;
  /** the designs the couple brought, on the wall */
  const ownBody = db.customTemplates.length > 0 && (
          <div className="mt-6">
            <h3 className="font-display text-[22px] leading-none">{tr("inv.ownDesigns")}</h3>
            <p className="mt-1.5 text-[13px] text-[var(--pl-ink-2)]">{tr(can(db.plan, "customDesigns") ? "inv.ownDesigns.part" : "inv.ownDesigns.partLocked", { plan: PLANS[FEATURES.customDesigns.plan].name })}</p>
            <div className="no-scrollbar -mx-4 mt-3 flex gap-3 overflow-x-auto px-4 pb-2 pt-1 sm:mx-0 sm:px-0">
              {db.customTemplates.map((c) => {
                const active = c.id === cfg.templateId;
                const locked = !can(db.plan, "customDesigns");
                return (
                  <div key={c.id} className={`group relative w-36 shrink-0 overflow-hidden rounded-[3px] bg-[var(--pl-card)] shadow-[0_14px_30px_-24px_rgb(60_40_15/.6)] transition ${active ? "ring-2 ring-[var(--pl-gold)] ring-offset-2 ring-offset-[var(--pl-paper)]" : "ring-1 ring-[var(--pl-line)]"}`}>
                    <button
                      onClick={() => {
                        if (locked) { openUpgrade("customDesigns"); return; }
                        setCfg({ templateId: c.id, colors: null, fontSerif: null });
                        playChime("place");
                        toast(tr("inv.toast.design", { name: c.name }), tr("inv.toast.ownChosen"));
                      }}
                      aria-pressed={active}
                      className="block w-full text-left cursor-pointer"
                    >
                      <span className="relative block">
                        {c.html ? (
                          <div className={`aspect-[4/5] w-full ${locked ? "opacity-80 saturate-[0.55]" : ""}`}>
                            <DesignFrame html={c.html} title={tr("inv.preview", { name: c.name })} interactive={false} thumbWidth={144} thumbHeight={180} />
                          </div>
                        ) : (
                          <img src={c.dataUrl ?? ""} alt="" className={`aspect-[4/5] w-full object-cover ${locked ? "opacity-80 saturate-[0.55]" : ""}`} />
                        )}
                        {locked && (
                          <span className="absolute inset-0 flex items-center justify-center bg-[rgb(15_14_13/.25)]">
                            <span className="flex h-8 w-8 items-center justify-center rounded-full bg-[var(--pl-card)] text-bronze"><Lock size={13} strokeWidth={1.8} /></span>
                          </span>
                        )}
                      </span>
                      <span className="flex items-center justify-between gap-2 px-2.5 py-2">
                        <span className="truncate text-[13px]">{c.name}</span>
                        {active && <Check size={13} strokeWidth={2} className="shrink-0 text-bronze" aria-label={tr("inv.chosen")} />}
                      </span>
                    </button>
                    <button
                      onClick={() => {
                        const remaining = db.customTemplates.filter((x) => x.id !== c.id);
                        if (mode === "cloud" && weddingId) void deleteDesign(weddingId, c.dataUrl).catch(() => {});
                        patch({ customTemplates: remaining, invitation: cfg.templateId === c.id ? { ...cfg, templateId: FREE_STUDIO } : cfg });
                        toast(tr("inv.removed", { name: c.name }), undefined, "info");
                      }}
                      aria-label={tr("inv.remove", { name: c.name })}
                      className="absolute right-1.5 top-1.5 flex h-8 w-8 items-center justify-center rounded-full bg-[rgb(15_14_13/.8)] text-[var(--pl-ivory)] opacity-0 transition group-hover:opacity-100 focus:opacity-100 hover:bg-no cursor-pointer"
                    >
                      <Trash2 size={13} strokeWidth={1.6} />
                    </button>
                  </div>
                );
              })}
            </div>
          </div>
        );
  const tools = [
    { id: "design", label: tr("inv.tool.design"), icon: LayoutTemplate, body: "wall" /* opens DesignWall, not a sheet */ },
    { id: "words", label: studio ? tr("inv.tool.details") : tr("inv.wording"), icon: Type, body: wordingBody },
    { id: "colours", label: tr("inv.tool.colours"), icon: Palette, body: coloursBody },
    { id: "photo", label: tr("inv.photo"), icon: ImageIcon, body: photoBody },
    { id: "replies", label: tr("inv.replies"), icon: MessageCircle, body: repliesBody },
    { id: "music", label: tr("inv.tool.music"), icon: Music, body: musicBody },
  ].filter((t) => t.body !== null);

  return (
    <div className="space-y-6">
      {gate && (
        <div role="note" className="pl-card flex flex-wrap items-center gap-x-4 gap-y-3 px-5 py-4 shadow-[inset_3px_0_0_var(--pl-gold),0_18px_40px_-30px_rgb(60_40_15/.55)]">
          <Sparkles size={15} strokeWidth={1.6} className="shrink-0 text-bronze" aria-hidden="true" />
          <p className="min-w-0 flex-1 text-[14.5px]">{tr("inv.gate.trying", { what: gateWhat, plan: gatePlanName(gate) })}</p>
          <button onClick={() => openUpgrade(gate.feature)} className="pl-quiet">{tr("inv.gate.see", { plan: gatePlanName(gate) })}</button>
        </div>
      )}

      <section aria-label={tr("inv.stage")} className="pl-stage">
        <div className="flex flex-wrap items-baseline justify-between gap-3 px-1 pb-3">
          <h2 className="min-w-0 font-display text-[26px] leading-none">
            <Lining text={studio ? studio.name : activeCustom ? activeCustom.name : template.name} />{" "}
            <span className="font-accent text-[18px] italic text-bronze">{studio ? tr("inv.kind.studio") : activeCustom ? tr("inv.kind.own") : tr(`inv.cat.${template.cat}`)}</span>
          </h2>
          {animated && !gate && <span className="inline-flex items-center gap-1.5 text-[13px] text-[var(--pl-ink-2)]"><Sparkles size={13} strokeWidth={1.6} className="text-bronze" /> {tr("inv.animated")}</span>}
        </div>

        {!studio && !activeCustom && (
          <p className="px-1 pb-3 text-[13.5px] text-[var(--pl-ink-2)]">{tr("inv.hint.classic")}</p>
        )}
        {studio && (
          <p className="px-1 pb-3 text-[13.5px] text-[var(--pl-ink-2)]">{tr("inv.hint.studio")}</p>
        )}
        {/* the invitation, as large as the screen allows; the walk-through beside it */}
        <div className={`pl-guide-layout ${guiding && guidable ? "is-on" : ""}`}>
        {guiding && guidable && (
          <InviteGuide steps={guideSteps} onPoint={point} onClose={closeGuide} onShare={() => { closeGuide(); setSheet("share"); }} />
        )}
        <div ref={stageFloor} className="pl-stage-floor">
          <div className={`mx-auto overflow-hidden rounded-[3px] tf-keep bg-white shadow-[0_30px_60px_-34px_rgb(0_0_0/.55)] ring-1 ring-[var(--pl-line)] transition-[max-width] duration-500 ${device === "mobile" ? "max-w-[390px]" : device === "tablet" ? "max-w-[768px]" : "max-w-full"}`}>
            {studio ? (
              <iframe
                ref={stageFrame}
                key={studio.id}
                src={`${designPath(studio)}?preview=1&quiet=1&edit=1`}
                title={tr("inv.frame", { name: studio.name })}
                className="block w-full border-0"
                style={{ height: device === "mobile" ? 780 : "min(86vh, 1000px)" }}
              />
            ) : activeCustom ? (
              activeCustom.html ? (
                <DesignFrame html={activeCustom.html} title={tr("inv.frame", { name: activeCustom.name })} className="h-[min(86vh,1000px)] bg-white" />
              ) : (
                <img src={activeCustom.dataUrl ?? ""} alt={tr("inv.frame.img", { name: activeCustom.name })} className="w-full" />
              )
            ) : (
              <InviteArt key={template.id + device} template={template} colors={colors} serif={serif} cfg={cfg} animated={animated && !reduced} dateIso={db.wedding.date} edit={inviteEdit} />
            )}
          </div>
          {activeCustom && (
            <p className="mx-auto mt-4 max-w-xl text-center text-[13px] text-[var(--pl-ink-2)]">
              {activeCustom.html ? tr("inv.own.html") : tr("inv.own.img")} {tr("inv.own.below")}
            </p>
          )}
        </div>
        </div>

        {/* the floating bar: everything about the invitation, one tap away */}
        <div className={`pl-bar-wrap ${guiding && guidable ? "is-guiding" : ""}`}>
          <div className="pl-bar no-scrollbar" role="toolbar" aria-label={tr("inv.tools")}>
            {tools.map((t) => (
              <button key={t.id} type="button" onClick={() => setSheet(t.id)} aria-haspopup="dialog" aria-expanded={sheet === t.id}>
                <t.icon size={15} strokeWidth={1.6} aria-hidden="true" /> {t.label}
              </button>
            ))}
            {/* beside the walk-through there is no room for the sizes, and Share must stay in sight */}
            {!(guiding && guidable) && <span className="pl-bar-sep pl-bar-size" aria-hidden="true" />}
            {!(guiding && guidable) && ([["desktop", Monitor], ["tablet", Tablet], ["mobile", Smartphone]] as const).map(([d, Icon]) => (
              <button key={d} type="button" onClick={() => setDevice(d)} aria-pressed={device === d} aria-label={tr(`inv.size.${d}`)} className="pl-bar-icon pl-bar-size">
                <Icon size={15} strokeWidth={1.6} />
              </button>
            ))}
            <span className="pl-bar-sep" aria-hidden="true" />
            <button type="button" onClick={() => (studio ? openStudioPreview(db, studio) : setLive(true))}>
              <Eye size={15} strokeWidth={1.6} aria-hidden="true" /> {tr("inv.asGuest")}
            </button>
            <button type="button" onClick={() => setSheet("share")} aria-haspopup="dialog" aria-expanded={sheet === "share"} className="pl-bar-gold">
              <Share2 size={15} strokeWidth={1.6} aria-hidden="true" /> {tr("inv.share")}
            </button>
            {guidable && !guiding && (
              <button type="button" onClick={() => setGuiding(true)}>
                <Compass size={15} strokeWidth={1.6} aria-hidden="true" /> {tr("inv.guideMe")}
              </button>
            )}
          </div>
        </div>
      </section>

      <AnimatePresence>
        {sheet === "design" && (
          <DesignWall key="design" cfg={cfg} setCfg={setCfg} onClose={closeSheet} reduced={reduced} own={ownBody}
            onOwn={() => (can(db.plan, "customDesigns") ? setImportOpen(true) : openUpgrade("customDesigns"))} />
        )}
        {sheet && sheet !== "design" && (
          <Sheet key={sheet} label={sheet === "share" ? tr("inv.share") : tools.find((t) => t.id === sheet)?.label ?? ""} onClose={closeSheet} reduced={reduced}>
            {sheet === "share" ? <ShareCard /> : tools.find((t) => t.id === sheet)?.body}
          </Sheet>
        )}
      </AnimatePresence>
      <MenuWindow open={menuOpen} onClose={() => setMenuOpen(false)} />

      <ImportDesignsModal open={importOpen} onClose={() => setImportOpen(false)} />
      <AnimatePresence>{live && <LivePreview onClose={() => setLive(false)} />}</AnimatePresence>
    </div>
  );
}

/* ------------------------------ a sheet beside the stage ------------------------------ */

/** a tool's settings: a panel from the right on a laptop, from the bottom on a phone */
function Sheet({ label, onClose, reduced, children }: {
  label: string; onClose: () => void; reduced: boolean; children: React.ReactNode;
}) {
  const { t } = useT();
  const panel = useRef<HTMLDivElement>(null);
  useEffect(() => {
    // Esc belongs to a window open over the sheet first
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && !document.querySelector("[data-window]") && onClose();
    document.addEventListener("keydown", onKey);
    panel.current?.focus();
    return () => document.removeEventListener("keydown", onKey);
  }, [onClose]);
  return (
    <div className="fixed inset-0 z-[80]">
      <motion.button type="button" aria-label={t("inv.close")} onClick={onClose} className="absolute inset-0 bg-[rgb(15_14_13/.38)] cursor-default"
        initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} />
      <motion.div
        ref={panel} tabIndex={-1} role="dialog" aria-modal="true" aria-label={label}
        className="pl-sheet"
        initial={reduced ? { opacity: 0 } : { x: 40, opacity: 0 }}
        animate={{ x: 0, opacity: 1 }}
        exit={reduced ? { opacity: 0 } : { x: 40, opacity: 0 }}
        transition={{ duration: 0.28, ease: [0.16, 1, 0.3, 1] }}
      >
        <button type="button" onClick={onClose} aria-label={t("inv.closeX", { name: label })} className="pl-sheet-close"><X size={16} strokeWidth={1.6} /></button>
        <div className="space-y-5">{children}</div>
      </motion.div>
    </div>
  );
}
