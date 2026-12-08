/**
 * A couple's own design, uploaded as an image.
 */
import { useRef, useState } from "react";
import { UploadCloud } from "lucide-react";
import { useApp } from "../../lib/store";
import { uploadDesign } from "../../lib/api";
import { FEATURES, PLANS } from "../../lib/plans";
import { playChime } from "../../lib/sound";
import { Modal } from "../ui";
import { useT } from "../../lib/i18n";

/* ------------------------------ import designs ------------------------------ */

/** The image drawn at most 1400px on its longest side (which also drops its metadata). */
function drawSmaller(file: File): Promise<HTMLCanvasElement> {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      const max = 1400;
      const scale = Math.min(1, max / Math.max(img.width, img.height));
      const canvas = document.createElement("canvas");
      canvas.width = Math.round(img.width * scale);
      canvas.height = Math.round(img.height * scale);
      const c = canvas.getContext("2d");
      if (!c) { URL.revokeObjectURL(url); reject(new Error("no canvas")); return; }
      c.drawImage(img, 0, 0, canvas.width, canvas.height);
      URL.revokeObjectURL(url);
      resolve(canvas);
    };
    img.onerror = () => { URL.revokeObjectURL(url); reject(new Error("bad image")); };
    img.src = url;
  });
}

const toJpeg = (canvas: HTMLCanvasElement) => new Promise<Blob>((resolve, reject) =>
  canvas.toBlob((b) => (b ? resolve(b) : reject(new Error("no image"))), "image/jpeg", 0.85));

export function ImportDesignsModal({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { db, patch, toast, mode, weddingId } = useApp();
  const { t } = useT();
  const [dragOver, setDragOver] = useState(false);
  const [busy, setBusy] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const importFiles = async (files: FileList | File[]) => {
    const list = Array.from(files).filter((f) => f.type.startsWith("image/"));
    if (!list.length) { toast(t("inv.i.onlyImg"), t("inv.i.onlyImg.body"), "warn"); return; }
    setBusy(true);
    let used = db.customTemplates.reduce((s, c) => s + (c.dataUrl?.length ?? c.html?.length ?? 0), 0);
    const added: typeof db.customTemplates = [];
    for (const f of list) {
      if (used > 4 * 1024 * 1024) { toast(t("inv.i.full"), t("inv.i.full.body"), "warn"); break; }
      const pretty = f.name.replace(/\.[^.]+$/, "").replace(/[-_]+/g, " ").replace(/\b\w/g, (ch: string) => ch.toUpperCase()) || t("inv.i.myDesign");
      let canvas: HTMLCanvasElement;
      try { canvas = await drawSmaller(f); } catch { toast(t("inv.i.cantRead", { name: f.name }), undefined, "warn"); continue; }
      try {
        // a real plan stores the file and keeps its address; the demo keeps it in memory
        const dataUrl = mode === "cloud" && weddingId
          ? await uploadDesign(weddingId, await toJpeg(canvas))
          : canvas.toDataURL("image/jpeg", 0.85);
        used += dataUrl.length;
        added.push({ id: `ct-${Date.now()}-${added.length}`, name: pretty, dataUrl, html: null, addedAt: Date.now() });
      } catch { toast(t("inv.i.fail", { name: f.name }), undefined, "warn"); }
    }
    if (added.length) {
      patch({ customTemplates: [...added, ...db.customTemplates] });
      playChime("sparkle");
      toast(
        added.length === 1 ? t("inv.i.added1", { name: added[0].name }) : t("inv.i.addedN", { n: added.length }),
        t("inv.i.added.body"),
      );
    }
    setBusy(false);
  };

  return (
    <Modal open={open} onClose={onClose} label={t("inv.i.label")}>
      <div className="p-7 sm:p-8">
        <h2 className="font-display text-[30px] leading-none">{t("inv.useOwn")}</h2>
        <p className="mt-3 text-[14.5px] leading-relaxed text-[var(--pl-ink-2)]">
          {t("inv.i.body", { plan: PLANS[FEATURES.customDesigns.plan].name })}
        </p>

        <button
          onClick={() => inputRef.current?.click()}
          onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
          onDragLeave={() => setDragOver(false)}
          onDrop={(e) => { e.preventDefault(); setDragOver(false); void importFiles(e.dataTransfer.files); }}
          className={`mt-6 flex w-full cursor-pointer flex-col items-center gap-2.5 rounded-[3px] border border-dashed px-6 py-10 text-center transition ${dragOver ? "border-[var(--pl-gold)] bg-[rgb(201_168_106/.14)]" : "border-[rgb(28_26_23/.25)] hover:border-[var(--pl-bronze)]"}`}
        >
          <UploadCloud size={22} strokeWidth={1.4} className="text-[var(--pl-bronze)]" aria-hidden="true" />
          <span className="text-[15px]">{busy ? t("inv.i.reading") : dragOver ? t("inv.i.letGo") : t("inv.i.drop")}</span>
          <span className="text-[12.5px] text-[var(--pl-ink-2)]">{t("inv.i.types")}</span>
        </button>
        <input ref={inputRef} type="file" accept="image/*" multiple className="hidden" aria-label={t("inv.i.choose")}
          onChange={(e) => { if (e.target.files?.length) void importFiles(e.target.files); e.target.value = ""; }} />

        {db.customTemplates.length > 0 && (
          <p className="mt-4 text-center text-[13px] text-[var(--pl-ink-2)]">
            {t(db.customTemplates.length === 1 ? "inv.i.count1" : "inv.i.countN", { n: db.customTemplates.length })}
          </p>
        )}

        <div className="mt-7 flex justify-end">
          <button onClick={onClose} className="pl-act">{t("inv.done")}</button>
        </div>
      </div>
    </Modal>
  );
}
