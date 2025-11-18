import { defineConfig, devices } from '@playwright/test';

/**
 * Playwright configuration for frontend UI tests
 * Generated for Intelligent Vendor Onboarding System
 */
export default defineConfig({
  testDir: '../frontend',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: [
    ['html', { outputFolder: '../reports/playwright-report' }],
    ['json', { outputFile: '../reports/playwright-results.json' }],
    ['junit', { outputFile: '../reports/junit.xml' }]
  ],
  use: {
    baseURL: process.env.FRONTEND_URL || process.env.VERCEL_URL || 'https://techtribe-ehack.vercel.app',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },

  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'] },
    },
    {
      name: 'webkit',
      use: { ...devices['Desktop Safari'] },
    },
    {
      name: 'Mobile Chrome',
      use: { ...devices['Pixel 5'] },
    },
    {
      name: 'Mobile Safari',
      use: { ...devices['iPhone 12'] },
    },
  ],

  webServer: {
    command: 'npm run dev',
    url: process.env.FRONTEND_URL || process.env.VERCEL_URL || 'https://techtribe-ehack.vercel.app',
    reuseExistingServer: !process.env.CI,
    timeout: 120 * 1000,
  },
});

