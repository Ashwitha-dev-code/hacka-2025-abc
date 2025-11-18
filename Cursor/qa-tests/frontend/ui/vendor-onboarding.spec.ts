import { test, expect, Page } from '@playwright/test';

const BASE_URL = process.env.FRONTEND_URL || process.env.VERCEL_URL || 'https://techtribe-ehack.vercel.app';
const BACKEND_URL = process.env.BACKEND_URL || process.env.RENDER_URL || 'https://ehack.onrender.com';

test.describe('Vendor Onboarding Flow', () => {
  let page: Page;
  let onboardingToken: string;
  let testEmail: string;

  test.beforeAll(async ({ browser }) => {
    page = await browser.newPage();
    testEmail = `test-vendor-${Date.now()}@example.com`;
    
    // Create vendor request and get onboarding token
    const response = await fetch(`${BACKEND_URL}/api/procurement/vendor-request`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        vendor_name: 'Test Vendor Inc',
        vendor_email: testEmail,
        requested_by: 'test-procurement@example.com',
        business_type: 'LLC',
        industry_sector: 'Technology'
      })
    });
    
    const data = await response.json();
    onboardingToken = data.onboarding_token;
  });

  test('should display onboarding wizard with all steps', async () => {
    await page.goto(`${BASE_URL}/vendor/onboard/${onboardingToken}`);
    
    // Check step indicator is visible
    await expect(page.locator('[data-testid="step-indicator"]')).toBeVisible();
    
    // Verify all 4 steps are displayed
    await expect(page.getByText('Business Details')).toBeVisible();
    await expect(page.getByText('Contact Information')).toBeVisible();
    await expect(page.getByText('Banking & Payment')).toBeVisible();
    await expect(page.getByText('Compliance & Certifications')).toBeVisible();
  });

  test('should navigate between steps', async () => {
    await page.goto(`${BASE_URL}/vendor/onboard/${onboardingToken}`);
    
    // Start on step 1
    await expect(page.getByText('Business Details')).toBeVisible();
    
    // Click next
    await page.click('[data-testid="next-button"]');
    
    // Should be on step 2
    await expect(page.getByText('Contact Information')).toBeVisible();
    
    // Click back
    await page.click('[data-testid="back-button"]');
    
    // Should be back on step 1
    await expect(page.getByText('Business Details')).toBeVisible();
  });

  test('should validate business details form', async () => {
    await page.goto(`${BASE_URL}/vendor/onboard/${onboardingToken}`);
    
    // Try to submit empty form
    await page.fill('[name="legal_business_name"]', '');
    await page.click('[data-testid="submit-button"]');
    
    // Should show validation error
    await expect(page.getByText(/required/i)).toBeVisible();
    
    // Fill valid data
    await page.fill('[name="legal_business_name"]', 'Test Business LLC');
    await page.fill('[name="business_registration_number"]', 'REG123456');
    await page.selectOption('[name="business_type"]', 'LLC');
    await page.fill('[name="year_established"]', '2020');
    await page.fill('[name="business_address"]', '123 Test St, City, State 12345');
    await page.selectOption('[name="industry_sector"]', 'Technology');
    
    // Validation errors should be gone
    await expect(page.getByText(/required/i)).not.toBeVisible();
  });

  test('should upload PDF document', async () => {
    await page.goto(`${BASE_URL}/vendor/onboard/${onboardingToken}`);
    
    // Create a test PDF file
    const filePath = 'qa-tests/fixtures/test-business.pdf';
    
    // Upload file
    const fileInput = page.locator('[type="file"]').first();
    await fileInput.setInputFiles(filePath);
    
    // Should show file name
    await expect(page.getByText(/test-business\.pdf/i)).toBeVisible();
  });

  test('should auto-save form data', async () => {
    await page.goto(`${BASE_URL}/vendor/onboard/${onboardingToken}`);
    
    // Fill form fields
    await page.fill('[name="legal_business_name"]', 'Auto Save Test');
    
    // Wait for auto-save (should trigger after 2 seconds)
    await page.waitForTimeout(2500);
    
    // Navigate away and back
    await page.click('[data-testid="next-button"]');
    await page.click('[data-testid="back-button"]');
    
    // Data should be preserved
    await expect(page.locator('[name="legal_business_name"]')).toHaveValue('Auto Save Test');
  });

  test('should save draft explicitly', async () => {
    await page.goto(`${BASE_URL}/vendor/onboard/${onboardingToken}`);
    
    // Fill form
    await page.fill('[name="legal_business_name"]', 'Draft Test Business');
    
    // Click save draft button
    await page.click('[data-testid="save-draft-button"]');
    
    // Should show success toast
    await expect(page.getByText(/draft saved/i)).toBeVisible();
  });

  test('should show loading state during submission', async () => {
    await page.goto(`${BASE_URL}/vendor/onboard/${onboardingToken}`);
    
    // Fill and submit form
    await page.fill('[name="legal_business_name"]', 'Test Business LLC');
    await page.fill('[name="business_registration_number"]', 'REG123456');
    await page.selectOption('[name="business_type"]', 'LLC');
    await page.fill('[name="year_established"]', '2020');
    await page.fill('[name="business_address"]', '123 Test St');
    await page.selectOption('[name="industry_sector"]', 'Technology');
    
    await page.click('[data-testid="submit-button"]');
    
    // Should show loading indicator
    await expect(page.locator('[data-testid="loading-spinner"]')).toBeVisible();
  });

  test('should handle form submission errors gracefully', async () => {
    await page.goto(`${BASE_URL}/vendor/onboard/${onboardingToken}`);
    
    // Fill form with invalid data that will cause server error
    await page.fill('[name="legal_business_name"]', 'Error Test');
    await page.fill('[name="business_registration_number"]', 'INVALID');
    
    // Mock API error
    await page.route('**/api/vendor/onboard/business', route => {
      route.fulfill({
        status: 500,
        body: JSON.stringify({ detail: 'Internal server error' })
      });
    });
    
    await page.click('[data-testid="submit-button"]');
    
    // Should show error message
    await expect(page.getByText(/error/i)).toBeVisible();
  });

  test('should complete full onboarding flow', async () => {
    await page.goto(`${BASE_URL}/vendor/onboard/${onboardingToken}`);
    
    // Step 1: Business Details
    await page.fill('[name="legal_business_name"]', 'Complete Test LLC');
    await page.fill('[name="business_registration_number"]', 'COMP123456');
    await page.selectOption('[name="business_type"]', 'LLC');
    await page.fill('[name="year_established"]', '2020');
    await page.fill('[name="business_address"]', '123 Complete St');
    await page.selectOption('[name="industry_sector"]', 'Technology');
    
    // Upload PDF
    const fileInput = page.locator('[type="file"]').first();
    await fileInput.setInputFiles('qa-tests/fixtures/test-business.pdf');
    
    await page.click('[data-testid="submit-button"]');
    await page.waitForResponse('**/api/vendor/onboard/business');
    
    // Step 2: Contact Details
    await page.fill('[name="primary_contact_name"]', 'John Doe');
    await page.fill('[name="job_title"]', 'CEO');
    await page.fill('[name="email_address"]', testEmail);
    await page.fill('[name="phone_number"]', '+1-555-123-4567');
    
    const contactFileInput = page.locator('[type="file"]').first();
    await contactFileInput.setInputFiles('qa-tests/fixtures/test-contact.pdf');
    
    await page.click('[data-testid="submit-button"]');
    await page.waitForResponse('**/api/vendor/onboard/contact');
    
    // Step 3: Banking Details
    await page.fill('[name="bank_name"]', 'Test Bank');
    await page.fill('[name="account_holder_name"]', 'Test Business LLC');
    await page.fill('[name="account_number"]', '1234567890');
    await page.selectOption('[name="account_type"]', 'checking');
    await page.fill('[name="routing_swift_code"]', 'ROUTING123');
    await page.selectOption('[name="payment_terms"]', 'Net 30');
    await page.selectOption('[name="currency"]', 'USD');
    
    const bankingFileInput = page.locator('[type="file"]').first();
    await bankingFileInput.setInputFiles('qa-tests/fixtures/test-banking.pdf');
    
    await page.click('[data-testid="submit-button"]');
    await page.waitForResponse('**/api/vendor/onboard/banking');
    
    // Step 4: Compliance
    await page.fill('[name="tax_id_number"]', 'TAX123456');
    await page.fill('[name="certifications"]', 'ISO 9001');
    
    const complianceFileInput = page.locator('[type="file"]').first();
    await complianceFileInput.setInputFiles('qa-tests/fixtures/test-compliance.pdf');
    
    await page.click('[data-testid="submit-button"]');
    await page.waitForResponse('**/api/vendor/onboard/compliance');
    
    // Should show completion message
    await expect(page.getByText(/onboarding complete/i)).toBeVisible();
  });

  test('should redirect to login if not authenticated', async () => {
    // Clear cookies/session
    await page.context().clearCookies();
    
    await page.goto(`${BASE_URL}/vendor/onboard/${onboardingToken}`);
    
    // Should redirect to login
    await expect(page).toHaveURL(/.*\/auth\/login/);
  });
});

