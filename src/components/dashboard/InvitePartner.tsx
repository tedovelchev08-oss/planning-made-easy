import React, { useState } from "react";
import { Check, Copy, MessageCircle } from "lucide-react";
import { useApp } from "../../lib/store";
import { useT } from "../../lib/i18n";
import { siteUrl } from "../../lib/links";

/**
 * Sharing the plan with your partner. The server only notes their address: the
 * plan becomes theirs when they sign up with it, and nothing is emailed. So the
 * couple is told that, and handed the message to send themselves.
 * `invited` lives in the Shell, so closing the menu doesn't lose the message.
 */
export default function InvitePartner({ invited, onInvited }: { invited: string; onInvited: (email: string) => void }) {
  const { invitePartner, toast } = useApp();
  const { t } = useT();
  const [email, setEmail] = useState("");
  const [busy, setBusy] = useState(false);
  const [copied, setCopied] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const address = email.trim();
    setBusy(true);
    try {
      await invitePartner(address);
      setEmail("");
      onInvited(address);
    } catch (err) {
      toast(t("pl.inviteFailed"), (err as Error).message, "warn");
    } finally {
      setBusy(false);
    }
  };

  const message = t("pl.invite.message", { email: invited, link: `${siteUrl()}/begin` });
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(message);
      setCopied(true);
      setTimeout(() => setCopied(false), 2200);
    } catch {
      toast(t("pl.invite.copyThis"), message, "info");
    }
  };

  return (
    <div className="border-t border-ink/8 px-4 py-3.5">
      <p className="text-[13px] font-medium text-ink-2">{t("pl.invite.title")}</p>
      {invited ? (
        <>
          <p role="status" className="mt-2 break-words text-[13px] leading-snug text-ink-2">{t("pl.invite.tell", { email: invited })}</p>
          <p className="mt-2.5 break-words border-l border-ink/20 pl-3 text-[13px] leading-snug text-ink">{message}</p>
          <a
            href={`https://wa.me/?text=${encodeURIComponent(message)}`} target="_blank" rel="noopener noreferrer"
            className="mt-3 flex min-h-11 items-center justify-center gap-2 rounded-[2px] bg-ink px-3 text-[13px] font-medium text-cream transition hover:bg-ink/85"
          >
            <MessageCircle size={15} aria-hidden="true" /> {t("pl.invite.whatsapp")}
          </a>
          <button
            type="button" onClick={copy}
            className="mt-2 flex min-h-11 w-full items-center justify-center gap-2 rounded-[2px] border border-ink/25 px-3 text-[13px] font-medium text-ink transition hover:border-ink/50 cursor-pointer"
          >
            {copied ? <Check size={15} aria-hidden="true" /> : <Copy size={15} aria-hidden="true" />}
            {copied ? t("pl.invite.copied") : t("pl.invite.copy")}
          </button>
          <button type="button" onClick={() => onInvited("")} className="mt-1 min-h-11 w-full text-[13px] text-ink-2 underline underline-offset-4 cursor-pointer">
            {t("pl.invite.other")}
          </button>
        </>
      ) : (
        <form onSubmit={submit} className="mt-2 flex gap-1.5">
          <input
            type="email" required value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder={t("pl.invite.ph")}
            aria-label={t("pl.invite.email")}
            className="w-full min-w-0 rounded-xl border border-ink/12 bg-white/80 px-3 py-2 text-[0.78rem] placeholder:text-ink-mute/60 focus:border-gold/60 focus:outline-none"
          />
          <button
            type="submit" disabled={busy}
            className="shrink-0 rounded-full bg-ink px-3.5 py-2 text-[0.72rem] font-medium text-cream transition hover:bg-ink/85 disabled:opacity-50 cursor-pointer"
          >
            {busy ? "…" : t("pl.invite.send")}
          </button>
        </form>
      )}
    </div>
  );
}
