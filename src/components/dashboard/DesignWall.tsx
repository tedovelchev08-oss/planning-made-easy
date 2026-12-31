import React, { useEffect, useMemo, useRef, useState } from "react";
import { motion } from "framer-motion";
import { ArrowLeft, Check, ChevronLeft, ChevronRight, UploadCloud, X } from "lucide-react";
import { FREE_STUDIO, STUDIO_PREFIX, designsFor, planAllows, type StudioDesign } from "../../../api/_lib/studioDesigns";
import { useApp, type InvitationConfig } from "../../lib/store";
import { seedTemplates } from "../../lib/data";
import { isUploadedPhoto } from "../../lib/api";
import { PLANS } from "../../lib/plans";
import { playChime } from "../../lib/sound";
import { useT } from "../../lib/i18n";
import { MOODS, WALL_ORDER, moodOf, type Mood } from "../../lib/designMoods";
import { prepareTry } from "./StudioDesigns";

/**
 * Choosing an invitation (owner's choice, 2026-12-31): the wall, every design
 * as a picture, and the showroom, where one fills the screen, live, with the
 * couple's own names. Classic designs are no longer offered; a couple who has
 * one sees it first, and can go back to it.
 */
const place = (d: StudioDesign) => { const i = WALL_ORDER.indexOf(d.id); return i < 0 ? WALL_ORDER.length : i; };
const picture = (kind: "wall" | "thumb" | "wide", d: StudioDesign) => `/landing/${kind}-${d.id}.webp`;

