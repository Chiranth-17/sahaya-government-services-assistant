import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import { mkdir, writeFile } from 'node:fs/promises';

test('WCAG AA audit of dashboard, consent, extraction, explanation, estimate and final review', async ({
  page,
}) => {
  test.setTimeout(90000);
  await page.setViewportSize({ width: 375, height: 812 });
  const states: { state: string; violations: unknown[]; incomplete: unknown[]; passes: number }[] =
    [];
  async function audit(state: string) {
    const result = await new AxeBuilder({ page })
      .withTags(['wcag2a', 'wcag2aa', 'wcag21aa'])
      .analyze();
    states.push({
      state,
      violations: result.violations,
      incomplete: result.incomplete,
      passes: result.passes.length,
    });
  }
  await page.goto('/');
  await expect(page.locator('.health')).toContainText('connected');
  await audit('dashboard375');
  await page.locator('.service-card.welfare .service-start').click();
  await audit('consent375');
  await page.screenshot({ path: '../docs/screenshots/consent-mobile.png', fullPage: true });
  await page.locator('dialog input[type=checkbox]').check();
  await page.locator('dialog .button.primary').click();
  await expect(page.locator('.journey-header')).toBeVisible();
  await page.getByRole('button', { name: 'Use synthetic sample', exact: true }).click();
  await expect(page.getByText('document(s) extracted.', { exact: false })).toBeVisible();
  await page.locator('.journey-footer .button.primary').click();
  await expect(page.locator('.field-review').first()).toBeVisible();
  await audit('extraction375');
  const fields = page.locator('.field-review');
  for (let i = 0; i < (await fields.count()); i++)
    await fields.nth(i).getByRole('button', { name: 'Confirm this field', exact: true }).click();
  await page.locator('.journey-footer .button.primary').click();
  await page.getByLabel('Your question', { exact: true }).fill('EMI');
  await page.getByRole('button', { name: 'Explain simply', exact: true }).click();
  await expect(page.locator('.answer-card')).toBeVisible();
  await audit('explanation375');
  await page.locator('.journey-footer .button.primary').click();
  await page.locator('.journey-footer .button.primary').click();
  await expect(page.locator('.review-checkbox input')).toBeEnabled();
  await audit('finalReview375');
  await page.getByRole('button', { name: 'Increase text size', exact: true }).click();
  await expect(page.locator('html')).toHaveCSS('font-size', '18px');
  expect(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)).toBe(false);
  await audit('finalReview375LargeText');
  await page.getByRole('button', { name: 'Toggle navigation', exact: true }).click();
  await page
    .locator('.mobile-nav')
    .getByRole('button', { name: 'Plan a loan', exact: true })
    .click();
  await page.getByRole('button', { name: 'Calculate EMI', exact: true }).click();
  await expect(page.getByTestId('emi-result')).toBeVisible();
  await audit('loanEstimate375LargeText');
  await mkdir('../docs/screenshots', { recursive: true });
  await writeFile(
    '../docs/ACCESSIBILITY_AUDIT.json',
    JSON.stringify(
      {
        generated_at: new Date().toISOString(),
        tool: 'axe-core via @axe-core/playwright',
        note: 'Automated checks only. Select background-image incompletes require manual contrast review. Not participant or complete WCAG validation.',
        states,
      },
      null,
      2,
    ),
  );
  const failures = states.flatMap((state) =>
    state.violations.map((violation) => ({ state: state.state, violation })),
  );
  expect(failures, JSON.stringify(failures, null, 2)).toEqual([]);
});
