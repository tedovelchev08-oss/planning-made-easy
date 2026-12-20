import { describe, it, expect, vi } from "vitest";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import type { PublicInvitation } from "../lib/api";

/**
 * What get_public_wedding returns for a wedding whose website is NOT yet
 * published: `website` shrinks to { published: false } and `registry` is
 * absent. The guest page read pub.registry.map(...) and crashed into the
 * error screen for every such couple.
 */
const unpublished = {
  slug: "ana-and-ben", names: "Ana & Ben", partnerA: "Ana", partnerB: "Ben",
  date: "2027-06-12T15:00:00.000Z", venue: "The Old Mill", location: "Sofia",
  timezone: "Europe/Sofia", locale: "en-GB", currency: "EUR", plan: "essential",
  invitation: {
    template_id: "tp13", line1: "Together with their families", line2: "request the pleasure of your company",
    venue_line: "The Old Mill · Sofia", collect_rsvp: true, collect_meal: true, collect_notes: true,
    photo: null, colors: null, font_serif: null,
    motion: { petals: "gentle", shimmer: true, type: true },
    music: { track: "serene", uploadName: null, uploadUrl: null },
  },
  custom: null,
  website: { published: false },
} as unknown as PublicInvitation;

let payload: unknown = unpublished;

vi.mock("../lib/api", () => ({
  getPublicInvitation: vi.fn(async () => payload),
  getGuestByToken: vi.fn(async () => null),
  submitRsvp: vi.fn(),
}));
vi.mock("../lib/store", async () => {
  const actual = await vi.importActual<typeof import("../lib/store")>("../lib/store");
  return {
    ...actual,
    useApp: () => ({
      // the signed-out visitor's placeholder workspace; the page must render
      // from the public record, not from this
      db: actual.emptyDb({ names: "", partnerA: "", partnerB: "", date: "2027-01-01T00:00:00.000Z", venue: "", location: "", timezone: "UTC", locale: "en-US", currency: "USD", slug: "" }),
      patch: vi.fn(), toast: vi.fn(), mode: "cloud",
    }),
  };
});
vi.mock("../lib/hooks", async () => ({ ...(await vi.importActual<object>("../lib/hooks")), usePrefersReducedMotion: () => true }));
// Cloudflare's check, answered when a test says so
let passCheck: (token: string) => void = () => {};
vi.mock("../components/Turnstile", () => ({
  Turnstile: ({ onToken }: { onToken: (token: string) => void }) => { passCheck = onToken; return null; },
}));
const leaveFor = vi.fn();
vi.mock("../lib/links", async () => ({ ...(await vi.importActual<typeof import("../lib/links")>("../lib/links")), leaveFor: (u: string) => leaveFor(u) }));
vi.mock("../lib/sound", () => ({ playChime: vi.fn(), useChimeLoop: () => ({ playing: false, toggle: vi.fn(), stop: vi.fn() }) }));

import GuestInvite from "./GuestInvite";
import { submitRsvp } from "../lib/api";

