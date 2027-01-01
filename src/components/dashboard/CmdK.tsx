import React, { useEffect, useMemo, useRef, useState } from "react";
import { gatePlanName, sendGate } from "../../lib/sendGate";
import { useNavigate } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { createPortal } from "react-dom";
import {
  Armchair, BellRing, Check, Clock3, CornerDownLeft, ExternalLink, Gift, Mail,
  LayoutDashboard, Link2, Search, Store, Users, Wallet,
} from "lucide-react";
import { useApp } from "../../lib/store";
import { guestLink } from "../../lib/links";
import { go } from "../../lib/go";
import { VENDOR_CATEGORIES } from "../../lib/data";
import { mealName as nameOfMeal } from "../../lib/menu";
import { useT } from "../../lib/i18n";
import { playChime } from "../../lib/sound";

interface Item {
  id: string;
  group: string;
  label: string;
  hint?: string;
  icon: React.ReactNode;
  run: () => void;
}

const MODULES: { path: string; key: string; icon: React.ReactNode }[] = [
  { path: "/planner", key: "nav.dashboard", icon: <LayoutDashboard size={15} /> },
  { path: "/planner/guests", key: "nav.guests", icon: <Users size={15} /> },
  { path: "/planner/budget", key: "nav.budget", icon: <Wallet size={15} /> },
  { path: "/planner/timeline", key: "nav.timeline", icon: <Clock3 size={15} /> },
  { path: "/planner/vendors", key: "nav.vendors", icon: <Store size={15} /> },
  { path: "/planner/seating", key: "nav.seating", icon: <Armchair size={15} /> },
  { path: "/planner/registry", key: "nav.registry", icon: <Gift size={15} /> },
  { path: "/planner/invitation", key: "nav.page", icon: <Mail size={15} /> },
];

