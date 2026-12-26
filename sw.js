/*
  블랙 시계 – offline-first Service Worker.

  Local assets are precached on install and answered from the cache first,
  so the app opens and runs with no network. The DSEG webfont files requested
  from the CDN are cached at runtime on first successful load; when they are
  unavailable the page falls back to a local monospace font.

  When files change, bump VERSION so clients pick up the new cache.
*/
const VERSION = "v1";
const CACHE = "black-clock-" + VERSION;

const PRECACHE = [
  "./",
  "./index.html",
  "./manifest.json",
  "./icon-192.png",
  "./icon-512.png",
  "./icon-maskable-192.png",
  "./icon-maskable-512.png",
  "./icon.svg"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(CACHE)
      .then((cache) => cache.addAll(PRECACHE))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((key) => key.indexOf("black-clock-") === 0 && key !== CACHE)
            .map((key) => caches.delete(key))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;

  const url = new URL(request.url);
  if (url.protocol !== "http:" && url.protocol !== "https:") return;

  // Cache-first for everything (same-origin shell + CDN font assets).
  event.respondWith(cacheFirst(request));
});

async function cacheFirst(request) {
  const cache = await caches.open(CACHE);

  // For page navigations, serve the cached app shell regardless of query string.
  if (request.mode === "navigate") {
    const shell = (await cache.match(request, { ignoreSearch: true })) ||
                  (await cache.match("./index.html")) ||
                  (await cache.match("./"));
    if (shell) return shell;
  }

  const cached = await cache.match(request, { ignoreSearch: true });
  if (cached) return cached;

  try {
    const response = await fetch(request);
    if (response && (response.ok || response.type === "opaque")) {
      // Only keep successful responses; opaque CDN responses are fine for fonts/CSS.
      cache.put(request, response.clone()).catch(() => {});
    }
    return response;
  } catch (err) {
    if (request.mode === "navigate") {
      const fallback = (await cache.match("./index.html")) || (await cache.match("./"));
      if (fallback) return fallback;
    }
    throw err;
  }
}
