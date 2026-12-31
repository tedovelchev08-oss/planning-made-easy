import { useEffect } from "react";
import Nav from "../components/marketing/Nav";
import { DesignGallery, Hero, HonestNotes, Together } from "../components/marketing/Landing";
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
        <Hero />
        <DesignGallery />
        <Together />
        <Pricing />
        <Stories />
        <HonestNotes />
        <FinalCta />
      </main>
      <Footer />
    </div>
  );
}
