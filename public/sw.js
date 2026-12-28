/* WorkWorth offline cache. Bump comes from the asset version hash. */
const CACHE = "workworth-3296505c28";
const CORE = ["/", "/tools/", "/guides/", "/hourly-rate-calculator/", "/freelance-project-pricing-calculator/", "/freelance-income-calculator/", "/upwork-fee-calculator/", "/platform-fee-calculator/", "/freelance-quote-generator/", "/freelance-invoice-generator/", "/monthly-retainer-calculator/", "/billable-hours-calculator/", "/day-rate-calculator/", "/rate-raise-calculator/", "/tax-set-aside-calculator/", "/late-fee-calculator/", "/assets/css/site.css?v=3296505c28", "/assets/js/app.mjs?v=3296505c28", "/assets/js/calculators.mjs", "/assets/mark.svg", "/manifest.webmanifest"];
self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (event) => {
  event.waitUntil(caches.keys().then((keys) => Promise.all(
    keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))
  )).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  if (event.request.method !== "GET" || url.origin !== self.location.origin) return;
  event.respondWith(
    fetch(event.request).then((response) => {
      const copy = response.clone();
      caches.open(CACHE).then((cache) => cache.put(event.request, copy));
      return response;
    }).catch(() => caches.match(event.request).then((hit) => hit || caches.match("/")))
  );
});
