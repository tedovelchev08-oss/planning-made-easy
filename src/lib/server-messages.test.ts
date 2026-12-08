import { describe, it, expect } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import en from "./text/en";
import { errorText } from "./i18n";
import { ApiError } from "./api";

/**
 * Our functions name every refusal a person can see with a `code`, and the
 * app says it in the reader's language ("srv.<code>"). A new code without its
 * words would show the English message to everyone: this fails first.
 */
const sent = readdirSync("api")
  .filter((f) => f.endsWith(".ts"))
  .flatMap((f) => [...readFileSync(`api/${f}`, "utf8").matchAll(/code: "([a-z_]+)"/g)].map((m) => m[1]));

describe("server refusals", () => {
  it("every code a function sends has its words", () => {
    expect(sent.length).toBeGreaterThan(10);
    for (const code of new Set(sent)) expect(en, code).toHaveProperty(`srv.${code}`);
  });

  it("are said in the reader's language, and anything else keeps its own message", () => {
    const t = (k: string) => (k === "srv.busy" ? "Beaucoup d’essais" : k);
    expect(errorText(new ApiError("Lots of answers just now.", "busy"), t, "x")).toBe("Beaucoup d’essais");
    expect(errorText(new ApiError("Odd", "unknown_code"), t, "x")).toBe("Odd");
    expect(errorText(new Error("Network down"), t, "x")).toBe("Network down");
    expect(errorText("nope", t, "fallback")).toBe("fallback");
  });
});
