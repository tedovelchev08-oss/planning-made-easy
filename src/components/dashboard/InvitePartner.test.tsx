import { useState } from "react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";

const invitePartner = vi.fn(async (_email: string) => {});
const toast = vi.fn();
vi.mock("../../lib/store", () => ({ useApp: () => ({ invitePartner, toast }) }));
const { default: InvitePartner } = await import("./InvitePartner");

function Menu() {
  const [invited, setInvited] = useState("");
  return <InvitePartner invited={invited} onInvited={setInvited} />;
}
const invite = (email: string) => {
  fireEvent.change(screen.getByLabelText("Partner email address"), { target: { value: email } });
  fireEvent.click(screen.getByRole("button", { name: "Invite" }));
};

beforeEach(() => { invitePartner.mockClear(); toast.mockClear(); });

describe("inviting your partner", () => {
  it("says nothing is sent, and hands over a message for WhatsApp with the address and the link", async () => {
    render(<Menu />);
    invite("theo@example.com");
    const status = await screen.findByRole("status");
    expect(invitePartner).toHaveBeenCalledWith("theo@example.com");
    expect(status.textContent).toContain("We don’t email them");
    const href = screen.getByRole("link", { name: "Send on WhatsApp" }).getAttribute("href")!;
    const text = new URL(href).searchParams.get("text")!;
    expect(text).toContain("theo@example.com");
    expect(text).toContain(`${window.location.origin}/begin`);
  });

  it("copies the same message, and another address can be given", async () => {
    const writeText = vi.spyOn(navigator.clipboard, "writeText").mockResolvedValue();
    render(<Menu />);
    invite("theo@example.com");
    fireEvent.click(await screen.findByRole("button", { name: "Copy the message" }));
    await screen.findByRole("button", { name: "Copied" });
    expect(writeText.mock.calls[0][0]).toContain("theo@example.com");
    fireEvent.click(screen.getByRole("button", { name: "Invite another address" }));
    expect(screen.getByLabelText("Partner email address")).toBeTruthy();
  });

  it("offers no message when the address wasn't saved", async () => {
    invitePartner.mockRejectedValueOnce(new Error("only the owner can invite a partner"));
    render(<Menu />);
    invite("theo@example.com");
    await waitFor(() => expect(toast).toHaveBeenCalled());
    expect(screen.queryByRole("link")).toBeNull();
  });
});
