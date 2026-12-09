import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";

const invitePartner = vi.fn(async (_email: string) => {});
const toast = vi.fn();
const pendingInvites = vi.fn(async (_wedding: string): Promise<string[]> => []);
const withdrawInvite = vi.fn(async (_wedding: string, _email: string) => true);
const joinedPartners = vi.fn(async (_wedding: string): Promise<string[]> => []);
const removePartner = vi.fn(async (_wedding: string, _email: string) => true);
vi.mock("../../lib/store", () => ({ useApp: () => ({ invitePartner, toast }) }));
vi.mock("../../lib/api", () => ({ pendingInvites, withdrawInvite, joinedPartners, removePartner }));
const { default: InvitePartner } = await import("./InvitePartner");

const open = () => render(<InvitePartner weddingId="w1" />);
const invite = async (email: string) => {
  fireEvent.change(await screen.findByLabelText("Partner email address"), { target: { value: email } });
  fireEvent.click(screen.getByRole("button", { name: "Invite" }));
};
const whatsapp = () => new URL(screen.getByRole("link", { name: "Send on WhatsApp" }).getAttribute("href")!).searchParams.get("text")!;

beforeEach(() => { vi.clearAllMocks(); });

describe("inviting your partner", () => {
  it("says nothing is sent, and hands over a message for WhatsApp with the address and the link", async () => {
    open();
    await invite("Theo@example.com");
    expect((await screen.findByRole("status")).textContent).toContain("We don’t email them");
    expect(invitePartner).toHaveBeenCalledWith("theo@example.com");
    expect(whatsapp()).toContain("theo@example.com");
    expect(whatsapp()).toContain(`${window.location.origin}/begin`);
  });

  it("copies the same message", async () => {
    const writeText = vi.spyOn(navigator.clipboard, "writeText").mockResolvedValue();
    pendingInvites.mockResolvedValueOnce(["theo@example.com"]);
    open();
    fireEvent.click(await screen.findByRole("button", { name: "Copy the message" }));
    await screen.findByRole("button", { name: "Copied" });
    expect(writeText.mock.calls[0][0]).toContain("theo@example.com");
  });

  it("offers no message when the address wasn't saved", async () => {
    invitePartner.mockRejectedValueOnce(new Error("only the owner can invite a partner"));
    open();
    await invite("theo@example.com");
    await waitFor(() => expect(toast).toHaveBeenCalled());
    expect(screen.queryByRole("link")).toBeNull();
  });

  it("a mistyped address can be put right: add the other, remove the wrong one", async () => {
    pendingInvites.mockResolvedValueOnce(["teo@example.com"]);
    open();
    fireEvent.click(await screen.findByRole("button", { name: "Invite another address" }));
    await invite("theo@example.com");
    await waitFor(() => expect(whatsapp()).toContain("theo@example.com"));
    fireEvent.click(screen.getByRole("button", { name: "Remove the invite for teo@example.com" }));
    await waitFor(() => expect(screen.queryByText("teo@example.com")).toBeNull());
    expect(withdrawInvite).toHaveBeenCalledWith("w1", "teo@example.com");
    expect(toast).toHaveBeenCalledWith("Invite removed", "teo@example.com can no longer join your plan.");
    expect(screen.getByText("theo@example.com")).toBeTruthy();
  });

  it("doesn't claim to have removed someone who has already joined", async () => {
    pendingInvites.mockResolvedValueOnce(["theo@example.com"]);
    withdrawInvite.mockResolvedValueOnce(false);
    open();
    fireEvent.click(await screen.findByRole("button", { name: /Remove the invite/ }));
    await waitFor(() => expect(toast).toHaveBeenCalledWith("They’ve already joined", expect.any(String), "warn"));
  });

  it("keeps the address in the list when removing it fails", async () => {
    pendingInvites.mockResolvedValueOnce(["theo@example.com"]);
    withdrawInvite.mockRejectedValueOnce(new Error("offline"));
    open();
    fireEvent.click(await screen.findByRole("button", { name: /Remove the invite/ }));
    await waitFor(() => expect(toast).toHaveBeenCalledWith("Couldn’t remove the invite", "offline", "warn"));
    expect(screen.getByText("theo@example.com")).toBeTruthy();
  });

  it("a partner who has joined can be taken off the plan, after a second press", async () => {
    joinedPartners.mockResolvedValueOnce(["theo@example.com"]);
    open();
    fireEvent.click(await screen.findByRole("button", { name: "Remove theo@example.com from the plan" }));
    expect(removePartner).not.toHaveBeenCalled();
    expect(screen.getByRole("alert").textContent).toContain("They lose access to the plan straight away");
    fireEvent.click(screen.getByRole("button", { name: "Keep" }));
    expect(screen.queryByRole("alert")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Remove theo@example.com from the plan" }));
    fireEvent.click(screen.getByRole("button", { name: "Remove" }));
    await waitFor(() => expect(removePartner).toHaveBeenCalledWith("w1", "theo@example.com"));
    await waitFor(() => expect(screen.queryByText("theo@example.com")).toBeNull());
    expect(toast).toHaveBeenCalledWith("Removed from the plan", "theo@example.com no longer has access.");
  });

  it("an invite that turns out to be used moves to the joined list", async () => {
    pendingInvites.mockResolvedValueOnce(["theo@example.com"]);
    withdrawInvite.mockResolvedValueOnce(false);
    open();
    fireEvent.click(await screen.findByRole("button", { name: "Remove the invite for theo@example.com" }));
    expect(await screen.findByRole("button", { name: "Remove theo@example.com from the plan" })).toBeTruthy();
  });
});
