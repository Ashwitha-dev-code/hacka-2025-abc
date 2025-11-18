import { test, expect, Page } from '@playwright/test';

const BASE_URL = process.env.FRONTEND_URL || process.env.VERCEL_URL || 'https://techtribe-ehack.vercel.app';
const BACKEND_URL = process.env.BACKEND_URL || process.env.RENDER_URL || 'https://ehack.onrender.com';

test.describe('Procurement Dashboard', () => {
  let page: Page;

  test.beforeEach(async ({ browser }) => {
    page = await browser.newPage();
    
    // Mock authentication
    await page.context().addCookies([{
      name: 'access_token',
      value: 'mock-procurement-token',
      domain: process.env.FRONTEND_DOMAIN || 'techtribe-ehack.vercel.app',
      path: '/'
    }]);
  });

  test('should display vendor list', async () => {
    // Mock API response
    await page.route('**/api/procurement/vendors**', route => {
      route.fulfill({
        status: 200,
        body: JSON.stringify({
          vendors: [
            {
              id: 'vendor-1',
              vendor_name: 'Test Vendor 1',
              vendor_email: 'vendor1@example.com',
              status: 'pending',
              created_at: '2024-01-01T00:00:00Z'
            },
            {
              id: 'vendor-2',
              vendor_name: 'Test Vendor 2',
              vendor_email: 'vendor2@example.com',
              status: 'approved',
              created_at: '2024-01-02T00:00:00Z'
            }
          ],
          total: 2
        })
      });
    });
    
    await page.goto(`${BASE_URL}/procurement/dashboard`);
    
    // Should show vendor list
    await expect(page.getByText('Test Vendor 1')).toBeVisible();
    await expect(page.getByText('Test Vendor 2')).toBeVisible();
  });

  test('should display dashboard metrics', async () => {
    // Mock metrics API
    await page.route('**/api/procurement/metrics**', route => {
      route.fulfill({
        status: 200,
        body: JSON.stringify({
          total_vendors: 100,
          pending_vendors: 25,
          approved_vendors: 60,
          rejected_vendors: 15,
          average_onboarding_time: 5.5
        })
      });
    });
    
    await page.goto(`${BASE_URL}/procurement/dashboard`);
    
    // Should show metrics cards
    await expect(page.getByText(/total vendors/i)).toBeVisible();
    await expect(page.getByText('100')).toBeVisible();
    await expect(page.getByText(/pending/i)).toBeVisible();
    await expect(page.getByText('25')).toBeVisible();
  });

  test('should filter vendors by status', async () => {
    await page.goto(`${BASE_URL}/procurement/dashboard`);
    
    // Click pending filter
    await page.click('[data-testid="filter-pending"]');
    
    // Verify API call with filter
    const response = await page.waitForResponse('**/api/procurement/vendors?status=pending');
    expect(response.status()).toBe(200);
    
    // Should show only pending vendors
    const request = response.request();
    expect(request.url()).toContain('status=pending');
  });

  test('should search vendors by name', async () => {
    await page.goto(`${BASE_URL}/procurement/dashboard`);
    
    // Enter search query
    await page.fill('[data-testid="search-input"]', 'Test Vendor');
    
    // Wait for debounced search
    await page.waitForTimeout(500);
    
    // Verify API call with search
    const response = await page.waitForResponse('**/api/procurement/vendors?search=Test+Vendor');
    expect(response.status()).toBe(200);
  });

  test('should paginate vendor list', async () => {
    await page.goto(`${BASE_URL}/procurement/dashboard`);
    
    // Click next page
    await page.click('[data-testid="next-page"]');
    
    // Verify API call with page parameter
    const response = await page.waitForResponse('**/api/procurement/vendors?page=2');
    expect(response.status()).toBe(200);
  });

  test('should export vendor list as PDF', async () => {
    await page.goto(`${BASE_URL}/procurement/dashboard`);
    
    // Mock PDF export endpoint
    await page.route('**/api/procurement/vendors/export**', route => {
      route.fulfill({
        status: 200,
        headers: {
          'Content-Type': 'application/pdf',
          'Content-Disposition': 'attachment; filename="vendors.pdf"'
        },
        body: Buffer.from('mock-pdf-content')
      });
    });
    
    // Click export button
    await page.click('[data-testid="export-pdf-button"]');
    
    // Wait for download
    const download = await page.waitForEvent('download');
    expect(download.suggestedFilename()).toBe('vendors.pdf');
  });

  test('should view vendor details', async () => {
    await page.goto(`${BASE_URL}/procurement/dashboard`);
    
    // Mock vendor details API
    await page.route('**/api/procurement/vendors/vendor-1**', route => {
      route.fulfill({
        status: 200,
        body: JSON.stringify({
          id: 'vendor-1',
          vendor_name: 'Test Vendor 1',
          vendor_email: 'vendor1@example.com',
          status: 'pending',
          business_details: {
            legal_business_name: 'Test Vendor LLC',
            business_registration_number: 'REG123'
          }
        })
      });
    });
    
    // Click on vendor
    await page.click('[data-testid="vendor-vendor-1"]');
    
    // Should show vendor details modal/page
    await expect(page.getByText('Test Vendor LLC')).toBeVisible();
  });

  test('should approve vendor', async () => {
    await page.goto(`${BASE_URL}/procurement/dashboard`);
    
    // Mock approve endpoint
    await page.route('**/api/procurement/vendors/vendor-1/approve**', route => {
      route.fulfill({
        status: 200,
        body: JSON.stringify({ success: true })
      });
    });
    
    // Click approve button
    await page.click('[data-testid="approve-vendor-1"]');
    
    // Should show success toast
    await expect(page.getByText(/approved/i)).toBeVisible();
  });

  test('should reject vendor', async () => {
    await page.goto(`${BASE_URL}/procurement/dashboard`);
    
    // Mock reject endpoint
    await page.route('**/api/procurement/vendors/vendor-1/reject**', route => {
      route.fulfill({
        status: 200,
        body: JSON.stringify({ success: true })
      });
    });
    
    // Click reject button
    await page.click('[data-testid="reject-vendor-1"]');
    
    // Should show confirmation dialog
    await expect(page.getByText(/confirm rejection/i)).toBeVisible();
    
    // Confirm
    await page.click('[data-testid="confirm-reject"]');
    
    // Should show success toast
    await expect(page.getByText(/rejected/i)).toBeVisible();
  });

  test('should display activity log', async () => {
    await page.goto(`${BASE_URL}/procurement/dashboard`);
    
    // Mock activity log API
    await page.route('**/api/procurement/activity**', route => {
      route.fulfill({
        status: 200,
        body: JSON.stringify({
          activities: [
            {
              id: 'activity-1',
              action: 'vendor_created',
              vendor_id: 'vendor-1',
              timestamp: '2024-01-01T00:00:00Z',
              user: 'procurement@example.com'
            }
          ]
        })
      });
    });
    
    // Click activity log tab
    await page.click('[data-testid="activity-log-tab"]');
    
    // Should show activities
    await expect(page.getByText(/vendor_created/i)).toBeVisible();
  });

  test('should handle empty state', async () => {
    // Mock empty response
    await page.route('**/api/procurement/vendors**', route => {
      route.fulfill({
        status: 200,
        body: JSON.stringify({ vendors: [], total: 0 })
      });
    });
    
    await page.goto(`${BASE_URL}/procurement/dashboard`);
    
    // Should show empty state message
    await expect(page.getByText(/no vendors/i)).toBeVisible();
  });
});

