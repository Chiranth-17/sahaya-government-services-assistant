import { test, expect } from '@playwright/test';
import type { Page } from '@playwright/test';

async function start(page: Page, service: string) {
  await page.goto('/');
  await page.locator(`.service-card.${service} .service-start`).click();
  await expect(page.locator('dialog')).toBeVisible();
  const agree = page.locator('dialog .button.primary');
  await expect(agree).toBeDisabled();
  await page.locator('dialog input[type=checkbox]').check();
  await agree.click();
  await expect(page.locator('.journey-header')).toBeVisible();
}

async function advance(page: Page) {
  const current = await page.locator('.journey-header .badge').textContent();
  await page.locator('.journey-footer .button.primary').click();
  await expect(page.locator('.journey-header .badge')).not.toHaveText(current ?? '');
}

test('consent is explicit and the complete manual welfare journey reaches reviewed summary', async ({
  page,
}) => {
  await start(page, 'welfare');
  await page.getByLabel('Age', { exact: true }).fill('32');
  await page.getByLabel('Do you work in the unorganised sector?').selectOption('true');
  await page.getByLabel('Are you a member of EPFO?').selectOption('false');
  await page.getByLabel('Are you a member of ESIC?').selectOption('false');
  await page.getByLabel('Are you an income tax payer?').selectOption('false');
  await page.getByRole('button', { name: 'Check the criteria', exact: true }).click();
  await expect(page.locator('.result-card')).toBeVisible();
  await expect(page.locator('.result-card')).not.toContainText('[object Object]');
  await expect(page.locator('.result-card')).toContainText('Age is at least 16');
  await expect(page.locator('.result-card .rule-conflict')).toContainText(
    'Official sources differ',
  );
  await advance(page); // extraction
  await expect(page.getByText('No document uploaded.', { exact: false })).toBeVisible();
  await advance(page); // understand
  await page.getByLabel('Your question', { exact: true }).fill('EMI');
  await page.getByRole('button', { name: 'Explain simply', exact: true }).click();
  await expect(page.locator('.answer-card .source-line a').first()).toBeVisible();
  await advance(page); // assist
  await advance(page); // review
  const completeReview = page.locator('.journey-footer .button.primary');
  await expect(completeReview).toBeDisabled();
  await page.locator('.review-checkbox input').check();
  await completeReview.click();
  await expect(
    page.getByRole('button', { name: 'Open official portal', exact: true }),
  ).toBeVisible();
  const pdf = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Download summary PDF', exact: true }).click();
  expect((await pdf).suggestedFilename()).toBe('sahaya-summary.pdf');
});

test('Kannada mobile manual journey and navigation remain usable', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/');
  await page.getByLabel('Language', { exact: true }).selectOption('kn');
  await expect(page.locator('html')).toHaveAttribute('lang', 'kn');
  await page.locator('.service-card.welfare .service-start').click();
  await page.locator('dialog input[type=checkbox]').check();
  await page.locator('dialog .button.primary').click();
  await expect(page.locator('.journey-header')).toBeVisible();
  for (let i = 0; i < 4; i++) await advance(page);
  await expect(page.locator('.review-checkbox')).toBeVisible();
  await page.locator('.review-checkbox input').check();
  await page.locator('.journey-footer .button.primary').click();
  await expect(page.getByRole('button', { name: 'ಅಧಿಕೃತ ತಾಣ ತೆರೆಯಿರಿ', exact: true })).toBeVisible();
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth > window.innerWidth,
  );
  expect(overflow).toBe(false);
});

test('synthetic document fields are unconfirmed until individually reviewed', async ({ page }) => {
  await start(page, 'welfare');
  await page.getByRole('button', { name: 'Use synthetic sample', exact: true }).click();
  await expect(page.getByText('document(s) extracted.', { exact: false })).toBeVisible();
  await advance(page);
  const fields = page.locator('.field-review');
  expect(await fields.count()).toBeGreaterThan(0);
  await expect(
    fields.first().getByRole('button', { name: 'Confirm this field', exact: true }),
  ).toBeEnabled();
  const firstValue = fields
    .filter({ has: page.getByRole('heading', { name: 'name', exact: true }) })
    .locator('input');
  await firstValue.fill('Ravi Edited');
  const count = await fields.count();
  for (let i = 0; i < count; i++)
    await fields.nth(i).getByRole('button', { name: 'Confirm this field', exact: true }).click();
  await expect(fields.first()).toHaveClass(/is-confirmed/);
  await advance(page);
  await advance(page);
  await expect(page.getByLabel('Age', { exact: true })).toHaveValue('32');
  await advance(page);
  await expect(page.locator('.review-table')).toContainText('Ravi Edited');
});

