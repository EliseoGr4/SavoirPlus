/* Savoir+ — service worker (application installable, lecture hors ligne des cours enregistrés). */
const VERSION = "savoir-v2.0";
const STATIC_CACHE = VERSION + "-static";
const OFFLINE_CACHE = "savoir-offline";  // cours enregistrés par l'apprenant (page + PDF)
const PRECACHE = {{ precache|safe }};
const OFFLINE_URL = "{{ offline_url }}";

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(STATIC_CACHE).then((c) => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k.endsWith("-static") && k !== STATIC_CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // Fichiers statiques : cache d'abord.
  if (url.pathname.startsWith("/static/")) {
    event.respondWith(caches.match(req).then((hit) => hit || fetch(req).then((res) => {
      if (res.ok) { const copy = res.clone(); caches.open(STATIC_CACHE).then((c) => c.put(req, copy)); }
      return res;
    })));
    return;
  }
  // Pages et PDF : réseau d'abord, puis copie enregistrée hors ligne, puis page « hors ligne ».
  event.respondWith(
    fetch(req).catch(() =>
      caches.open(OFFLINE_CACHE).then((c) => c.match(req, { ignoreSearch: url.pathname.includes("/fichier/") }))
        .then((hit) => hit || (req.mode === "navigate" ? caches.match(OFFLINE_URL) : Response.error()))
    )
  );
});
