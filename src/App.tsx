import React, { Suspense, useEffect, useState } from "react";
import { BrowserRouter, Navigate, Route, Routes, useLocation } from "react-router-dom";
import { LazyMotion, domAnimation } from "framer-motion";
import { AppProvider, useApp } from "./lib/store";
import { I18nProvider, browserLocale, loadLocale, useT } from "./lib/i18n";
import Home from "./pages/Home";
import { arrivedFromResetLink, arrivedFromSignupLink, arrivedWithLinkError } from "./lib/supabase";
import AuthLinks from "./components/AuthLinks";
import { ready } from "./lib/loading";
import CookieNotice from "./components/CookieNotice";
import { lazyPage } from "./lib/lazyPage";
import { foundingListOpen } from "./lib/plans";
import { useApplyTheme } from "./lib/theme";
import { ErrorBoundary, ToastHost } from "./components/ui";

/*
 * Only the landing page ships with the first download. Every other screen
 * arrives when it is opened: a guest gets the invitation, a visitor the
 * sign-in card, and the planner's pages come one at a time.
 */
/** a page that reads lines beyond the built-in English waits for them, so no key ever shows */
const withText = <T,>(page: Promise<T>, locale = "en-US") => Promise.all([page, loadLocale(locale)]).then(([m]) => m);
/** before anyone has signed in, the browser's language is all we know: it comes along, so nothing flashes in English */
const authPage = (name: "SignInPage" | "BeginPage" | "ForgottenPasswordPage" | "NewPasswordPage" | "FoundingPage") =>
  lazyPage(() => withText(import("./pages/Auth"), browserLocale()).then((m) => ({ default: m[name] })));
const GuestInvite = lazyPage(() => withText(import("./pages/GuestInvite")));
const NotFound = lazyPage(() => import("./pages/NotFound"));
const LegalPage = lazyPage(() => import("./pages/LegalPage"));
const SignInPage = authPage("SignInPage");
const BeginPage = authPage("BeginPage");
const ForgottenPasswordPage = authPage("ForgottenPasswordPage");
const NewPasswordPage = authPage("NewPasswordPage");
const FoundingPage = authPage("FoundingPage");
// the windows for paying and for setting up a wedding: fetched when they open, not with the first page
const UpgradeModal = lazyPage(() => import("./components/Checkout").then((m) => ({ default: m.UpgradeModal })));
const CheckoutModal = lazyPage(() => import("./components/Checkout").then((m) => ({ default: m.CheckoutModal })));
const CheckoutReturnGate = lazyPage(() => import("./components/Checkout").then((m) => ({ default: m.CheckoutReturnGate })));
const OnboardingModal = lazyPage(() => import("./components/Onboarding").then((m) => ({ default: m.OnboardingModal })));
const Shell = lazyPage(() => withText(import("./components/dashboard/Shell")));
const PlannerGate = lazyPage(() => import("./components/dashboard/PlannerGate"));
const Overview = lazyPage(() => import("./components/dashboard/Overview"));
const Guests = lazyPage(() => import("./components/dashboard/Guests"));
const Budget = lazyPage(() => import("./components/dashboard/Budget"));
const Timeline = lazyPage(() => import("./components/dashboard/Timeline"));
const Vendors = lazyPage(() => import("./components/dashboard/Vendors"));
const Seating = lazyPage(() => import("./components/dashboard/Seating"));
const Registry = lazyPage(() => import("./components/dashboard/Registry"));
const PageHub = lazyPage(() => import("./components/dashboard/PageHub"));

/** /planner/page?tab=… → /planner/invitation, keeping which tab was asked for */
function OldPageLink() {
  const { search } = useLocation();
  return <Navigate to={`/planner/invitation${search}`} replace />;
}

function ScrollToTop() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" as ScrollBehavior });
  }, [pathname]);
  return null;
}

function SkipLink() {
  const { t } = useT();
  return (
    <button
      onClick={() => {
        const main = document.querySelector("main");
        if (main instanceof HTMLElement) {
          main.tabIndex = -1;
          main.focus({ preventScroll: false });
          main.scrollIntoView();
        }
      }}
      className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-[100] focus:rounded-full focus:bg-ink focus:px-5 focus:py-3 focus:text-sm focus:font-medium focus:text-cream"
    >
      {t("ui.skip")}
    </button>
  );
}

/** /demo only makes sense when the app actually booted in demo mode. */
function DemoGate() {
  const { mode } = useApp();
  if (mode === "cloud") return <Navigate to="/planner" replace />;
  return <Shell />;
}

