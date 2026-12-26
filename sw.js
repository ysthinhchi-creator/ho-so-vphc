/* Tự sinh bởi build_web.py — phiên bản 2026.12.26.1044 */
const VER="2026.12.26.1044",CACHE="vphc-"+VER,ASSETS=["./", "HUONG_DAN.txt", "README.md", "config.js", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "index.html", "library.json", "lxml-5.2.1-cp312-cp312-pyodide_2024_0_wasm32.whl", "manifest.webmanifest", "meta.json", "pack.zip", "pyodide-lock.json", "pyodide.asm.js", "pyodide.asm.wasm", "pyodide.js", "python_docx-1.2.0-py3-none-any.whl", "python_stdlib.zip", "typing_extensions-4.11.0-py3-none-any.whl", "vault.js", "version.json", "worker.js"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith("vphc-")&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener("message",e=>{if(e.data==="skip")self.skipWaiting()});
self.addEventListener("fetch",e=>{
  if(e.request.method!=="GET")return;
  const u=new URL(e.request.url);if(u.origin!==location.origin)return;
  if(u.pathname.endsWith("/version.json")){e.respondWith(fetch(e.request,{cache:"no-store"}).catch(()=>caches.match(e.request)));return}
  e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)))});
