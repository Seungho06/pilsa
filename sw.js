/* tools/build_sw.py 가 만든 파일. 직접 고치지 않는다. */
const CACHE = 'pilsa-59a7a1abfd';
const FILES = [
  "index.html",
  "manifest.webmanifest",
  "fonts/bodoni.woff2",
  "fonts/book.woff2",
  "fonts/garamond-italic.woff2",
  "fonts/garamond.woff2",
  "fonts/geometric.woff2",
  "fonts/grotesk.woff2",
  "fonts/hand.woff2",
  "fonts/ko-bold.woff2",
  "fonts/ko-sans.woff2",
  "fonts/ko-serif.woff2",
  "fonts/oldprint.woff2",
  "fonts/pilsa-print.woff2",
  "fonts/poster.woff2",
  "fonts/typewriter.woff2",
  "icons/apple-touch-icon.png",
  "icons/icon-192.png",
  "icons/icon-512.png"
];

// 새 버전이 나오면 모든 파일을 한꺼번에 새로 받아 둔다. 하나라도 실패하면 쓰던 버전을 그대로 쓴다.
self.addEventListener('install', e => e.waitUntil((async () => {
  const cache = await caches.open(CACHE);
  await cache.addAll(['./', ...FILES].map(f => new Request(f, { cache: 'reload' })));
  await self.skipWaiting();
})()));

self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const key of await caches.keys()) if (key.startsWith('pilsa-') && key !== CACHE) await caches.delete(key);
  await self.clients.claim();
})()));

// 저장해 둔 파일이 있으면 그것을 먼저 쓴다(인터넷이 없어도 열린다).
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    return await cache.match(e.request, { ignoreSearch: true })
      || (e.request.mode === 'navigate' && await cache.match('./'))
      || fetch(e.request);
  })());
});
