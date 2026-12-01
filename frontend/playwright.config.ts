import { defineConfig, devices } from '@playwright/test';

const externalBaseURL = process.env.SAHAYA_E2E_BASE_URL;
const baseURL = externalBaseURL ?? 'http://127.0.0.1:5178';

export default defineConfig({
  testDir: './tests',
  fullyParallel: false,
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  reporter: [['list'], ['html', { open: 'never' }]],
  use: {
    baseURL,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: externalBaseURL
    ? undefined
    : {
        command: 'npm run dev',
        url: 'http://127.0.0.1:5178',
        reuseExistingServer: !process.env.CI,
        timeout: 30000,
      },
});