test('EMI calculator uses the API and tax calculator shows verified-rules gate', async ({
  page,
}) => {
  await start(page, 'loan');
  await page.getByRole('button', { name: 'Calculate EMI', exact: true }).click();
  await expect(page.getByTestId('emi-result')).toContainText('8,884.88');
  await page.getByText('Show calculation & assumptions', { exact: true }).click();
  await expect(page.locator('.formula')).toBeVisible();
  await page.getByRole('button', { name: 'Compare offers', exact: true }).click();
  await expect(page.locator('.comparison-results .best')).toBeVisible();
  await page
    .locator('.loan-tool > form')
    .first()
    .getByLabel('Loan amount (₹)', { exact: true })
    .fill('150000');
  await page.getByRole('button', { name: 'Calculate EMI', exact: true }).click();
  await expect(page.getByTestId('emi-result')).toContainText('13,327.32');
  await page.reload();
  await expect(
    page.locator('.loan-tool > form').first().getByLabel('Loan amount (₹)', { exact: true }),
  ).toHaveValue('150000');
  for (let i = 0; i < 4; i++) await advance(page);
  await expect(page.locator('.saved-estimates')).toContainText('13,327.32');
  await page
    .locator('.sidebar')
    .getByRole('button', { name: 'Understand your taxes', exact: true })
    .click();
  await page.getByRole('button', { name: 'Check estimate availability', exact: true }).click();
  await expect(page.locator('.tool-section [role=status]')).toContainText(
    /unverified|verification|TODO|verified/i,
  );
});

test('deletion clears the capability and saved session data', async ({ page }) => {
  await start(page, 'welfare');
  await page.getByLabel('Age', { exact: true }).fill('55');
  await page.getByRole('button', { name: 'Check the criteria', exact: true }).click();
  await expect(page.locator('.result-card')).toBeVisible();
  await page.reload();
  await expect(page.locator('.journey-header')).toBeVisible();
  await expect(page.getByLabel('Age', { exact: true })).toHaveValue('55');
  await page
    .locator('.sidebar')
    .getByRole('button', { name: 'Privacy & control', exact: true })
    .click();
  page.once('dialog', (dialog) => void dialog.accept());
  await page.getByRole('button', { name: 'Delete all my data', exact: true }).click();
  await expect(
    page.getByText('Your session and its data have been deleted.', { exact: true }),
  ).toBeVisible();
  expect(await page.evaluate(() => sessionStorage.getItem('sahaya.session'))).toBeNull();
});

test('capture desktop and mobile public dashboard', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 1100 });
  await page.goto('/');
  await expect(page.getByRole('heading', { level: 1 })).toContainText('A little guidance.');
  await page.screenshot({ path: '../docs/screenshots/dashboard-desktop.png', fullPage: true });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({ path: '../docs/screenshots/dashboard-mobile.png', fullPage: true });
});

test('old knowledge sources show a recheck warning and Low displayed confidence', async ({
  page,
}) => {
  await page.clock.install({ time: new Date('2027-07-01T12:00:00Z') });
  await page.goto('/');
  await page
    .locator('.assistant-card')
    .getByRole('button', { name: 'Ask a question', exact: true })
    .click();
  await page.locator('dialog input[type=checkbox]').check();
  await page.locator('dialog .button.primary').click();
  await page.getByLabel('Your question', { exact: true }).fill('EMI');
  await page.getByRole('button', { name: 'Explain simply', exact: true }).click();
  await expect(page.locator('.answer-card .source-warning')).toContainText(
    'Source needs rechecking',
  );
  await expect(page.locator('.answer-card .source-line .confidence')).toContainText('Low');
});
