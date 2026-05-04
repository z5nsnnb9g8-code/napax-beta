const CACHE='napax-logo-colors-v3';
const ASSETS=['/','/dashboard','/static/css/style.css','/static/js/main.js','/static/img/logo.png','/static/icons/icon-192.png','/static/icons/icon-512.png','/static/icons/avatar.svg','/static/sounds/ambulance_siren.wav','/static/manifest.webmanifest'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;e.respondWith(fetch(e.request).then(r=>{let copy=r.clone();caches.open(CACHE).then(c=>c.put(e.request,copy));return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match('/dashboard'))))});