export default function CmdK({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { db, setDb, toast } = useApp();
  const { t } = useT();
  const navigate = useNavigate();
  const [q, setQ] = useState("");
  const [active, setActive] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (open) {
      setQ("");
      setActive(0);
      const timer = window.setTimeout(() => inputRef.current?.focus(), 60);
      return () => window.clearTimeout(timer);
    }
  }, [open]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  const ql = q.trim().toLowerCase();

  const items = useMemo<Item[]>(() => {
    const nav = (to: string) => () => { navigate(to); onClose(); };
    const link = guestLink({ slug: db.wedding.slug });
    const out: Item[] = [];
    // stored in English, shown in the couple's language
    const rsvpName = { confirmed: t("inv.one.coming"), pending: t("gu.waiting"), declined: t("inv.one.cant") };
    const mealName = (m: string | null | undefined) => nameOfMeal(m, t);
    const catName = (c: string) => (VENDOR_CATEGORIES.includes(c) ? t(`vc.${VENDOR_CATEGORIES.indexOf(c)}`) : c);

    // quick actions — always useful
    const actions: Item[] = [
      {
        id: "a-link", group: t("ck.actions"), label: t("ck.copy"), hint: link.replace("https://", ""), icon: <Link2 size={15} />,
        run: () => {
          const gate = sendGate(db);
          if (gate) { toast(t("pl.notReady"), t("pl.notReady.body", { what: gate.design ? t("inv.gate.design", { name: gate.design }) : t("inv.gate.look"), plan: gatePlanName(gate) }), "info"); onClose(); return; }
          navigator.clipboard?.writeText(link).then(
            () => toast(t("pl.linkCopied"), t("pl.linkCopied.body"), "info"),
            () => toast(t("pl.yourLink"), link, "info"),
          );
          onClose();
        },
      },
      { id: "a-guest", group: t("ck.actions"), label: t("ck.guestPage"), hint: t("ck.guestPage.hint"), icon: <ExternalLink size={15} />, run: () => { go("/invite"); onClose(); } },
      { id: "a-rsvps", group: t("ck.actions"), label: t("ck.rsvps"), hint: t("ck.rsvps.hint"), icon: <BellRing size={15} />, run: nav("/planner/invitation?tab=replies") },
    ];
    out.push(...actions.filter((a) => !ql || a.label.toLowerCase().includes(ql)));

    // modules
    out.push(...MODULES.filter((m) => !ql || t(m.key).toLowerCase().includes(ql)).map((m) => ({
      id: `m-${m.path}`, group: t("ck.jump"), label: t(m.key), icon: m.icon, run: nav(m.path),
    })));

    // complete a task without leaving the keyboard
    if (ql) {
      out.push(...db.tasks.filter((x) => !x.done && x.title.toLowerCase().includes(ql)).slice(0, 4).map((task) => ({
        id: `t-${task.id}`, group: t("ck.tasks"), label: t("ck.complete", { task: task.title }), icon: <Check size={15} />,
        run: () => {
          setDb((d) => ({ ...d, tasks: d.tasks.map((x) => (x.id === task.id ? { ...x, done: true } : x)) }));
          playChime("done");
          toast(t("ck.completed"), task.title);
          onClose();
        },
      })));

      // guests — jump to the list with the search pre-filled
      out.push(...db.guests.filter((g) => g.name.toLowerCase().includes(ql)).slice(0, 5).map((g) => ({
        id: `g-${g.id}`, group: t("pl.page.guests"), label: g.name, hint: `${rsvpName[g.rsvp]}${g.meal ? ` · ${mealName(g.meal)}` : ""}`, icon: <Users size={15} />,
        run: () => {
          window.dispatchEvent(new CustomEvent("luma:guest-focus", { detail: g.name }));
          navigate("/planner/guests");
          onClose();
        },
      })));

      // vendors
      out.push(...db.vendors.filter((v) => (v.company + " " + catName(v.category)).toLowerCase().includes(ql)).slice(0, 4).map((v) => ({
        id: `v-${v.id}`, group: t("nav.vendors"), label: v.company, hint: `${catName(v.category)} · ${t(`vn.st.${v.status}`)}`, icon: <Store size={15} />,
        run: () => {
          window.dispatchEvent(new CustomEvent("luma:vendor-focus", { detail: v.company }));
          navigate("/planner/vendors");
          onClose();
        },
      })));
    }

    return out;
  }, [ql, db, navigate, onClose, setDb, toast, t]);

  useEffect(() => setActive(0), [ql]);

  useEffect(() => {
    const el = listRef.current?.querySelector<HTMLElement>(`[data-idx="${active}"]`);
    el?.scrollIntoView({ block: "nearest" });
  }, [active]);

  const onInputKey = (e: React.KeyboardEvent) => {
    if (e.key === "ArrowDown") { e.preventDefault(); setActive((a) => Math.min(items.length - 1, a + 1)); }
    else if (e.key === "ArrowUp") { e.preventDefault(); setActive((a) => Math.max(0, a - 1)); }
    else if (e.key === "Enter" && items[active]) { e.preventDefault(); items[active].run(); }
  };

  let lastGroup = "";

  return createPortal(
    <AnimatePresence>
      {open && (
        <motion.div className="fixed inset-0 z-[85]" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0, pointerEvents: "none" }}>
          <button className="absolute inset-0 cursor-default bg-onyx/40 backdrop-blur-[3px]" onClick={onClose} aria-label={t("ck.close")} />
          <motion.div
            initial={{ opacity: 0, y: -18, scale: 0.98 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: -12, scale: 0.98 }}
            transition={{ type: "spring", stiffness: 380, damping: 32 }}
            className="absolute left-1/2 top-[12vh] w-[min(94vw,620px)] -translate-x-1/2 overflow-hidden rounded-[1.4rem] border border-lit/70 bg-cream/95 shadow-glass backdrop-blur-2xl"
            role="dialog" aria-modal="true" aria-label={t("ck.label")}
          >
            <div className="flex items-center gap-3 border-b border-ink/8 px-5 py-4">
              <Search size={17} className="shrink-0 text-gold-deep" />
              <input
                ref={inputRef}
                value={q}
                onChange={(e) => setQ(e.target.value)}
                onKeyDown={onInputKey}
                placeholder={t("ck.ph")}
                className="w-full bg-transparent text-[0.95rem] text-ink placeholder:text-ink-mute/70 focus:outline-none"
                aria-label={t("ck.field")}
              />
              <kbd className="hidden shrink-0 rounded-md border border-ink/15 px-1.5 py-0.5 text-[0.62rem] font-medium text-ink-mute sm:block">{t("ck.esc")}</kbd>
            </div>

            <div ref={listRef} className="max-h-[52vh] overflow-y-auto p-2">
              {items.length === 0 && (
                <p className="px-4 py-8 text-center text-[0.85rem] font-medium text-ink-mute">
                  {t("ck.none", { q })}
                </p>
              )}
              {items.map((it, i) => {
                const showGroup = it.group !== lastGroup;
                lastGroup = it.group;
                return (
                  <React.Fragment key={it.id}>
                    {showGroup && (
                      <p className="px-3 pb-1 pt-2.5 text-[0.6rem] font-medium uppercase tracking-[0.2em] text-ink-mute">{it.group}</p>
                    )}
                    <button
                      data-idx={i}
                      onClick={it.run}
                      onMouseEnter={() => setActive(i)}
                      className={`flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left transition-colors cursor-pointer ${i === active ? "bg-act text-cream" : "text-ink hover:bg-ink/5"}`}
                    >
                      <span className={i === active ? "text-gold" : "text-gold-deep"}>{it.icon}</span>
                      <span className="min-w-0 flex-1">
                        <span className="block truncate text-[0.88rem] font-medium">{it.label}</span>
                        {it.hint && <span className={`block truncate text-[0.68rem] font-medium ${i === active ? "text-cream/60" : "text-ink-mute"}`}>{it.hint}</span>}
                      </span>
                      {i === active && <CornerDownLeft size={13} className="shrink-0 text-cream/60" />}
                    </button>
                  </React.Fragment>
                );
              })}
            </div>

            <div className="flex items-center gap-4 border-t border-ink/8 px-5 py-2.5 text-[0.62rem] font-medium uppercase tracking-[0.14em] text-ink-mute">
              <span>{t("ck.navigate")}</span>
              <span>{t("ck.open")}</span>
              <span className="ml-auto normal-case tracking-normal">{t("ck.escClose")}</span>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>,
    document.body,
  );
}