export function DesignWall({ cfg, setCfg, onClose, onOwn, own, reduced }: {
  cfg: InvitationConfig; setCfg: (p: Partial<InvitationConfig>) => void; onClose: () => void;
  /** bring a design of their own */
  onOwn: () => void;
  /** the ones they brought */
  own: React.ReactNode;
  reduced: boolean;
}) {
  const { db, toast } = useApp();
  const { t } = useT();
  const [mood, setMood] = useState<Mood | "all">("all");
  const [open, setOpen] = useState<StudioDesign | null>(null);
  // taken once: a couple trying others can still go back to the design they came with
  const [had] = useState(cfg);
  const designs = useMemo(() => designsFor(had.templateId).sort((a, b) => place(a) - place(b)), [had]);
  const classic = seedTemplates.find((x) => x.id === had.templateId);
  const panel = useRef<HTMLDivElement>(null);
  const from = useRef<string | null>(null);

  const back = () => setOpen(null);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") { if (open) back(); else onClose(); } };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open, onClose]);
  // back on the wall, the design just seen has the focus
  useEffect(() => {
    if (open) { from.current = open.id; return; }
    const seen = from.current && panel.current?.querySelector<HTMLElement>(`[data-id="${from.current}"]`);
    (seen || panel.current)?.focus();
  }, [open]);
  useEffect(() => {
    const was = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => { document.body.style.overflow = was; };
  }, []);

  const choose = (d: StudioDesign) => {
    // only the couple's own photo goes with them, never a classic design's stock one
    setCfg({ templateId: `${STUDIO_PREFIX}${d.id}`, colors: null, fontSerif: null, photo: isUploadedPhoto(cfg.photo) ? cfg.photo : null });
    playChime("place");
    toast(t("inv.toast.design", { name: d.name }), planAllows(db.plan, d) ? t("inv.s.clickNames") : t("inv.toast.tryIt", { plan: PLANS[d.plan].name }));
    onClose();
  };
  const isOn = (d: StudioDesign) => cfg.templateId === `${STUDIO_PREFIX}${d.id}`;
  const planOf = (d: StudioDesign) => (`${STUDIO_PREFIX}${d.id}` === FREE_STUDIO ? t("inv.wall.free") : PLANS[d.plan].name);
  const shown = designs.filter((d) => mood === "all" || moodOf(d.id) === mood);

  return (
    <motion.div ref={panel} tabIndex={-1} role="dialog" aria-modal="true" aria-label={open ? open.name : t("inv.wall.title")} className="pl-wall"
      initial={reduced ? { opacity: 0 } : { y: 40, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={reduced ? { opacity: 0 } : { y: 40, opacity: 0 }}
      transition={{ duration: 0.28, ease: [0.16, 1, 0.3, 1] }}>
      {/* the wall stays where it was scrolled to while a design is open over it */}
      <div className="pl-wall-in" {...(open ? { inert: "" } : {})}>
        <header className="pl-wall-top">
          <div className="min-w-0">
            <h2 className="font-display">{t("inv.wall.title")}</h2>
            <p>{t("inv.wall.sub", { n: designs.filter((d) => !d.retired).length })}</p>
          </div>
          <button type="button" onClick={onOwn} className="pl-quiet"><UploadCloud size={14} strokeWidth={1.6} /> {t("inv.useOwn")}</button>
        </header>
        <div className="pl-wall-moods no-scrollbar" role="group" aria-label={t("inv.showDesigns")}>
          {(["all", ...MOODS] as const).map((m) => (
            <button key={m} type="button" aria-pressed={mood === m} onClick={() => setMood(m)}>{t(`inv.mood.${m}`)}</button>
          ))}
        </div>
        {classic && mood === "all" && (
          <button type="button" className="pl-wall-had" aria-pressed={cfg.templateId === had.templateId} onClick={() => { setCfg({ templateId: had.templateId, colors: had.colors, fontSerif: had.fontSerif, photo: cfg.photo ?? had.photo }); onClose(); }}>
            <span className="tf-keep" style={{ background: classic.bg, color: classic.ink }} aria-hidden="true">M <em style={{ color: classic.accent }}>&amp;</em> T</span>
            <span><b>{classic.name}</b><small>{t("inv.wall.had")}</small></span>
          </button>
        )}
        {mood === "all" && own}
        <ul className="pl-wall-grid">
          {shown.map((d) => (
            <li key={d.id}>
              <button type="button" data-id={d.id} onClick={() => setOpen(d)} aria-current={isOn(d) || undefined}>
                <span className="pl-wall-pic">
                  {d.retired ? <span className="pl-wall-old" style={{ background: d.placeholder.from, color: d.placeholder.ink }}>{d.name}</span>
                    : <img src={picture("wall", d)} alt="" width={480} height={800} loading="lazy" decoding="async" />}
                  {isOn(d) && <span className="pl-wall-on"><Check size={13} strokeWidth={2} aria-hidden="true" /> {t("inv.wall.yours")}</span>}
                </span>
                <span className="pl-wall-name"><b>{d.name}</b><span>{planOf(d)}</span></span>
              </button>
            </li>
          ))}
        </ul>
      </div>
      <button type="button" onClick={onClose} aria-label={t("inv.closeX", { name: t("inv.wall.title") })} className={`pl-sheet-close pl-wall-close ${open ? "over" : ""}`}><X size={16} strokeWidth={1.6} /></button>
      {open && <Showroom designs={shown.length ? shown : designs} design={open} go={setOpen} back={back} on={isOn(open)} choose={() => choose(open)} planOf={planOf} />}
    </motion.div>
  );
}

/** one design over the whole screen: its live page, with the couple's own details, its opening included */
function Showroom({ designs, design, go, back, on, choose, planOf }: {
  designs: StudioDesign[]; design: StudioDesign; go: (d: StudioDesign) => void; back: () => void;
  on: boolean; choose: () => void; planOf: (d: StudioDesign) => string;
}) {
  const { db } = useApp();
  const { t } = useT();
  const strip = useRef<HTMLDivElement>(null);
  const first = useRef<HTMLButtonElement>(null);
  const [live, setLive] = useState<{ id: string; src: string } | null>(null);
  const [drawn, setDrawn] = useState<string | null>(null);
  const phone = useRef<HTMLDivElement>(null);
  const latest = useRef(db);
  latest.current = db;
  const at = Math.max(0, designs.findIndex((d) => d.id === design.id));
  const step = (n: number) => go(designs[(at + n + designs.length) % designs.length]);

  useEffect(() => { first.current?.focus(); }, []);
  // the live page is laid out 390 wide, like a phone, and drawn at the size of the frame
  useEffect(() => {
    const el = phone.current;
    if (!el || typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(() => el.style.setProperty("--w", String(el.clientWidth || 390)));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  // its picture is there at once; the page itself is fetched when they have stopped flicking past
  useEffect(() => {
    const w = window.setTimeout(() => setLive({ id: design.id, src: `${prepareTry(latest.current, design)}&k=${Date.now()}` }), 350);
    const s = strip.current, b = s?.querySelector<HTMLElement>(`[data-strip="${design.id}"]`);
    if (s && b) s.scrollTo?.({ left: b.offsetLeft - (s.clientWidth - b.offsetWidth) / 2 });
    return () => clearTimeout(w);
  }, [design]);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === "ArrowRight") step(1); if (e.key === "ArrowLeft") step(-1); };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  });
  const allowed = planAllows(db.plan, design);
  const plan = planOf(design);

  return (
    <div className="pl-show">
      {!design.retired && <img key={design.id} src={picture("wide", design)} alt="" className="pl-show-bg" />}
      <div ref={phone} className="pl-show-phone">
        {!design.retired && <img src={picture("wall", design)} alt="" />}
        {live?.id === design.id && (
          <iframe key={live.src} src={live.src} title={t("inv.frame", { name: design.name })} className={drawn === live.src ? "on" : ""} onLoad={() => setDrawn(live.src)} />
        )}
      </div>
      <div className="pl-show-say">
        <p className="pl-show-plan">{plan}</p>
        <h2 className="font-display">{design.name}</h2>
        {!design.retired && <p>{t(`ld.shelf.${design.id}`)}</p>}
        {!allowed && <p className="pl-show-try">{t("inv.wall.try", { plan })}</p>}
        <div className="pl-show-do">
          <button type="button" className="pl-show-use" onClick={on ? back : choose}>{on ? <><Check size={16} strokeWidth={2} aria-hidden="true" /> {t("inv.wall.using")}</> : t("inv.wall.use")}</button>
          <button type="button" className="pl-show-full" onClick={() => window.open(prepareTry(db, design), "twofold-design-try")}>{t("inv.wall.full")}</button>
        </div>
      </div>
      <button ref={first} type="button" className="pl-show-back" onClick={back}><ArrowLeft size={16} strokeWidth={1.6} aria-hidden="true" /> {t("inv.wall.back")}</button>
      {designs.length > 1 && (
        <div className="pl-show-row">
          <button type="button" onClick={() => step(-1)} aria-label={t("ld.wall.prev")}><ChevronLeft size={20} strokeWidth={1.6} /></button>
          <div ref={strip} className="pl-show-strip no-scrollbar" role="group" aria-label={t("ld.wall.pick")}>
            {designs.map((d) => (
              <button key={d.id} type="button" data-strip={d.id} aria-pressed={d.id === design.id} aria-label={d.name} title={d.name} onClick={() => go(d)}>
                {d.retired ? <span style={{ background: d.placeholder.from }} /> : <img src={picture("thumb", d)} alt="" width={64} height={88} />}
              </button>
            ))}
          </div>
          <button type="button" onClick={() => step(1)} aria-label={t("ld.wall.next")}><ChevronRight size={20} strokeWidth={1.6} /></button>
        </div>
      )}
    </div>
  );
}
