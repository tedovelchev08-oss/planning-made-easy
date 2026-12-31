import { describe, it, expect, vi, beforeEach } from "vitest";
import { act, render, screen, fireEvent } from "@testing-library/react";
import React, { useState } from "react";
import type { Db, InvitationConfig } from "../../lib/store";
import { invitationToRow } from "../../lib/api";

/**
 * Block 18b: choosing one of the owner's own designs in the planner, filling
 * in what it shows, and previewing the real page.
 */
const app = { db: null as unknown as Db, openUpgrade: vi.fn(), toast: vi.fn() };
vi.mock("../../lib/store", async () => ({
  ...(await vi.importActual<typeof import("../../lib/store")>("../../lib/store")),
  useApp: () => app,
}));
vi.mock("../../lib/sound", () => ({ playChime: vi.fn() }));

const { emptyDb } = await import("../../lib/store");
const { StudioDetails, previewData, openStudioPreview } = await import("./StudioDesigns");
const { DesignWall } = await import("./DesignWall");
const { STUDIO_DESIGNS } = await import("../../../api/_lib/studioDesigns");
const celestial = STUDIO_DESIGNS[0];

function makeDb(plan: Db["plan"], invitation: Partial<InvitationConfig> = {}): Db {
  const db = emptyDb({
    names: "Ana & Boris", partnerA: "Ana", partnerB: "Boris", date: "2027-06-12T14:00:00Z",
    venue: "Villa Lago", location: "Lake Como", timezone: "Europe/Rome", locale: "en-GB", currency: "EUR", slug: "ana-boris",
  });
  return { ...db, plan, invitation: { ...db.invitation, ...invitation } };
}

/** the component with real state, as the planner holds it */
function Harness({ initial, children }: { initial: InvitationConfig; children: (cfg: InvitationConfig, set: (p: Partial<InvitationConfig>) => void) => React.ReactNode }) {
  const [cfg, setCfg] = useState(initial);
  latest = cfg;
  return <>{children(cfg, (p) => setCfg((c) => ({ ...c, ...p })))}</>;
}
let latest: InvitationConfig;

beforeEach(() => { app.openUpgrade.mockClear(); app.toast.mockClear(); localStorage.clear(); });

describe("DesignWall", () => {
  const onClose = vi.fn();
  const mount = (plan: Db["plan"], invitation: Partial<InvitationConfig> = {}) => {
    onClose.mockClear();
    app.db = makeDb(plan, invitation);
    render(<Harness initial={app.db.invitation}>{(cfg, set) => <DesignWall cfg={cfg} setCfg={set} onClose={onClose} onOwn={vi.fn()} own={null} reduced />}</Harness>);
  };
  const pictures = () => document.querySelectorAll("[data-id]");
  const open = (name: RegExp) => fireEvent.click(screen.getByRole("button", { name }));
  const use = () => fireEvent.click(screen.getByRole("button", { name: "Make it our invitation" }));

  it("a picture opens the showroom, and only its button chooses: the stock photo goes", () => {
    mount("luxe", { photo: "/photos/stock.jpg" });
    open(/^Celestial/);
    expect(latest.templateId).toBe("studio:red-thread");
    use();
    expect(latest.templateId).toBe("studio:celestial");
    expect(latest.photo).toBeNull();
    expect(onClose).toHaveBeenCalled();
  });

  it("keeps a photo the couple uploaded", () => {
    const own = "https://abc.supabase.co/storage/v1/object/public/media/w1/photos/p.jpg";
    mount("luxe", { photo: own });
    open(/^Celestial/); use();
    expect(latest.photo).toBe(own);
  });

  it("on a smaller plan, it can still be tried, and says when guests will see it", () => {
    mount("celebration");
    expect(screen.getByRole("button", { name: /^Celestial/ }).textContent).toContain("Luxe");
    expect(screen.getByRole("button", { name: /The Red Thread/ }).textContent).toContain("Free");
    open(/^Celestial/);
    expect(screen.getByText("Free to try. Guests see it once you're on Luxe.")).toBeTruthy();
    use();
    expect(latest.templateId).toBe("studio:celestial");
    expect(app.openUpgrade).not.toHaveBeenCalled();
    expect(app.toast).toHaveBeenCalledWith("Design: Celestial", expect.stringContaining("once you're on Luxe"));
  });

  it("shows every design on offer, no retired or classic one, and sorts them by mood", () => {
    mount("luxe");
    expect(pictures()).toHaveLength(STUDIO_DESIGNS.filter((d) => !d.retired).length);
    expect(screen.queryByText(/no longer offered/)).toBeNull();
    open(/^By the sea/);
    expect(pictures()).toHaveLength(7);
    expect(screen.queryByRole("button", { name: /^Celestial/ })).toBeNull();
  });

  it("keeps The Glasshouse for a couple who already chose it", () => {
    mount("luxe", { templateId: "studio:glasshouse" });
    expect(screen.getByRole("button", { name: /The Glasshouse/ }).getAttribute("aria-current")).toBe("true");
  });

  it("keeps a classic design for the couple who has one, colours and all, also after they tried another", () => {
    const colors = { bg: "#ffffff", ink: "#111111", accent: "#c98a9a" };
    mount("celebration", { templateId: "tp2", colors });
    open(/^The Tide/); use();
    expect(latest).toMatchObject({ templateId: "studio:tide", colors: null });
    fireEvent.click(screen.getByText(/no longer offered/));
    expect(latest).toMatchObject({ templateId: "tp2", colors });
  });

  it("Escape goes back to the wall first, then leaves; the design on the planner's stage is left alone", () => {
    vi.useFakeTimers();
    localStorage.setItem("luma.designPreview", "mine");
    mount("luxe");
    open(/^Celestial/);
    act(() => { vi.advanceTimersByTime(400); });
    vi.useRealTimers();
    expect(localStorage.getItem("luma.designPreview")).toBe("mine");
    expect(JSON.parse(localStorage.getItem("luma.designTry")!)).toMatchObject({ design: "celestial", invitation: { partner1: "Ana" } });
    expect(document.querySelector("iframe")!.getAttribute("src")).toContain("/designs/celestial/index.html?preview=1&try=1");
    fireEvent.keyDown(document, { key: "Escape" });
    expect(onClose).not.toHaveBeenCalled();
    expect(document.activeElement?.getAttribute("data-id")).toBe("celestial");
    fireEvent.keyDown(document, { key: "Escape" });
    expect(onClose).toHaveBeenCalled();
  });
});

