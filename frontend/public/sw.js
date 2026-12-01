// Deliberately cache only the public shell. API calls and uploaded files never enter CacheStorage.
const CACHE = 'sahaya-shell-v2';
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE).then(async (cache) => {
      await cache.addAll(['/', '/icon.svg', '/manifest.webmanifest']);
      const shell = await cache.match('/');
      const html = await shell.text();
      const assets = [...html.matchAll(/(?:src|href)="(\/assets\/[^"?#]+)"/g)].map(
        (match) => match[1],
      );
      await cache.addAll([...new Set(assets)]);
    }),
  );
  self.skipWaiting();
});
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))),
      ),
  );
  self.clients.claim();
});
self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);
  if (
    event.request.method !== 'GET' ||
    url.origin !== self.location.origin ||
    url.pathname.startsWith('/api')
  )
    return;
  const shell =
    ['/', '/icon.svg', '/manifest.webmanifest'].includes(url.pathname) ||
    url.pathname.startsWith('/assets/');
  if (!shell || url.search) return;
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        if (response.ok && response.type === 'basic') {
          const copy = response.clone();
          event.waitUntil(caches.open(CACHE).then((cache) => cache.put(event.request, copy)));
        }
        return response;
      })
      .catch(() => caches.match(event.request, { ignoreVary: true })),
  );
});
