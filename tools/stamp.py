#!/usr/bin/env python3
"""Run from the repo root after any change to the game: rewrites sw.js so phones notice the new version."""
import glob,hashlib,json
F=['index.html','manifest.webmanifest']+sorted(glob.glob('*.js')+glob.glob('*.json')+glob.glob('*.webp')+glob.glob('*.jpg')+glob.glob('*.png')+glob.glob('ground/*')+glob.glob('vendor/*')+glob.glob('icons/icon-*'))
F=[f for f in F if f!='sw.js'];h=hashlib.sha256()
for f in F:h.update(f.encode()+open(f,'rb').read())
open('sw.js','w').write("""// Offline play. Written by tools/stamp.py: do not edit by hand.
const NAME = 'sixty-four-fields-%s', FILES = %s;
addEventListener('install', e => e.waitUntil(caches.open(NAME).then(c => c.addAll(['./', ...FILES].map(f => new Request(f, { cache: 'reload' }))))));
addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('sixty-four-fields-') && n !== NAME).map(n => caches.delete(n)))).then(() => clients.claim())));
addEventListener('message', e => { if (e.data === 'go') skipWaiting(); });
addEventListener('fetch', e => { const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return; e.respondWith(caches.open(NAME).then(c => c.match(e.request, { ignoreSearch: true })).then(r => r || fetch(e.request))); });
"""%(h.hexdigest()[:12],json.dumps(F)));print('sw.js stamped,',len(F),'files')
