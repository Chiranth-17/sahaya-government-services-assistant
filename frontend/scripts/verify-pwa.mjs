import { spawn } from 'node:child_process';
import { writeFile } from 'node:fs/promises';
import { chromium } from '@playwright/test';

// Run after npm run build. This checks real production service-worker behaviour.
const origin = 'http://127.0.0.1:4178';
const server = spawn(
  process.execPath,
  [
    'node_modules/vite/bin/vite.js',
    'preview',
    '--host',
    '127.0.0.1',
    '--port',
    '4178',
    '--strictPort',
  ],
  { windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'] },
);
let browser;
try {
  await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error('Preview server did not start.')), 15000);
    server.stdout.on('data', (chunk) => {
      if (chunk.toString().includes(origin)) {
        clearTimeout(timer);
        resolve();
      }
    });
    server.once('exit', (code) => {
      clearTimeout(timer);
      reject(new Error(`Preview server exited (${code}).`));
    });
  });
  browser = await chromium.launch();
  const context = await browser.newContext();
  const page = await context.newPage();
  page.on('pageerror', (error) => console.error(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') console.error(message.text());
  });
  await page.goto(origin);
  console.log('Loaded production shell. Waiting for service worker.');
  await page.evaluate(async () => {
    await Promise.race([
      navigator.serviceWorker.ready,
      new Promise((_, reject) =>
        setTimeout(() => reject(new Error('Service worker did not activate in20 seconds.')), 20000),
      ),
    ]);
  });
  console.log('Service worker active. Checking cache.');
  const cached = await page.evaluate(async () => {
    const urls = [];
    for (const name of await caches.keys())
      for (const request of await (await caches.open(name)).keys())
        urls.push(new URL(request.url).pathname);
    return urls;
  });
  if (
    !cached.some((path) => path.startsWith('/assets/')) ||
    cached.some((path) => path.startsWith('/api'))
  )
    throw new Error('Only the complete public shell should be cached.');
  await context.setOffline(true);
  await page.reload();
  await page.getByRole('heading', { level: 1 }).filter({ hasText: 'A little guidance.' }).waitFor();
  await page.getByText('Service disconnected', { exact: true }).waitFor();
  const evidence = {
    generated_at: new Date().toISOString(),
    shell_available_offline: true,
    api_and_personal_data_cached: false,
    cached_paths: cached,
    note: 'Production preview test. Offline personal workflows require reconnecting; only the public app shell is available offline.',
  };
  await writeFile('../docs/PWA_TEST_RESULTS.json', JSON.stringify(evidence, null, 2));
  console.log('PWA checks passed: offline public shell available; no API or personal data cached.');
} finally {
  await browser?.close();
  server.kill();
}
