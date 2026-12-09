import React, { useEffect, useState } from "react";
import { Check, Copy, MessageCircle } from "lucide-react";
import { useApp } from "../../lib/store";
import { useT } from "../../lib/i18n";
import { siteUrl } from "../../lib/links";
import { joinedPartners, pendingInvites, removePartner, withdrawInvite } from "../../lib/api";

/**
 * Sharing the plan with your partner. The server only notes their address: the
 * plan becomes theirs when they sign up with it, and nothing is emailed. So the
 * couple is told that, and handed the message to send themselves. Until then an
 * address can be removed: whoever owns a mistyped one could otherwise join.
 * Once someone has joined, the owner can take them off the plan again.
 */
export default function InvitePartner({ weddingId }: { weddingId: string }) {
  const { invitePartner, toast } = useApp();
  const { t } = useT();
  const [invites, setInvites] = useState<string[] | null>(null); // newest first; null while asking
  const [adding, setAdding] = useState(false);
  const [email, setEmail] = useState("");
  const [busy, setBusy] = useState(false);
  const [copied, setCopied] = useState(false);
  const [joined, setJoined] = useState<string[]>([]);
  const [confirming, setConfirming] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    pendingInvites(weddingId)
      .then((list) => { if (alive) setInvites(list); })
      .catch(() => { if (alive) setInvites([]); }); // offline: the form still says why if it can't save
    joinedPartners(weddingId)
      .then((list) => { if (alive) setJoined(list); })
      .catch(() => { /* not the owner, or offline: nothing to list */ });
    return () => { alive = false; };
  }, [weddingId]);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const address = email.trim().toLowerCase(); // as the server keeps it
    setBusy(true);
    try {
      await invitePartner(address);
      setInvites((list) => [address, ...(list ?? []).filter((x) => x !== address)]);
      setEmail("");
      setAdding(false);
    } catch (err) {
      toast(t("pl.inviteFailed"), (err as Error).message, "warn");
    } finally {
      setBusy(false);
    }
  };

  const remove = async (address: string) => {
    setBusy(true);
    try {
      const gone = await withdrawInvite(weddingId, address);
      setInvites((list) => (list ?? []).filter((x) => x !== address));
      if (gone) toast(t("pl.invite.removed"), t("pl.invite.removed.body", { email: address }));
      else {
        toast(t("pl.invite.joined"), t("pl.invite.joined.body", { email: address }), "warn");
        setJoined((list) => (list.includes(address) ? list : [address, ...list]));
      }
    } catch (err) {
      toast(t("pl.invite.removeFailed"), (err as Error).message, "warn");
    } finally {
      setBusy(false);
    }
  };

  const takeOff = async (address: string) => {
    setBusy(true);
    try {
      await removePartner(weddingId, address);
      setJoined((list) => list.filter((x) => x !== address));
      setConfirming(null);
      toast(t("pl.partner.removed"), t("pl.partner.removed.body", { email: address }));
    } catch (err) {
      toast(t("pl.partner.removeFailed"), (err as Error).message, "warn");
    } finally {
      setBusy(false);
    }
  };

  const message = t("pl.invite.message", { email: invites?.[0] ?? "", link: `${siteUrl()}/begin` });
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(message);
      setCopied(true);
      setTimeout(() => setCopied(false), 2200);
    } catch {
      toast(t("pl.invite.copyThis"), message, "info");
    }
  };

  if (!invites) return null;
  return (
    <div className="border-t border-ink/8 px-4 py-3.5">
      {joined.length > 0 && (
        <div className="mb-3">
          <p className="text-[13px] font-medium text-ink-2">{t("pl.partner.joined")}</p>
          <ul className="mt-1">
            {joined.map((address) => (
              <li key={address}>
                <div className="flex items-center justify-between gap-3">
                  <span className="min-w-0 break-words text-[13px] leading-snug text-ink">{address}</span>
                  {confirming !== address && (
                    <button
                      type="button" disabled={busy} onClick={() => setConfirming(address)} aria-label={t("pl.partner.removeFor", { email: address })}
                      className="min-h-11 shrink-0 text-[13px] text-ink-2 underline underline-offset-4 transition hover:text-ink disabled:opacity-50 cursor-pointer"
                    >
                      {t("pl.partner.remove")}
                    </button>
                  )}
                </div>
                {confirming === address && (
                  <div className="mb-1">
                    <p role="alert" className="text-[13px] leading-snug text-ink-2">{t("pl.partner.confirm", { email: address })}</p>
                    <div className="mt-1.5 flex gap-2">
                      <button
                        type="button" disabled={busy} onClick={() => void takeOff(address)}
                        className="min-h-11 flex-1 rounded-[2px] bg-ink px-3 text-[13px] font-medium text-cream transition hover:bg-ink/85 disabled:opacity-50 cursor-pointer"
                      >
                        {t("pl.partner.confirmYes")}
                      </button>
                      <button
                        type="button" disabled={busy} onClick={() => setConfirming(null)}
                        className="min-h-11 flex-1 rounded-[2px] border border-ink/25 px-3 text-[13px] font-medium text-ink transition hover:border-ink/50 cursor-pointer"
                      >
                        {t("pl.partner.keep")}
                      </button>
                    </div>
                  </div>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}
      <p className="text-[13px] font-medium text-ink-2">{t("pl.invite.title")}</p>
      {invites.length > 0 && (
        <ul className="mt-1">
          {invites.map((address) => (
            <li key={address} className="flex items-center justify-between gap-3">
              <span className="min-w-0 break-words text-[13px] leading-snug text-ink">{address}</span>
              <button
                type="button" disabled={busy} onClick={() => void remove(address)} aria-label={t("pl.invite.removeFor", { email: address })}
                className="min-h-11 shrink-0 text-[13px] text-ink-2 underline underline-offset-4 transition hover:text-ink disabled:opacity-50 cursor-pointer"
              >
                {t("pl.invite.remove")}
              </button>
            </li>
          ))}
        </ul>
      )}
      {invites.length > 0 && !adding ? (
        <>
          <p role="status" className="mt-1 text-[13px] leading-snug text-ink-2">{t("pl.invite.tell")}</p>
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
          <button type="button" onClick={() => setAdding(true)} className="mt-1 min-h-11 w-full text-[13px] text-ink-2 underline underline-offset-4 cursor-pointer">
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
