import { test, expect, Page } from '@playwright/test';

const BASE_URL = process.env.FRONTEND_URL || process.env.VERCEL_URL || 'https://techtribe-ehack.vercel.app';
const BACKEND_URL = process.env.BACKEND_URL || process.env.RENDER_URL || 'https://ehack.onrender.com';

test.describe('Authentication Flow', () => {
  let page: Page;
  let testEmail: string;

  test.beforeEach(async ({ browser }) => {
    page = await browser.newPage();
    testEmail = `test-auth-${Date.now()}@example.com`;
  });

  test('should send OTP to email', async () => {
    await page.goto(`${BASE_URL}/auth/login`);
    
    // Enter email
    await page.fill('[name="email"]', testEmail);
    
    // Click send OTP
    await page.click('[data-testid="send-otp-button"]');
    
    // Should show success message
    await expect(page.getByText(/otp sent/i)).toBeVisible();
    
    // Verify API call was made
    await page.waitForResponse('**/api/auth/send-otp');
  });

  test('should verify OTP and login', async () => {
    await page.goto(`${BASE_URL}/auth/login`);
    
    // Send OTP first
    await page.fill('[name="email"]', testEmail);
    await page.click('[data-testid="send-otp-button"]');
    await page.waitForResponse('**/api/auth/send-otp');
    
    // Get OTP from test email service (in real test, would fetch from test email)
    // For now, we'll mock it
    const testOTP = '123456';
    
    // Enter OTP
    await page.fill('[name="otp"]', testOTP);
    
    // Submit
    await page.click('[data-testid="verify-otp-button"]');
    
    // Should redirect to dashboard
    await page.waitForResponse('**/api/auth/verify-otp');
    await expect(page).toHaveURL(/.*\/vendor\/dashboard/);
  });

  test('should show error for invalid OTP', async () => {
    await page.goto(`${BASE_URL}/auth/login`);
    
    // Send OTP
    await page.fill('[name="email"]', testEmail);
    await page.click('[data-testid="send-otp-button"]');
    await page.waitForResponse('**/api/auth/send-otp');
    
    // Enter invalid OTP
    await page.fill('[name="otp"]', '000000');
    
    // Mock API error
    await page.route('**/api/auth/verify-otp', route => {
      route.fulfill({
        status: 400,
        body: JSON.stringify({ detail: 'Invalid OTP' })
      });
    });
    
    await page.click('[data-testid="verify-otp-button"]');
    
    // Should show error message
    await expect(page.getByText(/invalid otp/i)).toBeVisible();
  });

  test('should handle rate limiting', async () => {
    await page.goto(`${BASE_URL}/auth/login`);
    
    // Try to send OTP multiple times rapidly
    for (let i = 0; i < 6; i++) {
      await page.fill('[name="email"]', testEmail);
      await page.click('[data-testid="send-otp-button"]');
      await page.waitForTimeout(100);
    }
    
    // Should show rate limit error
    await expect(page.getByText(/rate limit/i)).toBeVisible();
  });

  test('should refresh access token', async () => {
    // Login first
    await page.goto(`${BASE_URL}/auth/login`);
    await page.fill('[name="email"]', testEmail);
    await page.click('[data-testid="send-otp-button"]');
    
    // Mock token refresh
    await page.route('**/api/auth/refresh-token', route => {
      route.fulfill({
        status: 200,
        body: JSON.stringify({ success: true })
      });
    });
    
    // Wait for token expiration (or trigger refresh manually)
    await page.waitForTimeout(1000);
    
    // Verify refresh endpoint was called
    const response = await page.waitForResponse('**/api/auth/refresh-token');
    expect(response.status()).toBe(200);
  });

  test('should logout and clear session', async () => {
    // Login first
    await page.goto(`${BASE_URL}/auth/login`);
    await page.fill('[name="email"]', testEmail);
    await page.click('[data-testid="send-otp-button"]');
    
    // Navigate to dashboard
    await page.goto(`${BASE_URL}/vendor/dashboard`);
    
    // Click logout
    await page.click('[data-testid="logout-button"]');
    
    // Should redirect to login
    await expect(page).toHaveURL(/.*\/auth\/login/);
    
    // Cookies should be cleared
    const cookies = await page.context().cookies();
    expect(cookies.find(c => c.name === 'access_token')).toBeUndefined();
  });

  test('should protect routes requiring authentication', async () => {
    // Clear cookies
    await page.context().clearCookies();
    
    // Try to access protected route
    await page.goto(`${BASE_URL}/vendor/dashboard`);
    
    // Should redirect to login
    await expect(page).toHaveURL(/.*\/auth\/login/);
  });

  test('should handle expired token', async () => {
    // Set expired token cookie
    await page.context().addCookies([{
      name: 'access_token',
      value: 'expired-token',
      domain: process.env.FRONTEND_DOMAIN || 'techtribe-ehack.vercel.app',
      path: '/'
    }]);
    
    // Try to access protected route
    await page.goto(`${BASE_URL}/vendor/dashboard`);
    
    // Should redirect to login
    await expect(page).toHaveURL(/.*\/auth\/login/);
  });
});

