import { defineConfig } from "@playwright/test";
const liveURL = process.env.FORGE_BASE_URL;
export default defineConfig({
  testDir: "./tests/web",
  fullyParallel: true,
  workers: 3,
  reporter: "list",
  use: {
    baseURL: liveURL || "http://127.0.0.1:4173",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    reducedMotion: "reduce",
  },
  webServer: liveURL
    ? undefined
    : {
        command: "python -m scripts.serve_web",
        url: "http://127.0.0.1:4173",
        reuseExistingServer: !process.env.CI,
      },
});
