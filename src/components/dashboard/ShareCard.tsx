/**
 * Sharing the invitation: the link, the open-to-guests switch, the share buttons.
 */
import { useEffect, useState } from "react";
import { Check, Copy, Instagram, Link2, Lock, Mail, MessageCircle, Send } from "lucide-react";
import { fmtDate } from "../../lib/data";
import { useApp } from "../../lib/store";
import { PLANS, can } from "../../lib/plans";
import { guestLink } from "../../lib/links";
import { deletePhoto, isUploadedPhoto, linkPictureUrl } from "../../lib/api";
import { gatePlanName, sendGate, sendableNow } from "../../lib/sendGate";
import { playChime } from "../../lib/sound";
import { track } from "../../lib/report";
import { useT } from "../../lib/i18n";

/* ------------------------------ share link card ------------------------------ */

/**
 * The picture the link will show in WhatsApp or iMessage (api/invite-image.ts),
 * drawn from the wedding as saved. Asked for again a moment after anything it
 * draws changes, so the save lands first. Cloud weddings only: the demo and a
 * local preview have no server to draw it.
 */
function LinkPicture({ weddingId, drawn }: { weddingId: string; drawn: string }) {
  const { t } = useT();
  const [src, setSrc] = useState<string | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    const ask = new AbortController();
    const wait = setTimeout(async () => {
      const url = await linkPictureUrl(weddingId, ask.signal);
      if (ask.signal.aborted) { if (url) URL.revokeObjectURL(url); return; }
      if (url) setSrc(url);
      setFailed(!url);
    }, 1500);
    return () => { clearTimeout(wait); ask.abort(); };
  }, [weddingId, drawn]);
  // the picture in hand is let go when the next replaces it, and when the sheet closes
  useEffect(() => () => { if (src) URL.revokeObjectURL(src); }, [src]);

  if (failed && !src) return null;
  return (
    <figure className="m-0">
      <div className="relative aspect-[1200/630] w-full overflow-hidden rounded-[2px] border border-[rgb(237_227_207/.16)] bg-[rgb(237_227_207/.05)]">
        {src && <img src={src} alt={t("inv.linkPic.alt")} className="h-full w-full object-cover" />}
      </div>
      <figcaption className="mt-2 text-[12.5px] leading-snug text-[rgb(237_227_207/.62)]">{t("inv.linkPic")}</figcaption>
    </figure>
  );
}

