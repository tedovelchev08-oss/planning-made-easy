/**
 * The Luxe extras on the invitation: petals, shimmer, animated type, music.
 */
import { useRef, useState } from "react";
import { motion } from "framer-motion";
import { Check, Music, UploadCloud } from "lucide-react";
import { MUSIC_TRACKS } from "../../lib/data";
import { useApp } from "../../lib/store";
import { PLANS, formatPrice } from "../../lib/plans";
import { useCurrency } from "../../lib/currency";
import { MUSIC_TYPES, deleteMusic, musicFileProblem, uploadMusic } from "../../lib/api";
import { Panel } from "./Panel";
import { playChime } from "../../lib/sound";
import { PlanTag } from "../ui";
import { track } from "../../lib/report";
import { useT } from "../../lib/i18n";

/* ------------------------------ luxe studio ------------------------------ */

export function LuxeStudio({ cfg, setCfg, unlocked, songOnly = false }: {
  cfg: ReturnType<typeof useApp>["db"]["invitation"];
  setCfg: (p: Partial<ReturnType<typeof useApp>["db"]["invitation"]>) => void;
  unlocked: boolean;
  /** a studio design brings its own motion and tracks: only the couple's own song applies */
  songOnly?: boolean;
}) {
  const { toast, openUpgrade, mode, weddingId } = useApp();
  const { t } = useT();
  const [currency] = useCurrency();
  const fileRef = useRef<HTMLInputElement>(null);
  const motion = cfg.motion;
  const music = cfg.music;

  const [uploading, setUploading] = useState(false);
  const songName = (file: File) => file.name.replace(/\.[^.]+$/, "");

  /**
   * The song is stored as a file: media/<wedding>/music/<random>.<ext>. It used
   * to be held as a data URL and dropped on save (uploadUrl: null), so couples
   * heard it in preview and their guests never did.
   */
  const uploadTrack = async (file: File) => {
    const problem = musicFileProblem(file);
    if (problem) { toast(t("inv.cantUse"), problem, "warn"); return; }

    if (mode !== "cloud" || !weddingId) {
      // demo: nothing to store it in; play it here, and say it won't last
      setCfg({ music: { track: "upload", uploadName: songName(file), uploadUrl: URL.createObjectURL(file) } });
      toast(t("inv.song.demo"), t("inv.song.demo.body"), "info");
      return;
    }

    setUploading(true);
    const previous = music.uploadUrl;
    try {
      const url = await uploadMusic(weddingId, file);
      setCfg({ music: { track: "upload", uploadName: songName(file), uploadUrl: url } });
      playChime("sparkle");
      toast(t("inv.song.in"), t("inv.song.in.body", { name: songName(file) }));
      // the replaced song is no longer referenced anywhere: remove it
      if (previous && previous !== url) void deleteMusic(weddingId, previous).catch(() => {});
    } catch (err) {
      toast(t("inv.song.fail"), err instanceof Error ? err.message : t("inv.tryAgain"), "warn");
    } finally {
      setUploading(false);
    }
  };

  const removeTrack = async () => {
    const previous = music.uploadUrl;
    setCfg({ music: { track: "serene", uploadName: null, uploadUrl: null } });
    toast(t("inv.song.removed"), songOnly ? t("inv.song.removed.studio") : t("inv.song.removed.serene"), "info");
    if (mode === "cloud" && weddingId && previous) {
      await deleteMusic(weddingId, previous).catch(() => {
        toast(t("inv.song.old"), t("inv.song.old.body"), "warn");
      });
    }
  };

  const option = (on: boolean) =>
    `flex w-full items-center gap-3 rounded-[2px] border px-3.5 py-2.5 text-left transition disabled:cursor-not-allowed cursor-pointer ${on ? "border-[var(--pl-gold)] bg-[rgb(201_168_106/.12)]" : "border-[var(--pl-line)] hover:border-[rgb(28_26_23/.3)]"}`;

  const body = (
    <>
      {!songOnly && (
      <div>
        <p className="text-[13px] text-[rgb(28_26_23/.7)]">{t("inv.petals")}</p>
        <div className="pl-seg mt-2 flex w-full" role="group" aria-label={t("inv.petals")}>
          {(["off", "gentle", "lush"] as const).map((p) => (
            <button key={p} disabled={!unlocked} aria-pressed={motion.petals === p} onClick={() => { setCfg({ motion: { ...motion, petals: p } }); if (p !== "off") playChime("place"); }}
              className="flex-1 capitalize disabled:cursor-not-allowed">
              {t(`inv.petals.${p}`)}
            </button>
          ))}
        </div>
        <div className="mt-2">
          {([["shimmer", t("inv.shimmer")], ["type", t("inv.typeAnim")]] as const).map(([key, label]) => (
            <button key={key} disabled={!unlocked} onClick={() => setCfg({ motion: { ...motion, [key]: !motion[key] } })} aria-pressed={motion[key]}
              className="pl-row flex min-h-[46px] w-full items-center justify-between gap-3 py-2 text-left text-[14.5px] disabled:cursor-not-allowed cursor-pointer">
              {label}
              <span className="pl-switch" aria-hidden="true" />
            </button>
          ))}
        </div>
      </div>
      )}

      <div className={songOnly ? "" : "mt-5"}>
        <p className="text-[13px] text-[rgb(28_26_23/.7)]">{songOnly ? t("inv.ownSong") : t("inv.tool.music")}</p>
        <div className="mt-2 space-y-2">
          {!songOnly && MUSIC_TRACKS.map((tk) => (
            <button key={tk.id} disabled={!unlocked} aria-pressed={music.track === tk.id} onClick={() => { setCfg({ music: { ...music, track: tk.id } }); playChime("place"); }}
              className={option(music.track === tk.id)}>
              <Music size={15} strokeWidth={1.6} className={music.track === tk.id ? "text-[var(--pl-bronze)]" : "text-[var(--pl-ink-2)]"} aria-hidden="true" />
              <span className="min-w-0 flex-1">
                <span className="block text-[14.5px]">{tk.name}</span>
                <span className="block font-accent text-[15px] italic text-[var(--pl-ink-2)]">{t(`inv.mood.${tk.id}`)}</span>
              </span>
              {music.track === tk.id && <Check size={14} strokeWidth={2} className="text-[var(--pl-bronze)]" aria-hidden="true" />}
            </button>
          ))}
          <button disabled={!unlocked || uploading} aria-busy={uploading} onClick={() => fileRef.current?.click()}
            className={`${option(music.track === "upload")} border-dashed`}>
            <UploadCloud size={15} strokeWidth={1.6} className="text-[var(--pl-bronze)]" aria-hidden="true" />
            <span className="min-w-0 flex-1">
              <span className="block truncate text-[14.5px]">
                {uploading ? t("inv.uploading") : music.uploadUrl && music.uploadName ? `“${music.uploadName}”` : t("inv.uploadSong")}
              </span>
              <span className="block text-[12.5px] text-[var(--pl-ink-2)]">
                {music.uploadUrl ? t("inv.replaceSong") : t("inv.songTypes")}
              </span>
            </span>
          </button>
          {music.uploadUrl && (
            <button disabled={!unlocked || uploading} onClick={() => void removeTrack()} className="pl-link !text-[13px] disabled:cursor-not-allowed">
              {t("inv.removeSong")}
            </button>
          )}
          <input ref={fileRef} type="file" accept={Object.keys(MUSIC_TYPES).join(",")} className="hidden" aria-label={t("inv.uploadTrack")}
            onChange={(e) => { const f = e.target.files?.[0]; if (f) void uploadTrack(f); e.target.value = ""; }} />
        </div>
      </div>
    </>
  );

  return (
    <Panel title={songOnly ? t("inv.ownSong") : t("inv.musicMotion")} aside={unlocked ? undefined : <PlanTag plan="luxe" />}>
      <div className={unlocked ? "" : "pointer-events-none opacity-55"} aria-disabled={!unlocked || undefined}>{body}</div>
      {!unlocked ? (
        <div className="mt-5 border-t border-[var(--pl-line)] pt-4">
          <p className="text-[14px] leading-snug">{t("inv.luxeBody", { plan: PLANS.luxe.name })}</p>
          <button onClick={() => openUpgrade("motion")} className="pl-act mt-3 w-full">
            {t("inv.once", { plan: PLANS.luxe.name, price: formatPrice(PLANS.luxe.price, currency) })}
          </button>
        </div>
      ) : (
        <p className="mt-4 text-[13px] text-[var(--pl-ink-2)]">{t("inv.heard")}</p>
      )}
    </Panel>
  );
}