describe("GuestInvite — a wedding whose site is not published yet", () => {
  it("renders the invitation instead of crashing", async () => {
    render(
      <MemoryRouter initialEntries={["/invite?slug=ana-and-ben"]}>
        <GuestInvite />
      </MemoryRouter>,
    );
    // the couple's own venue line and the RSVP form: rendered from the public record
    expect(await screen.findByText("The Old Mill · Sofia")).toBeTruthy();
    expect(screen.getByText("Will you join us?")).toBeTruthy();
    expect(screen.queryByText(/can't be found/i)).toBeNull();
    expect(screen.queryByText(/hiccuped/i)).toBeNull();
  });
});

describe("GuestInvite — an invitation the couple hasn't opened yet (0011)", () => {
  it("says it isn't open, and shows none of the wedding's details", async () => {
    payload = { slug: "ana-and-ben-7k3q", live: false };
    render(
      <MemoryRouter initialEntries={["/invite?slug=ana-and-ben-7k3q"]}>
        <GuestInvite />
      </MemoryRouter>,
    );
    expect(await screen.findByRole("heading", { name: /isn't open yet/i })).toBeTruthy();
    expect(screen.queryByText(/Ana/)).toBeNull();
    expect(screen.queryByText(/The Old Mill/)).toBeNull();
    expect(screen.queryByText("Will you join us?")).toBeNull();
    payload = unpublished;
  });
});

describe("GuestInvite — the couple's uploaded song (Block 6)", () => {
  const withSong = (plan: string) => ({
    ...(unpublished as object),
    plan,
    invitation: {
      ...((unpublished as { invitation: object }).invitation),
      music: { track: "upload", uploadName: "Our first dance", url: "https://abc.supabase.co/storage/v1/object/public/media/w/music/song.mp3" },
    },
  });

  it("plays it from storage on a Luxe wedding", async () => {
    payload = withSong("luxe");
    const { container } = render(
      <MemoryRouter initialEntries={["/invite?slug=ana-and-ben"]}><GuestInvite /></MemoryRouter>,
    );
    await screen.findByText("Will you join us?");
    expect(container.querySelector("audio")?.getAttribute("src")).toBe("https://abc.supabase.co/storage/v1/object/public/media/w/music/song.mp3");
    expect(screen.getByRole("button", { name: /play music/i }).textContent).toMatch(/Our first dance/);
    payload = unpublished;
  });

  it("doesn't play it once the wedding's plan no longer includes music", async () => {
    payload = withSong("celebration");
    const { container } = render(
      <MemoryRouter initialEntries={["/invite?slug=ana-and-ben"]}><GuestInvite /></MemoryRouter>,
    );
    await screen.findByText("Will you join us?");
    expect(container.querySelector("audio")).toBeNull();
    payload = unpublished;
  });
});

describe("GuestInvite — a wedding using one of the owner's own designs (Block 18)", () => {
  const studio = (plan: string) => ({ ...unpublished, plan, invitation: { ...unpublished.invitation, template_id: "studio:celestial" } });

  it("sends the guest to the design's page, keeping their link", async () => {
    payload = studio("luxe");
    leaveFor.mockClear();
    render(
      <MemoryRouter initialEntries={["/invite?slug=ana-and-ben&src=whatsapp"]}>
        <GuestInvite />
      </MemoryRouter>,
    );
    await vi.waitFor(() => expect(leaveFor).toHaveBeenCalledWith("/designs/celestial/index.html?slug=ana-and-ben&src=whatsapp"));
    expect(screen.queryByText("Will you join us?")).toBeNull();
    payload = unpublished;
  });

  it("stays on Twofold's own page when the plan no longer includes the design", async () => {
    payload = studio("celebration");
    leaveFor.mockClear();
    render(
      <MemoryRouter initialEntries={["/invite?slug=ana-and-ben"]}>
        <GuestInvite />
      </MemoryRouter>,
    );
    expect(await screen.findByText("Will you join us?")).toBeTruthy();
    expect(leaveFor).not.toHaveBeenCalled();
    payload = unpublished;
  });
});

describe("GuestInvite — a design the couple is only trying", () => {
  const withDesign = (plan: string, id: string) => ({ ...unpublished, plan, invitation: { ...unpublished.invitation, template_id: id } });
  const ground = async () => {
    const { container } = render(
      <MemoryRouter initialEntries={["/invite?slug=ana-and-ben"]}>
        <GuestInvite />
      </MemoryRouter>,
    );
    await screen.findByText("Will you join us?");
    return [...container.querySelectorAll<HTMLElement>("[style]")].map((el) => el.style.background || el.style.backgroundColor).join(" ");
  };

  it("never reaches guests before it's on the plan: they get the free design", async () => {
    payload = withDesign("essential", "tp1");
    const bgs = await ground();
    expect(bgs).toContain("rgb(255, 231, 236)"); // First Light, the free design
    expect(bgs).not.toContain("rgb(255, 248, 240)"); // Vogue Noce
    payload = unpublished;
  });

  const navy = { bg: "#102030", ink: "#ffffff", accent: "#c9a86a" };
  it("keeps the couple's own colours from guests on the free plan", async () => {
    payload = { ...unpublished, plan: "essential", invitation: { ...unpublished.invitation, colors: navy } };
    expect(await ground()).not.toContain("rgb(16, 32, 48)");
    payload = unpublished;
  });

  it("shows the couple's own colours on Celebration", async () => {
    payload = { ...unpublished, plan: "celebration", invitation: { ...unpublished.invitation, colors: navy } };
    expect(await ground()).toContain("rgb(16, 32, 48)");
    payload = unpublished;
  });

  it("shows it once the plan includes it", async () => {
    payload = withDesign("celebration", "tp1");
    const bgs = await ground();
    expect(bgs).toContain("rgb(255, 248, 240)");
    payload = unpublished;
  });
});

describe("GuestInvite — the registry under the reply (0021)", () => {
  it("lists the couple's gifts, links only the web ones, and marks given ones", async () => {
    payload = {
      ...(unpublished as object),
      registry: [
        { name: "Walnut boards", store: "Etsy", purchased: false, url: "https://etsy.com/x" },
        { name: "Linen set", store: "Sferra", purchased: true, url: "https://sferra.com" },
        { name: "Odd link", store: "Shop", purchased: false, url: "javascript:alert(1)" },
      ],
    };
    render(<MemoryRouter initialEntries={["/invite?slug=ana-and-ben"]}><GuestInvite /></MemoryRouter>);
    const section = await screen.findByRole("region", { name: "Our registry" });
    expect(section.textContent).toMatch(/Walnut boards/);
    expect(screen.getByRole("link", { name: "View Walnut boards" }).getAttribute("href")).toBe("https://etsy.com/x");
    expect(screen.queryByRole("link", { name: "View Linen set" })).toBeNull();
    expect(section.textContent).toMatch(/Given/);
    expect(screen.queryByRole("link", { name: "View Odd link" })).toBeNull();
    payload = unpublished;
  });

  it("shows nothing when there is no registry", async () => {
    render(<MemoryRouter initialEntries={["/invite?slug=ana-and-ben"]}><GuestInvite /></MemoryRouter>);
    await screen.findByText("Will you join us?");
    expect(screen.queryByRole("region", { name: "Our registry" })).toBeNull();
  });
});

describe("GuestInvite — Send pressed before the robot check has cleared", () => {
  const fillAndSend = async () => {
    vi.mocked(submitRsvp).mockReset().mockResolvedValue(undefined as never);
    render(<MemoryRouter initialEntries={["/invite?slug=ana-and-ben"]}><GuestInvite /></MemoryRouter>);
    fireEvent.change(await screen.findByPlaceholderText("As it appears on the invitation"), { target: { value: "Priya Shah" } });
    fireEvent.click(screen.getByRole("button", { name: "Joyfully accept" }));
    fireEvent.click(screen.getByRole("button", { name: /Send my answer/ }));
  };

  it("keeps the press and sends the answer, once, when the check clears", async () => {
    await fillAndSend();
    expect(submitRsvp).not.toHaveBeenCalled();
    expect(screen.getByRole("button", { name: /Sending/ })).toHaveProperty("disabled", true);
    await act(async () => passCheck("person"));
    expect(submitRsvp).toHaveBeenCalledTimes(1);
    expect(submitRsvp).toHaveBeenCalledWith(expect.objectContaining({ name: "Priya Shah", answer: "yes", turnstile: "person" }));
  });

  it("doesn't send an answer the guest changed meanwhile until they press again", async () => {
    await fillAndSend();
    fireEvent.click(screen.getByRole("button", { name: "Regretfully decline" }));
    await act(async () => passCheck("person"));
    expect(submitRsvp).not.toHaveBeenCalled();
    await act(async () => { fireEvent.click(screen.getByRole("button", { name: /Send my answer/ })); });
    expect(submitRsvp).toHaveBeenCalledWith(expect.objectContaining({ answer: "no" }));
  });
});

describe("GuestInvite: the couple's extra questions and Good to know", () => {
  const asking = (plan: string) => ({
    ...(unpublished as object), plan,
    invitation: {
      ...((unpublished as { invitation: object }).invitation),
      design_data: {
        questions: { drinks: true, transfer: true, allergies: true },
        goodToKnow: { stays: [{ name: "Hotel Belvedere", url: "javascript:alert(1)" }, { name: "Stella", url: "stella.example" }], gifts: "Your company is enough." },
      },
    },
  });
  const visit = async () => {
    render(<MemoryRouter initialEntries={["/invite?slug=ana-and-ben"]}><GuestInvite /></MemoryRouter>);
    await screen.findByText("Will you join us?");
  };

  it("asks once the guest says yes, and sends the answers", async () => {
    payload = asking("celebration");
    vi.mocked(submitRsvp).mockReset().mockResolvedValue(undefined as never);
    await visit();
    expect(screen.queryByText("What would you like to drink?")).toBeNull();
    fireEvent.change(screen.getByPlaceholderText("As it appears on the invitation"), { target: { value: "Priya Shah" } });
    fireEvent.click(screen.getByRole("button", { name: "Joyfully accept" }));
    fireEvent.click(screen.getByRole("button", { name: "Red wine" }));
    fireEvent.click(screen.getByRole("button", { name: "Yes, please" }));
    fireEvent.change(screen.getByLabelText("Any allergies?"), { target: { value: "nuts" } });
    act(() => passCheck("person"));
    await act(async () => { fireEvent.click(screen.getByRole("button", { name: /Send my answer/ })); });
    expect(submitRsvp).toHaveBeenCalledWith(expect.objectContaining({ details: { drinks: ["red"], seats: 1, allergies: "nuts" } }));
    payload = unpublished;
  });

  it("asks nothing on a plan without them, but Good to know still shows, with safe links only", async () => {
    payload = asking("essential");
    await visit();
    fireEvent.click(screen.getByRole("button", { name: "Joyfully accept" }));
    expect(screen.queryByText("What would you like to drink?")).toBeNull();
    expect(screen.getByRole("heading", { name: "Good to know" })).toBeTruthy();
    expect(screen.getByText("Your company is enough.")).toBeTruthy();
    expect(screen.getByText("Hotel Belvedere").closest("li")!.querySelector("a")).toBeNull();
    expect(screen.getByText("Stella").closest("li")!.querySelector("a")!.getAttribute("href")).toBe("https://stella.example/");
    payload = unpublished;
  });
});
