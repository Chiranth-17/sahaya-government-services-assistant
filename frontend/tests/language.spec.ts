import { test, expect } from '@playwright/test';

test('language switch updates the interface and survives a resumed session', async ({ page }) => {
  await page.goto('/');
  const selector = page.locator('.language-control select');

  await selector.selectOption('kn');
  await expect(page.locator('html')).toHaveAttribute('lang', 'kn');
  await expect(page.locator('.hero h1')).toContainText('ಸ್ವಲ್ಪ ಮಾರ್ಗದರ್ಶನ');

  await selector.selectOption('hi');
  await expect(page.locator('html')).toHaveAttribute('lang', 'hi');
  await expect(page.locator('.hero h1')).toContainText('थोड़ा मार्गदर्शन');

  await selector.selectOption('en');
  await page.locator('.service-card.welfare .service-start').click();
  await page.locator('dialog input[type=checkbox]').check();
  await page.locator('dialog .button.primary').click();
  await expect(page.locator('.journey-header')).toBeVisible();

  await selector.selectOption('kn');
  await expect(page.locator('.journey-header')).toContainText('ಕೆಲವು ವಿವರಗಳು');
  await page.reload();
  await expect(page.locator('.journey-header')).toBeVisible();
  await expect(selector).toHaveValue('kn');
  await expect(page.locator('html')).toHaveAttribute('lang', 'kn');
  await expect(page.locator('.journey-header')).toContainText('ಕೆಲವು ವಿವರಗಳು');

  await page.locator('.sidebar').getByRole('button', { name: 'ಸಾಲವನ್ನು ಯೋಜಿಸಿ' }).click();
  for (let i = 0; i < 3; i++) await page.locator('.journey-footer .button.primary').click();
  await expect(page.getByText('ಸಾಲದ ವೆಚ್ಚವನ್ನು ತಿಳಿಯಿರಿ.')).toBeVisible();
  await expect(page.getByText('ಸಾಲದ ಮೊತ್ತ (₹)').first()).toBeVisible();

  await selector.selectOption('hi');
  await expect(page.getByText('देखें ऋण की लागत कितनी हो सकती है।')).toBeVisible();
  await expect(page.getByText('ऋण राशि (₹)').first()).toBeVisible();
});
