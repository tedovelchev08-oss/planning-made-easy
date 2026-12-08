import { useEffect } from "react";
import Nav from "../components/marketing/Nav";
import { FoldHero, GuestSide, HonestNotes, InvitationShelf } from "../components/marketing/Landing";
import { Pricing, Stories } from "../components/marketing/Social";
import { FinalCta, Footer } from "../components/marketing/Closing";
import { spoken, useT } from "../lib/i18n";

export default function Home() {
  const { t, locale } = useT();
  useEffect(() => {
    document.title = t("ld.title");
  }, [t]);

  return (
    <div className="tf-land" lang={spoken(locale)}>
      <Nav />
      <main>
        <FoldHero />
        <InvitationShelf />
        <GuestSide />
        <Pricing />
        <Stories />
        <HonestNotes />
        <FinalCta />
      </main>
      <Footer />
    </div>
  );
}
