/* Cashflow service worker: lets the app open offline and receive bank files shared from other apps.
   Your transactions never pass through here; they stay in the page's own storage. */
const VERSION = 'cashflow-fb237c2393';
const SHELL = ['./', './qrcode.min.js', './favicon-32.png', './apple-touch-icon.png', './maskable-192.png', './manifest.webmanifest', './icon-192.png', './icon-512.png', './maskable-512.png', './favicon.svg'];
const SHARE = 'cashflow-share', FONTS = 'cashflow-fonts';

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION && /^cashflow-[0-9a-f]{10}$/.test(k)).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method === 'POST' && url.origin === location.origin && url.pathname.endsWith('/share-target')) {
    e.respondWith(receiveShare(req));
    return;
  }
  if (req.method !== 'GET') return;

  // The page itself: try the network so updates arrive, fall back to the saved copy when offline.
  if (req.mode === 'navigate') {
    e.respondWith((async () => {
      const cache = await caches.open(VERSION);
      try {
        const res = await Promise.race([fetch(req), new Promise((_, no) => setTimeout(() => no(new Error('slow')), 4000))]);
        if (res.ok && !res.redirected && url.pathname === new URL(self.registration.scope).pathname) cache.put('./', res.clone()).catch(() => {});
        if (res.status >= 500) return (await cache.match('./')) || res;
        return res;
      } catch (err) {
        return (await cache.match('./')) || Response.error();
      }
    })());
    return;
  }

  // Icons and the manifest: saved copy first.
  if (url.origin === location.origin) {
    e.respondWith(caches.match(req).then(hit => hit || fetch(req)));
    return;
  }

  // The typeface: saved copy first, refreshed in the background.
  if (/(^|\.)fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)) {
    e.respondWith(caches.open(FONTS).then(async cache => {
      const hit = await cache.match(req);
      const net = fetch(req).then(res => { if (res.ok || res.type === 'opaque') cache.put(req, res.clone()); return res; }).catch(() => hit);
      return hit || net;
    }));
  }
});

// Files shared to the installed app (Share > Cashflow) are parked here until the page picks them up.
async function receiveShare(req) {
  try {
    const form = await req.formData(), cache = await caches.open(SHARE);
    let i = 0;
    for (const f of form.getAll('files')) {
      if (typeof f === 'string') continue;
      await cache.put(new URL('./shared/' + (i++), self.registration.scope).href, new Response(f, {
        headers: { 'x-name': encodeURIComponent(f.name || 'shared file'), 'content-type': f.type || 'application/octet-stream' }
      }));
    }
  } catch (err) { /* the page will say nothing arrived */ }
  return Response.redirect(new URL('./?shared=1', self.registration.scope).href, 303);
}
