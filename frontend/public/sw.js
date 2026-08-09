// Minimal PWA service worker: runtime cache for the app shell (static
// assets), always network-first for API/websocket/uploads traffic so
// data never goes stale. No build-time asset manifest needed - this
// caches whatever gets requested, which is enough for "installable +
// works if you briefly lose signal", not full offline-first.
const CACHE = "matrimony-shell-v1";
const SKIP_PATTERNS = [/^\/api\//, /^\/ws\//, /^\/uploads\//];

self.addEventListener("install", (event) => {
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))),
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  if (event.request.method !== "GET" || url.origin !== self.location.origin) return;
  if (SKIP_PATTERNS.some((re) => re.test(url.pathname))) return;

  event.respondWith(
    caches.open(CACHE).then(async (cache) => {
      const cached = await cache.match(event.request);
      const networkFetch = fetch(event.request)
        .then((resp) => {
          if (resp.ok) cache.put(event.request, resp.clone());
          return resp;
        })
        .catch(() => cached);
      return cached || networkFetch;
    }),
  );
});
