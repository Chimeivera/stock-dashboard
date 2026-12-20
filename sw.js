const CACHE='vera-stock-v2-1';
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(['./','./manifest.webmanifest','./vera-icon.svg'])));});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('vera-stock-v2-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin||!u.pathname.startsWith(new URL(self.registration.scope).pathname))return;
if(r.mode==='navigate'){e.respondWith(fetch(r).then(res=>{if(res.ok&&u.pathname===new URL(self.registration.scope).pathname){const copy=res.clone();caches.open(CACHE).then(c=>c.put('./',copy));}return res;}).catch(()=>caches.match('./').then(res=>res||new Response('離線且尚未快取',{status:503,headers:{'Content-Type':'text/plain;charset=utf-8'}}))));}
});