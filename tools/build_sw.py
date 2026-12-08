"""오프라인용 sw.js 를 만든다. index.html이나 글꼴을 고쳤으면 올리기 전에 꼭 다시 실행한다.  사용: python build_sw.py"""
import hashlib, json, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
files = ['index.html', 'manifest.webmanifest'] + sorted(p.relative_to(root).as_posix() for d in ('fonts', 'icons') for p in (root / d).iterdir())
h = hashlib.sha256()
for f in files:
    # 줄바꿈(CRLF/LF) 차이로 버전이 달라지지 않게 글자 파일은 맞춰서 센다
    b = (root / f).read_bytes()
    h.update(f.encode() + (b if f.endswith(('.woff2', '.png')) else b.replace(b'\r\n', b'\n')))
version = h.hexdigest()[:10]

(root / 'sw.js').write_text('''/* tools/build_sw.py 가 만든 파일. 직접 고치지 않는다. */
const CACHE = 'pilsa-%s';
const FILES = %s;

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
''' % (version, json.dumps(files, ensure_ascii=False, indent=2)), 'utf-8', newline='\n')
print('sw.js', version, len(files), 'files')
