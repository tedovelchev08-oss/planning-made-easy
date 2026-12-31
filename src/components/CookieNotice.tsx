import { useEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { AnimatePresence, m } from "framer-motion";
import { usePrefersReducedMotion } from "../lib/hooks";
import { spoken, useT } from "../lib/i18n";

/**
 * A small, honest note about what Twofold stores (Block 20).
 *
 * Twofold sets no cookies and uses only storage it needs to work (see the
 * cookie policy), so there is nothing to accept or reject: this tells
 * visitors so, once, and remembers that they've seen it. It is not a
 * consent banner, and it must never become one that pretends there's a
 * choice. It doesn't say "no tracking" either: report.ts counts five steps
 * (signup to purchase).
 *
 * On a computer it is one bar across the whole width, and the home page's
 * gallery gives it its room (--notice-h), so it covers nothing there.
 *
 * In the visitor's language, also over the English landing page: it is where
 * most people meet it, and it is about their device.
 *
 * Not shown on a guest's invitation (/invite): that page is the couple's
 * design, and guests only answer an RSVP there.
 */
export const NOTICE_KEY = "luma.notice.cookies";

function seen(): boolean {
  try { return localStorage.getItem(NOTICE_KEY) === "1"; } catch { return false; }
}

export default function CookieNotice() {
  const { pathname } = useLocation();
  const { t, locale } = useT();
  const reduced = usePrefersReducedMotion();
  const [open, setOpen] = useState(false);

  // after the first paint, so it never competes with the page loading
  useEffect(() => {
    const timer = window.setTimeout(() => setOpen(!seen()), 600);
    return () => window.clearTimeout(timer);
  }, []);

  // it lies over the foot of the page: pages whose main button is down there
  // leave this much room (--notice-h), so it can be scrolled clear of the note
  const note = useRef<HTMLElement>(null);
  useEffect(() => {
    const root = document.documentElement;
    if (!open) return;
    const measure = () => root.style.setProperty("--notice-h", `${note.current?.offsetHeight ?? 0}px`);
    measure();
    window.addEventListener("resize", measure);
    return () => { window.removeEventListener("resize", measure); root.style.removeProperty("--notice-h"); };
  }, [open, locale, pathname]);

  const dismiss = () => {
    setOpen(false);
    try { localStorage.setItem(NOTICE_KEY, "1"); } catch { /* private mode: shown again next visit */ }
  };

  const inPlanner = pathname.startsWith("/planner") || pathname.startsWith("/demo");
  if (pathname.startsWith("/invite")) return null;

  return (
    <AnimatePresence>
      {open && (
        <m.aside
          ref={note}
          role="region"
          aria-label={t("cn.label")}
          lang={spoken(locale)}
          initial={reduced ? false : { opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          exit={reduced ? { opacity: 0 } : { opacity: 0, y: 16 }}
          transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1] }}
          className={`fixed left-4 right-4 z-[70] max-w-sm rounded-2xl border border-ink/10 bg-cream p-5 text-ink shadow-glass sm:left-5 sm:right-auto
            lg:inset-x-0 lg:flex lg:max-w-none lg:items-center lg:justify-center lg:gap-10 lg:rounded-none lg:border-x-0 lg:border-b-0 lg:px-10 lg:py-4
            ${inPlanner ? "bottom-[calc(5.5rem+env(safe-area-inset-bottom,0px))] lg:bottom-0" : "bottom-[calc(1rem+env(safe-area-inset-bottom,0px))] sm:bottom-5 lg:bottom-0"}`}
        >
          <p className="text-[0.88rem] leading-relaxed text-ink-2">
            <strong className="font-medium text-ink">{t("cn.lead")}</strong> {t("cn.body")}{" "}
            <Link to="/cookies" className="font-medium text-ink underline underline-offset-2">{t("cn.policy")}</Link>
          </p>
          <button
            type="button" onClick={dismiss}
            className="mt-4 w-full rounded-xl bg-act lg:mt-0 lg:w-auto lg:shrink-0 lg:px-12 py-2.5 text-[0.86rem] font-medium text-cream transition hover:bg-act/90 cursor-pointer"
          >
            {t("cn.ok")}
          </button>
        </m.aside>
      )}
    </AnimatePresence>
  );
}
