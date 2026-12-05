import { defineConfig, devices } from "@playwright/test";

/**
 * The money path, end to end, against a local Supabase (supabase start).
 * CI sets the env (see .github/workflows/ci.yml, job "End-to-end").
 * Locally: supabase start, export the variables `supabase status -o env`
 * prints (see e2e/README.md), then npx playwright test.
 */
// The founding list on, for the app (webServer below) and for the tests themselves, which read it
// to know which steps to run (money-path's upgrade window). Set here, the workers inherit it.
process.env.VITE_FOUNDING_LIST = "1";

export default defineConfig({
  testDir: "e2e",
  timeout: 120_000,
  expect: { timeout: 15_000 },
  retries: process.env.CI ? 1 : 0,
  workers: 1,
  reporter: process.env.CI ? [["github"], ["list"]] : "list",
  use: {
    baseURL: "http://localhost:3000",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [{ name: "phone", use: { ...devices["Pixel 7"] } }],
  webServer: {
    command: "npx vite --port 3000 --strictPort",
    url: "http://localhost:3000",
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
    env: { E2E_API: "1", VITE_FOUNDING_LIST: "1" },
  },
});
