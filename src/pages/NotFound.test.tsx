import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { expect, it } from "vitest";
import NotFound from "./NotFound";

it("tells a lost guest what to do and leads back to the site and the planner", () => {
  const { unmount } = render(<MemoryRouter><NotFound /></MemoryRouter>);
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("This place isn’t set");
  expect(screen.getByText(/Ask the couple to send you their link again/)).toBeTruthy();
  expect(screen.getByRole("link", { name: "Back to Twofold" }).getAttribute("href")).toBe("/");
  expect(screen.getByRole("link", { name: "Into the planner" }).getAttribute("href")).toBe("/planner");
  expect(document.title).toContain("Page not found");
  unmount();
  expect(document.title).not.toContain("Page not found");
});
