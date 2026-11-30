import js from "@eslint/js";
import tseslint from "typescript-eslint";
import reactHooks from "eslint-plugin-react-hooks";
import globals from "globals";

/**
 * ESLint flat config.
 *
 * Rule-level decisions (Phase 0 — intentionally surfaced, not silenced):
 *  - no-empty allows empty catch blocks: the codebase uses `catch { }` as
 *    deliberate graceful degradation (storage quota, clipboard, audio).
 *  - @typescript-eslint/no-unused-vars ignores `_`-prefixed names (idiomatic
 *    for intentionally unused callback params).
 *  - no-explicit-any and react-hooks/exhaustive-deps are WARNINGS for now:
 *    the codebase has intentional any-casts (CustomEvent plumbing, WebAudio
 *    vendor prefixes) and intentional dep omissions. Both stay visible in CI
 *    output for a later cleanup pass without blocking it.
 *  - react-hooks/rules-of-hooks stays an ERROR — it catches real bugs.
 */
export default tseslint.config(
  // public/designs: the owner's own invitation designs and vendored libraries,
  // plain browser scripts kept as they ship (luma-bridge.js is covered by
  // src/lib/luma-bridge.test.ts instead)
  // .claude holds local agent tooling (third-party skills), not site code
  { ignores: ["dist", "node_modules", "public/designs", ".claude"] },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  {
    languageOptions: {
      globals: { ...globals.browser, ...globals.es2021 },
    },
    plugins: { "react-hooks": reactHooks },
    rules: {
      "no-empty": ["error", { allowEmptyCatch: true }],
      "@typescript-eslint/no-unused-vars": [
        "error",
        { argsIgnorePattern: "^_", varsIgnorePattern: "^_" },
      ],
      "@typescript-eslint/no-explicit-any": "warn",
      "react-hooks/rules-of-hooks": "error",
      "react-hooks/exhaustive-deps": "warn",
    },
  },
  // Node, not the browser: configs, the end-to-end test and its dev-server plugin,
  // and the ad-recording script
  {
    files: ["e2e/**", "playwright.config.ts", "vite.config.js", "vitest.config.ts", "marketing/**/*.mjs"],
    languageOptions: { globals: { ...globals.node } },
  },
);