export function ShareCard() {
  const { db, patch, toast, openUpgrade, mode, weddingId } = useApp();
  const { t } = useT();
  const shareKit = can(db.plan, "shareKit");
  const [copied, setCopied] = useState(false);
  // cloud links carry the real slug so any device lands on this couple's page;
  // demo has no slug, so its link opens the local sample guest page
  const slug = db.wedding.slug;
  const link = guestLink({ slug });
  const dateStr = fmtDate(db.wedding.date, { month: "long", day: "numeric", year: "numeric" });
  const messageFor = (src: string) =>
    t("inv.msg", { names: db.wedding.names, date: dateStr, venue: db.wedding.venue, link: guestLink({ slug, src }) });
  const message = messageFor("link");

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(link);
      setCopied(true);
      track("share_link");
      playChime("place");
      toast(t("inv.copied"), t("inv.copied.body"));
      setTimeout(() => setCopied(false), 2200);
    } catch {
      toast(t("inv.copyThis"), link, "info");
    }
  };

  const nativeShare = async () => {
    if (!navigator.share) { copy(); return; }
    try { await navigator.share({ title: t("inv.invited", { names: db.wedding.names }), text: message, url: link }); }
    catch { /* dismissed */ }
  };

  const channels = [
    { label: "WhatsApp", icon: MessageCircle, href: `https://wa.me/?text=${encodeURIComponent(messageFor("whatsapp"))}` },
    { label: "Instagram", icon: Instagram, href: "https://www.instagram.com/", copyFirst: true },
    { label: "Messenger", icon: Send, href: `https://www.facebook.com/dialog/send?link=${encodeURIComponent(guestLink({ slug, src: "messenger" }))}&app_id=140586622674265&redirect_uri=${encodeURIComponent(link)}` },
    { label: t("inv.ch.text"), icon: MessageCircle, href: `sms:?&body=${encodeURIComponent(messageFor("link"))}` },
    { label: t("inv.ch.email"), icon: Mail, href: `mailto:?subject=${encodeURIComponent(t("inv.invitedMail", { names: db.wedding.names }))}&body=${encodeURIComponent(messageFor("email"))}` },
  ];

  // what the link picture draws: when any of it changes, it is drawn again
  const w = db.wedding;
  const drawn = [w.names, w.partnerA, w.partnerB, w.date, w.venue, w.location, w.locale, db.plan, db.invitation.templateId].join("|");

  const open = db.invitation.live;
  // something the plan doesn't include yet is on the invitation: it isn't sent until it is
  const gate = sendGate(db);
  const sendWhatsIncluded = () => {
    const next = sendableNow(db);
    // an uploaded photo the plan doesn't show goes with it, so its file isn't left behind
    if (next.photo !== undefined && isUploadedPhoto(db.invitation.photo) && next.photo !== db.invitation.photo && mode === "cloud" && weddingId) {
      void deletePhoto(weddingId, db.invitation.photo).catch(() => {});
    }
    patch({ invitation: { ...db.invitation, ...next } });
    toast(t("inv.toast.ready"), t("inv.toast.ready.body"));
  };
  const toggleOpen = () => {
    if (gate && !open) { openUpgrade(gate.feature); return; }
    patch({ invitation: { ...db.invitation, live: !open } });
    toast(open ? t("inv.toast.closed") : t("inv.open"),
      open ? t("inv.toast.closed.body") : t("inv.toast.open.body"));
  };

  return (
    <section aria-label={t("inv.share.aria")} className="pl-share relative overflow-hidden rounded-[3px] bg-[var(--pl-onyx)] text-[var(--pl-ivory)] shadow-[0_24px_50px_-30px_rgb(0_0_0/.6)]">
      {/* one column: it lives in the 440px sheet, whatever the screen (a laptop two-column grid left the words 0px wide) */}
      <div className="relative grid gap-7 p-6 sm:p-8">
        <div className="min-w-0">
          <h2 className="font-display text-[28px] leading-[1.05] sm:text-[34px]">{t("inv.share.title")}</h2>
          <p className="mt-3 max-w-md text-[15px] leading-relaxed text-[rgb(237_227_207/.72)]">
            {t("inv.share.body")}
          </p>
          {/* 0011: an invitation is closed until the couple opens it, so a
              guessed address shows nothing of a wedding not yet shared */}
          <button type="button" role="switch" aria-checked={open} onClick={toggleOpen}
            className="mt-6 flex w-full max-w-md items-center gap-4 rounded-[2px] border border-[rgb(237_227_207/.16)] px-4 py-3.5 text-left transition hover:border-[rgb(237_227_207/.32)] cursor-pointer">
            <span className="pl-switch on-dark" aria-hidden="true" />
            <span className="min-w-0">
              <span className="block text-[15px]">{t("inv.open")}</span>
              <span className="mt-0.5 block text-[13px] leading-snug text-[rgb(237_227_207/.62)]">
                {open ? t("inv.open.on") : t("inv.open.off")}
              </span>
            </span>
          </button>
        </div>

        {gate ? (
        <div role="note" className="min-w-0 self-end rounded-[2px] border border-[rgb(201_168_106/.45)] p-5">
          <p className="font-display text-[24px] leading-tight">{t("inv.gate.ready")}</p>
          <p className="mt-2 text-[14.5px] leading-relaxed text-[rgb(237_227_207/.78)]">
            {t("inv.gate.uses", { what: gate.design ? t("inv.gate.design", { name: gate.design }) : t("inv.gate.look"), plan: gatePlanName(gate) })}
          </p>
          {open && <p className="mt-2 text-[13px] leading-snug text-[rgb(237_227_207/.62)]">{t("inv.gate.already")}</p>}
          <div className="mt-4 flex flex-wrap gap-2">
            <button type="button" onClick={() => openUpgrade(gate.feature)}
              className="inline-flex h-10 items-center rounded-[2px] bg-[var(--pl-gold)] px-4 text-[12px] font-medium uppercase tracking-[0.14em] text-[var(--pl-onyx)] transition hover:bg-[#d8b97c] cursor-pointer">
              {t("inv.gate.see", { plan: gatePlanName(gate) })}
            </button>
            <button type="button" onClick={sendWhatsIncluded}
              className="inline-flex h-10 items-center rounded-[2px] border border-[rgb(237_227_207/.3)] px-4 text-[13px] text-[var(--pl-ivory)] transition hover:border-[rgb(237_227_207/.55)] cursor-pointer">
              {t("inv.gate.useIncluded")}
            </button>
          </div>
        </div>
        ) : (
        <div className="min-w-0 self-end">
          {mode === "cloud" && weddingId && (
            <div className="mb-4">
              <LinkPicture weddingId={weddingId} drawn={drawn} />
            </div>
          )}
          <div className="flex items-center gap-2 rounded-[2px] border border-[rgb(237_227_207/.2)] bg-[rgb(237_227_207/.05)] p-1.5 pl-3.5">
            <Link2 size={14} strokeWidth={1.6} className="shrink-0 text-[var(--pl-gold)]" aria-hidden="true" />
            <span className="min-w-0 flex-1 truncate text-[14px] text-[rgb(237_227_207/.9)]" title={link}>{link.replace(/^https?:\/\//, "")}</span>
            <button onClick={copy}
              className="inline-flex h-10 shrink-0 items-center gap-1.5 rounded-[2px] bg-[var(--pl-gold)] px-4 text-[12px] font-medium uppercase tracking-[0.14em] text-[var(--pl-onyx)] transition hover:bg-[#d8b97c] cursor-pointer">
              {copied ? <Check size={14} strokeWidth={2} /> : <Copy size={14} strokeWidth={1.8} />} {copied ? t("inv.copiedShort") : t("inv.copy")}
            </button>
          </div>
          <div className="mt-3 flex flex-wrap gap-1.5">
            {channels.map((c) => (
              <a
                key={c.label}
                href={c.href}
                target={c.href.startsWith("http") ? "_blank" : undefined}
                rel="noreferrer"
                onClick={(e) => {
                  // the copy-link button stays free; channel sharing is the share kit
                  if (!shareKit) { e.preventDefault(); openUpgrade("shareKit"); return; }
                  if (c.copyFirst) copy();
                }}
                className="inline-flex h-10 items-center gap-1.5 rounded-full border border-[rgb(237_227_207/.2)] px-3.5 text-[13px] text-[rgb(237_227_207/.85)] transition hover:border-[rgb(237_227_207/.45)] hover:text-[var(--pl-ivory)]"
              >
                <c.icon size={14} strokeWidth={1.6} /> {c.label}
              </a>
            ))}
            {!shareKit && <span className="inline-flex h-10 items-center gap-1 px-1 text-[12.5px] text-[var(--pl-gold)]"><Lock size={11} strokeWidth={1.8} aria-hidden="true" /> {PLANS.celebration.name}</span>}
          </div>
          <button onClick={nativeShare} className="mt-3 text-[13.5px] text-[rgb(237_227_207/.75)] underline underline-offset-4 transition hover:text-[var(--pl-ivory)] cursor-pointer">
            {t("inv.shareSheet")}
          </button>
        </div>
        )}
      </div>
    </section>
  );
}
