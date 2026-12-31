import { useEffect } from "react";
import { Link } from "react-router-dom";
import { Logo } from "../components/ui";
import { spoken, useT } from "../lib/i18n";
import "./not-found.css";

/** The page for an address that doesn't exist: an empty place at a set table. */
export default function NotFound() {
  const { t, locale } = useT();
  useEffect(() => {
    // a reset link passes through here for a moment before AuthLinks moves on,
    // so give the title back rather than leaving "not found" on the next page
    const prev = document.title;
    document.title = t("nf.title");
    return () => { document.title = prev; };
  }, [t]);
  return (
    <div className="nf" lang={spoken(locale)}>
      <picture className="nf-pic">
        <source media="(min-aspect-ratio: 5/4)" srcSet="/images/empty-place-wide.webp" />
        <img src="/images/empty-place-tall.webp" alt="" draggable={false} />
      </picture>
      <header className="nf-logo">
        <Link to="/" aria-label={t("ld.nav.home")}><Logo dark /></Link>
      </header>
      <main>
        <div className="nf-side">
          <div className="nf-words">
            <h1 className="font-display">{t("nf.line")}</h1>
            <p>{t("nf.body")}</p>
          </div>
          <div className="nf-go">
            <Link to="/">{t("nf.back")}</Link>
            <Link to="/planner">{t("nf.planner")}</Link>
          </div>
        </div>
        <p className="nf-card font-display"><b>404</b><i>{t("nf.card")}</i></p>
      </main>
    </div>
  );
}
