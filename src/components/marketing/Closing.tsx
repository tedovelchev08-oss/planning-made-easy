import React, { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { ArrowRight, Send } from "lucide-react";
import { Logo } from "../ui";
import { useApp } from "../../lib/store";
import { SUPPORT_EMAIL } from "../../lib/links";
import { useT } from "../../lib/i18n";

/* ------------------------------ final CTA ------------------------------ */

export function FinalCta() {
  const [email, setEmail] = useState("");
  const [error, setError] = useState<string | null>(null);
  const { startSignup } = useApp();
  const { t } = useT();

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.includes("@") || email.length < 5) {
      setError(t("ld.cta.bad"));
      return;
    }
    setError(null);
    // This box used to say "you're on the list — a welcome is on its way",
    // but the address went nowhere. Now it starts a real account with it.
    startSignup(email.trim());
  };

  return (
    <section className="relative isolate overflow-hidden bg-[#6b2f46] px-5 py-32 text-center text-white sm:px-8 sm:py-48">
      <picture aria-hidden="true">
        <source media="(min-width: 700px)" srcSet="/designs/paradise/assets/end-wide.webp" />
        <img src="/designs/paradise/assets/end-tall.webp" alt="" loading="lazy" className="absolute inset-0 -z-10 h-full w-full object-cover" />
      </picture>
      <div className="absolute inset-0 -z-10 bg-[linear-gradient(rgb(60_20_40/.35),rgb(60_20_40/.6))]" aria-hidden="true" />
      <h2 className="text-center font-display !not-italic !font-light text-[clamp(38px,8vw,72px)] leading-[1.02] [text-shadow:0_2px_26px_rgb(60_20_40/.6)]">
        {t("ld.cta.a")} <em className="block text-[#ffe9bd]">{t("ld.cta.b")}</em>
      </h2>
      <div className="mx-auto mt-10 max-w-lg" aria-live="polite">
        <form onSubmit={submit} className="flex flex-col gap-3 sm:flex-row sm:items-stretch">
          <label htmlFor="cta-email" className="sr-only">{t("ld.cta.email")}</label>
          <input
            id="cta-email" type="email" value={email}
            onChange={(e) => { setEmail(e.target.value); if (error) setError(null); }}
            aria-invalid={!!error}
            aria-describedby={error ? "cta-email-error" : undefined}
            placeholder="you@example.com"
            className={`w-full flex-1 rounded-[2px] border bg-white px-5 py-4 text-[16px] text-[#1c1a17] placeholder:text-taupe focus:outline-none focus:ring-2 focus:ring-gold/40 ${
              error ? "border-gold-deep" : "border-[#d8cebb] focus:border-gold-deep"
            }`}
          />
          <button type="submit" className="group inline-flex items-center justify-center gap-2 rounded-[2px] bg-onyx px-7 py-4 text-[12px] font-medium uppercase tracking-[0.2em] text-ivory transition-colors duration-300 hover:bg-[#2a2621] cursor-pointer">
            {t("ld.cta.go")}
            <ArrowRight size={15} className="transition-transform group-hover:translate-x-1" aria-hidden="true" />
          </button>
        </form>
        {error && (
          <p id="cta-email-error" role="alert" className="mt-3 text-[15px] text-white">
            {error}
          </p>
        )}
        <p className="mt-4 text-[15px] text-white">{t("ld.cta.note")}</p>
      </div>
    </section>
  );
}

/* ------------------------------ footer ------------------------------ */

export function Footer() {
  const navigate = useNavigate();
  const location = useLocation();
  const { toast } = useApp();
  const { t } = useT();

  const go = (id: string) => {
    if (location.pathname !== "/") {
      navigate("/");
      setTimeout(() => document.getElementById(id)?.scrollIntoView({ behavior: "smooth" }), 380);
    } else document.getElementById(id)?.scrollIntoView({ behavior: "smooth" });
  };

  const links: { label: string; onClick: () => void }[] = [
    { label: t("ld.nav.invitations"), onClick: () => go("invitations") },
    { label: t("ld.nav.pricing"), onClick: () => go("pricing") },
    { label: t("ld.foot.support"), onClick: () => toast(t("ld.foot.here"), t("ld.foot.here.body", { email: SUPPORT_EMAIL }), "info") },
    { label: t("ld.foot.privacy"), onClick: () => navigate("/privacy") },
    { label: t("ld.foot.terms"), onClick: () => navigate("/terms") },
    { label: t("ld.foot.refunds"), onClick: () => navigate("/refunds") },
    { label: t("ld.foot.cookies"), onClick: () => navigate("/cookies") },
  ];

  return (
    <footer className="border-t border-[#3a342b] bg-onyx text-ivory">
      <div className="mx-auto flex max-w-7xl flex-col items-center gap-8 px-6 py-14 sm:px-8 md:flex-row md:justify-between">
        <div className="flex flex-col items-center gap-3 md:items-start">
          <Logo dark />
          <p className="flex items-center gap-1.5 font-display text-small italic text-cream/50">
            {t("ld.hero.a")} {t("ld.hero.b")}
          </p>
        </div>

        <nav className="flex flex-wrap items-center justify-center gap-x-7 gap-y-3" aria-label={t("ld.foot.label")}>
          {links.map((l) => (
            <button key={l.label} onClick={l.onClick} className="text-small text-ivory/60 transition hover:text-ivory cursor-pointer">
              {l.label}
            </button>
          ))}
          <span className="hidden text-cream/20 md:inline">·</span>
          <button onClick={() => navigate("/planner")} className="inline-flex items-center gap-1.5 rounded-[2px] border border-champagne/50 px-4 py-2.5 text-[11px] uppercase tracking-[0.2em] text-champagne transition hover:bg-champagne hover:text-onyx cursor-pointer">
            <Send size={12} /> {t("ld.nav.open")}
          </button>
        </nav>
      </div>
      <div className="border-t border-cream/10">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-2 px-6 py-5 text-caption font-medium text-cream/35 sm:px-8 md:flex-row">
          <span>{t("ld.foot.rights")}</span>
          <span className="font-display italic text-cream/45">{t("ld.foot.slow")}</span>
        </div>
      </div>
    </footer>
  );
}
