import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { Modal } from "./ui";

describe("closing a window", () => {
  const open = (guard: boolean) => {
    const onClose = vi.fn();
    render(<Modal open guard={guard} onClose={onClose} label="A guest"><input aria-label="Name" /></Modal>);
    return onClose;
  };
  it("closes at once when nothing was typed", () => {
    const onClose = open(true);
    fireEvent.keyDown(document, { key: "Escape" });
    expect(onClose).toHaveBeenCalledTimes(1);
  });
  it("asks first once something was, and keeps it", () => {
    const onClose = open(true);
    fireEvent.input(screen.getByLabelText("Name"), { target: { value: "Priya" } });
    fireEvent.keyDown(document, { key: "Escape" });
    expect(onClose).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText("Keep editing"));
    expect(screen.queryByRole("alertdialog")).toBeNull();
    expect(screen.getByLabelText<HTMLInputElement>("Name").value).toBe("Priya");
    fireEvent.keyDown(document, { key: "Escape" });
    fireEvent.click(screen.getByText("Close without saving"));
    expect(onClose).toHaveBeenCalledTimes(1);
  });
  it("never asks in a window without a guard", () => {
    const onClose = open(false);
    fireEvent.input(screen.getByLabelText("Name"), { target: { value: "Priya" } });
    fireEvent.keyDown(document, { key: "Escape" });
    expect(onClose).toHaveBeenCalledTimes(1);
  });
});