/** Pages for anyone, signed in or not (the landing, the 404): the browser's language. */
function Visitor({ children }: { children: React.ReactNode }) {
  return <I18nProvider locale={browserLocale()}>{children}</I18nProvider>;
}

/** The paying windows, mounted only while one is open (or on the way back from Stripe). */
function Purchases() {
  const { checkout, upgrade } = useApp();
  // read once: the gate takes ?checkout= off the address while it confirms the payment
  const [returning] = useState(() => new URLSearchParams(window.location.search).has("checkout"));
  return (
    <Suspense fallback={null}>
      {checkout && <CheckoutModal />}
      {upgrade && <UpgradeModal />}
      {/* confirms the entitlement after returning from Stripe (B2) */}
      {returning && <CheckoutReturnGate />}
    </Suspense>
  );
}

/** A signed-in account with no wedding yet sets one up. */
function Onboarding() {
  const { needsOnboarding } = useApp();
  return needsOnboarding ? <Suspense fallback={null}><OnboardingModal /></Suspense> : null;
}

/** The planner's light or dark look, off again on every other page. */
function PlannerLook() {
  useApplyTheme(useLocation().pathname);
  return null;
}

/** Binds the i18n dictionary to the wedding record's locale. */
function Localised({ children }: { children: React.ReactNode }) {
  const { db } = useApp();
  return <I18nProvider locale={db.wedding.locale}>{children}</I18nProvider>;
}

export default function App() {
  // the loading screen in index.html has been up since the first byte: the app has arrived
  useEffect(ready, []);
  return (
    <AppProvider>
      {/* the landing page's animations use m.* with only the features they need (about 15 KB less than motion.*); planner pages may still use motion.* */}
      <LazyMotion features={domAnimation}>
      <BrowserRouter>
        <ScrollToTop />
        <PlannerLook />
        <AuthLinks reset={arrivedFromResetLink} signup={arrivedFromSignupLink} linkError={arrivedWithLinkError} />
        <Localised><SkipLink /></Localised>
        <div className="ambient-mesh" aria-hidden="true" />
        <div className="grain-overlay" aria-hidden="true" />
        {/* a render crash anywhere below shows the styled fallback instead of
            a blank document — and is reported, never swallowed */}
        <ErrorBoundary>
          <Localised>
            {/* a slow one brings the loading screen (lazyPage, lib/loading.ts) */}
            <Suspense fallback={null}>
            <Routes>
              <Route path="/" element={<Visitor><Home /></Visitor>} />
              <Route path="/invite" element={<GuestInvite />} />
              <Route path="/privacy" element={<LegalPage doc="privacy" />} />
              <Route path="/terms" element={<LegalPage doc="terms" />} />
              <Route path="/refunds" element={<LegalPage doc="refunds" />} />
              <Route path="/cookies" element={<LegalPage doc="cookies" />} />
              <Route path="/sign-in" element={<SignInPage />} />
              <Route path="/begin" element={<BeginPage />} />
              <Route path="/forgotten-password" element={<ForgottenPasswordPage />} />
              <Route path="/new-password" element={<NewPasswordPage />} />
              {/* only while the founding list is switched on: it collects addresses */}
              {foundingListOpen() && <Route path="/founding" element={<FoundingPage />} />}
              {/* a page inside it, or the planner opens with nothing in the middle */}
              <Route path="/demo" element={<DemoGate />}>
                <Route index element={<Overview />} />
              </Route>
              <Route path="/planner" element={<PlannerGate />}>
                <Route index element={<Overview />} />
                <Route path="guests" element={<Guests />} />
                <Route path="budget" element={<Budget />} />
                <Route path="timeline" element={<Timeline />} />
                <Route path="vendors" element={<Vendors />} />
                <Route path="seating" element={<Seating />} />
                <Route path="registry" element={<Registry />} />
                <Route path="invitation" element={<PageHub />} />
                {/* the wedding page became the invitation (Oct 2026): old links still land */}
                <Route path="page" element={<OldPageLink />} />
                <Route path="*" element={<Overview />} />
              </Route>
              <Route path="*" element={<Visitor><NotFound /></Visitor>} />
            </Routes>
            </Suspense>
          </Localised>
        </ErrorBoundary>
        <Localised>
          <CookieNotice />
          <ToastHost />
          <Purchases />
        </Localised>
        <Onboarding />
      </BrowserRouter>
      </LazyMotion>
    </AppProvider>
  );
}