describe("StudioDetails", () => {
  const mount = (invitation: Partial<InvitationConfig> = {}) => {
    app.db = makeDb("luxe", { templateId: "studio:celestial", ...invitation });
    render(<Harness initial={app.db.invitation}>{(cfg, set) => <StudioDetails cfg={cfg} setCfg={set} design={celestial} />}</Harness>);
  };

  it("saves the dress code, deadline, story and hashtag into the design details", () => {
    mount();
    fireEvent.change(screen.getByPlaceholderText("Black tie"), { target: { value: "Black tie" } });
    fireEvent.change(screen.getByPlaceholderText("1 May 2027"), { target: { value: "1 May 2027" } });
    fireEvent.change(screen.getByLabelText("Your story, first paragraph"), { target: { value: "We met in Sofia." } });
    fireEvent.change(screen.getByPlaceholderText("#AnaAndBoris"), { target: { value: "#AnaAndBoris" } });
    expect(latest.designData).toEqual({ dressCode: "Black tie", rsvpDeadline: "1 May 2027", story1: "We met in Sofia.", hashtag: "#AnaAndBoris" });
  });

  it("adds, fills and removes moments of the schedule, up to 12", () => {
    mount();
    fireEvent.click(screen.getByRole("button", { name: /Add a moment/ }));
    fireEvent.change(screen.getByLabelText("Moment 1: time"), { target: { value: "16:00" } });
    fireEvent.change(screen.getByLabelText("Moment 1: what happens"), { target: { value: "Ceremony" } });
    fireEvent.change(screen.getByLabelText("Moment 1: icon"), { target: { value: "fa-ring" } });
    expect(latest.designData?.schedule).toEqual([{ time: "16:00", title: "Ceremony", venue: "", icon: "fa-ring" }]);
    fireEvent.click(screen.getByRole("button", { name: "Remove moment 1" }));
    expect(latest.designData?.schedule).toEqual([]);
    for (let i = 0; i < 12; i++) fireEvent.click(screen.getByRole("button", { name: /Add a moment/ }));
    expect(latest.designData?.schedule).toHaveLength(12);
    expect(screen.queryByRole("button", { name: /Add a moment/ })).toBeNull();
  });

  it("adds questions guests ask", () => {
    mount();
    fireEvent.click(screen.getByRole("button", { name: /Add a question/ }));
    fireEvent.change(screen.getByLabelText("Question 1"), { target: { value: "Kids?" } });
    fireEvent.change(screen.getByLabelText("Answer 1"), { target: { value: "Adults only." } });
    expect(latest.designData?.faq).toEqual([{ question: "Kids?", answer: "Adults only." }]);
  });

  it("is quiet until a track is picked; picking one takes over from an uploaded song", () => {
    mount({ music: { track: "upload", uploadName: "Our waltz", uploadUrl: "https://x.supabase.co/song.mp3" } });
    expect(screen.getByText(/“Our waltz” plays/)).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: /Clair de lune/ }));
    expect(latest.designData?.musicTrack).toBe("clairdelune");
    // the song stays stored, it just isn't played
    expect(latest.music).toEqual({ track: "serene", uploadName: "Our waltz", uploadUrl: "https://x.supabase.co/song.mp3" });
    expect(screen.getByRole("button", { name: /Clair de lune/ }).getAttribute("aria-pressed")).toBe("true");
  });
});

describe("the preview", () => {
  it("builds what the design page would receive from the planner's own copy", () => {
    const db = makeDb("luxe", { templateId: "studio:celestial", designData: { dressCode: "Black tie", musicTrack: "nocturne" } });
    expect(previewData(db, celestial)).toMatchObject({
      partner1: "Ana", partner2: "Boris", date: "2027-06-12", time: "16:00",
      venueName: "Villa Lago", dressCode: "Black tie", music: { enabled: true, track: "nocturne" },
    });
  });

  it("opens the real design page with ?preview=1 in its own tab", () => {
    const open = vi.spyOn(window, "open").mockImplementation(() => null);
    openStudioPreview(makeDb("luxe", { templateId: "studio:celestial" }), celestial);
    expect(open).toHaveBeenCalledWith("/designs/celestial/index.html?preview=1", "twofold-design-preview");
    expect(JSON.parse(localStorage.getItem("luma.designPreview")!).invitation.partner1).toBe("Ana");
  });
});

describe("saving", () => {
  it("the design details are saved with the invitation (0020 design_data)", () => {
    const db = makeDb("luxe", { designData: { dressCode: "Black tie" } });
    expect(invitationToRow(db.invitation, "w1").design_data).toEqual({ dressCode: "Black tie" });
    expect(invitationToRow({ ...db.invitation, designData: undefined }, "w1").design_data).toEqual({});
  });
});
