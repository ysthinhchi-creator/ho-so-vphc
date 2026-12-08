/* Tự sinh bởi build_web.py — phiên bản 2026.12.08.1832 */
const VER="2026.12.08.1832",CACHE="vphc-"+VER,ASSETS=["./", "HUONG_DAN.txt", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "index.html", "library.json", "manifest.webmanifest", "pack.zip", "pyodide/lxml-5.2.1-cp312-cp312-pyodide_2024_0_wasm32.whl", "pyodide/pyodide-lock.json", "pyodide/pyodide.asm.js", "pyodide/pyodide.asm.wasm", "pyodide/pyodide.js", "pyodide/python_docx-1.2.0-py3-none-any.whl", "pyodide/python_stdlib.zip", "pyodide/typing_extensions-4.11.0-py3-none-any.whl", "version.json", "worker.js"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith("vphc-")&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener("message",e=>{if(e.data==="skip")self.skipWaiting()});
self.addEventListener("fetch",e=>{
  if(e.request.method!=="GET")return;
  const u=new URL(e.request.url);if(u.origin!==location.origin)return;
  if(u.pathname.endsWith("/version.json")){e.respondWith(fetch(e.request,{cache:"no-store"}).catch(()=>caches.match(e.request)));return}
  e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)))});
