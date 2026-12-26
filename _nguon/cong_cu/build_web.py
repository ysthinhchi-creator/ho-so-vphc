# -*- coding: utf-8 -*-
"""Dựng BẢN WEB (chạy hoàn toàn trong trình duyệt, cài như app, tự cập nhật) vào thư mục "Bản web".
Chạy:  python -X utf8 build_web.py ["ghi chú phiên bản"]
Kết quả là một thư mục tĩnh: đưa lên bất kỳ nơi lưu trữ web nào (Cloudflare Pages, Netlify, GitHub Pages…) là có link."""
import sys, re, json, zipfile, subprocess, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import os
import lam_sach
# Mặc định: dựng vào "Bản web" cạnh thư mục này. Trên đám mây (GitHub Actions) đặt VPHC_OUT / VPHC_TPL.
OUT = Path(os.environ["VPHC_OUT"]) if os.environ.get("VPHC_OUT") else HERE.parent / "Bản web"
TPL = Path(os.environ["VPHC_TPL"]) if os.environ.get("VPHC_TPL") else HERE.parent / "biểu mẫu mới chuẩn"
NOTE = sys.argv[1] if len(sys.argv) > 1 else "Cập nhật công cụ"
VER = datetime.datetime.now().strftime("%Y.%m.%d.%H%M")

if not (OUT / "pyodide.asm.wasm").exists():
    sys.exit("Thiếu các file pyodide trong Bản web (lõi Python chạy trong trình duyệt).")


def w(rel, text):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- 1. gói mã + mẫu biểu
with zipfile.ZipFile(OUT / "pack.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in ("core", "engine", "mapping", "render", "webapi", "mau_them", "thuvien"):
        z.write(HERE / (f + ".py"), "app/" + f + ".py")
    n = 0
    for p in sorted(TPL.glob("*.docx")):
        if not p.name.startswith("~$"):
            z.writestr("mau/" + p.name, lam_sach.sach(p))
            n += 1
print("pack.zip:", n, "mẫu")

# ---------------------------------------------------------------- 2. thư viện luật (tĩnh)
import luat
docs = luat.load_all()
import kiem_tham_quyen
canh_bao = kiem_tham_quyen.canh_bao()
if canh_bao["muc"]:
    print("CẦN ĐỐI CHIẾU:", "; ".join(m["noi_dung"] for m in canh_bao["muc"]))
(OUT / "library.json").write_text(json.dumps(dict(docs=docs, cu=luat.load_cu(), superseded=list(luat.SUPERSEDED), canh_bao=canh_bao), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
luat_date = {d["van_ban"]["so"]: d["van_ban"].get("cap_nhat", "") for d in docs}
print("library.json:", sum(len(d["entries"]) for d in docs), "hành vi")

# danh mục biểu mẫu, ô nhập dựng sẵn: mở lên là thấy ngay giao diện, không phải chờ Python
import core, render
_tpl = core.scan_templates(TPL)
_m = core.meta()
for _f in _m["forms"]:
    _f["status"], _f["file"] = _tpl[_f["code"]]["status"], _tpl[_f["code"]]["file"]
w("meta.json", json.dumps(dict(meta=_m, css=render.PAGE_CSS), ensure_ascii=False))

# ---------------------------------------------------------------- 3. giao diện
html = (HERE / "web" / "index.html").read_text(encoding="utf-8")


def rep(old, new, count=1):
    global html
    if html.count(old) != count:
        sys.exit(f"Không tìm thấy đúng {count} chỗ cần sửa: {old[:70]!r} (thấy {html.count(old)})")
    html = html.replace(old, new)


rep('</span> Đang dựng bản xem trước…</div>', '</span> <span id="pv-cho">Đang mở bộ dựng văn bản… Bạn có thể nhập liệu ngay.</span></div>')
rep('it.ok&&it.path?h("button",{class:"btn sm",onclick:()=>api("/api/open",{path:it.path})},"Mở"):null,', "null,")
rep('h("a",{class:"btn sm",style:"text-decoration:none",href:"/download?path="+encodeURIComponent(it.path),download:true},"Tải")',
    'h("button",{class:"btn sm",onclick:()=>window.__dl(it.path)},"Tải")')
rep('h("button",{class:"btn",onclick:openRoot},ic("folder")," Thư mục tổng"),h("button",{class:"btn pri",onclick:()=>openDir(r.folder)},ic("folder-open")," Mở thư mục hồ sơ này")',
    'window.__shareBtn&&window.__shareBtn(r.report),h("button",{class:"btn pri",onclick:()=>{const z=r.report.find(x=>x.code==="zip");if(z&&z.path)window.__dl(z.path)}},ic("folder-open")," Tải tất cả (.zip)")')
rep("if(o.open)openDir(r.folder);", 'if(o.open){const z=r.report.find(x=>x.code==="zip");if(z&&z.path)window.__dl(z.path)}')
rep('opt("open","Mở thư mục sau khi xuất","")', 'opt("open","Tự tải gói .zip về máy ngay","Các file cũng có nút Tải riêng trong bảng kết quả")')
rep('opt("zip","Nén tất cả thành 1 file .zip","Tiện gửi cả bộ hồ sơ"),', "")
rep("lưu vào thư mục “Hồ sơ đã lập / ${caseName()}”", "tải về máy với tên “${caseName()}”")
# --- hồ sơ: tải từng hồ sơ / sao lưu tất cả / mở từ file (chỉ bản web)
rep('d.append(h("div",{style:"padding:16px;color:#7f7471"},"Chưa có hồ sơ nào được lưu."),toolsRow(d));d.classList.add("show");return}',
    'd.append(h("div",{style:"padding:16px;color:#7f7471"},"Chưa có hồ sơ nào được lưu."),toolsRow(d));if(window.__caseFoot)d.append(window.__caseFoot(d));d.classList.add("show");return}')
rep('d.append(q,fl,box);', 'd.append(q,fl,box);if(window.__caseFoot)d.append(window.__caseFoot(d));')
rep('h("button",{title:"Xoá",onclick:async ev=>',
    'window.__caseDl?h("button",{title:"Tải hồ sơ này về máy (file .vphc.json)",style:"color:#bd2921",onclick:ev=>{ev.stopPropagation();window.__caseDl(c.name)}},ic("download")):null,h("button",{title:"Xoá",onclick:async ev=>')
rep("</head>", '<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#8f0d1f">'
    '<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes">'
    '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="Hồ sơ VPHC">'
    '<link rel="apple-touch-icon" href="icon-192.png">'
    '<style>#bWord,#bQuit,#bRoot{display:none!important}#vboot{position:fixed;inset:0;background:#8f0d1ff2;color:#fff;display:flex;flex-direction:column;'
    'align-items:center;justify-content:center;gap:10px;z-index:9999;font:15px Segoe UI,system-ui,sans-serif;text-align:center;padding:20px}'
    '#vboot small{opacity:.75;max-width:420px}#vupd{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);background:#7a1616;color:#fff;'
    'padding:10px 14px;border-radius:10px;box-shadow:0 8px 26px #0006;display:none;gap:12px;align-items:center;z-index:9998;font:14px Segoe UI,system-ui,sans-serif}'
    '#vupd button{background:#f2c94c;color:#7a1616;border:0;border-radius:7px;padding:6px 12px;font-weight:700;cursor:pointer}</style></head>')

SHIM = r"""
<script>
/* ===== BẢN WEB: thay máy chủ cục bộ bằng Python chạy ngay trong trình duyệt. Hồ sơ chỉ nằm trên máy này (localStorage). ===== */
(()=>{
const LS=localStorage,rf=window.fetch.bind(window);
const V=window.VPHC_VAULT||null;   /* có tài khoản (Supabase) → lưu mã hóa trên máy chủ; không có → lưu cục bộ */
const LSDB={get:k=>{try{const v=JSON.parse(LS.getItem(k));return v==null?undefined:v}catch(e){return undefined}},set:(k,v)=>LS.setItem(k,JSON.stringify(v)),del:k=>LS.removeItem(k),keys:p=>Object.keys(LS).filter(k=>k.startsWith(p))};
const DB=V?V.DB:LSDB;
const jget=(k,d)=>{const v=DB.get(k);return v===undefined?d:v};
const jset=(k,v)=>DB.set(k,v);
const p2=n=>String(n).padStart(2,"0");
const dmy=t=>{const d=new Date(t);return p2(d.getDate())+"/"+p2(d.getMonth()+1)+"/"+d.getFullYear()};
const hm=t=>{const d=new Date(t);return p2(d.getHours())+":"+p2(d.getMinutes())};
const SEED={defaults:{dia_danh:"Thành phố Hồ Chí Minh",cn_quoctich:"Việt Nam",qd_hieu_luc:"ngày ký",han_nop_phat:"10",ma_co_quan:"0090000918",so_tk_nsnn:"7111.0.1053629",ma_chuong:"009",ma_tieu_muc:"4278"},presets:[],history:[],counters:{}};
const getSet=()=>jget("vphc_settings",null)||JSON.parse(JSON.stringify(SEED));
const safe=s=>(String(s||"").replace(/[\\/:*?"<>|]+/g," ").replace(/^[ .]+|[ .]+$/g,"")).slice(0,80)||"Hồ sơ mới";
const CK="vphc_case:",VK="vphc_ver:";
/* --- bản cũ của từng hồ sơ: nén lại, giữ tối đa 10 bản --- */
const nen=async s=>{if(!window.CompressionStream)return null;const u=new Uint8Array(await new Response(new Blob([s]).stream().pipeThrough(new CompressionStream("gzip"))).arrayBuffer());let b="";for(let i=0;i<u.length;i+=8192)b+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(b)};
const giaiNen=async z=>{const b=atob(z),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream("gzip"))).text()};
const docBan=async v=>!v?[]:v.z?JSON.parse(await giaiNen(v.z)):(v.l||[]);
const goiBan=async L=>{L=L.sort((a,b)=>b.ts-a.ts);const z=await nen(JSON.stringify(L.slice(0,10)));return z?{z,moi:L[0]?L[0].ts:0}:{l:L.slice(0,3),moi:L[0]?L[0].ts:0}};
let verQ=Promise.resolve();
const giuBan=(name,data,tu,cach)=>verQ=verQ.then(async()=>{if(!data||!data.state)return;const v=DB.get(VK+name);if(cach&&v&&Date.now()-(v.moi||0)<cach)return;
  const L=await docBan(v);if(L.some(x=>JSON.stringify(x.data.state)===JSON.stringify(data.state)))return;L.push({ts:Date.now(),luc:data._when||Date.now(),tu:tu||"",data});jset(VK+name,await goiBan(L))}).catch(()=>{});
/* --- dữ liệu gợi ý (kho đối tượng, tổ, địa bàn, gõ tắt, lịch sử nhập…): gộp thay đổi của hai thiết bị, không để máy lưu sau đè máy lưu trước ---
   g = bản gốc chung, x = bản kia, y = bản này. Mục nào một bên xóa và bên kia không đổi thì coi là đã xóa. */
const GOC={},ban=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v)),bang=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const khoaMuc=(k,o)=>o===null||typeof o!=="object"?JSON.stringify(o):k==="kho"?o.t+"|"+o.id:k==="history"?(o.quy_dinh||"")+"|"+(o.hanh_vi||""):"name" in o?String(o.name).trim().toLowerCase():JSON.stringify(o);
function gop3(k,g,x,y){
  if(x===undefined||bang(x,y)||bang(x,g))return y;if(y===undefined||bang(y,g))return x;
  if(Array.isArray(x)&&Array.isArray(y)){const m=L=>new Map((Array.isArray(L)?L:[]).map(o=>[khoaMuc(k,o),o])),G=m(g),X=m(x),Y=m(y),ra=[];
    for(const [i,o] of Y){if(!X.has(i)){if(!G.has(i)||!bang(G.get(i),o))ra.push(o)}else ra.push(G.has(i)&&bang(G.get(i),o)?X.get(i):o)}
    for(const [i,o] of X)if(!Y.has(i)&&(!G.has(i)||!bang(G.get(i),o)))ra.push(o);
    return ra}
  if(x&&y&&typeof x==="object"&&typeof y==="object"&&!Array.isArray(x)&&!Array.isArray(y)){const o={},G=g&&typeof g==="object"?g:{};
    for(const i of new Set([...Object.keys(y),...Object.keys(x)])){const coX=i in x,coY=i in y,coG=i in G;
      if(coX&&coY)o[i]=k==="counters"&&typeof x[i]==="number"&&typeof y[i]==="number"?Math.max(x[i],y[i]):gop3(k,G[i],x[i],y[i]);
      else{const v=coX?x[i]:y[i];if(!coG||!bang(G[i],v))o[i]=v}}
    return o}
  return y}
/* trang đang mở nhận phần vừa gộp, trừ mục mà người dùng đang sửa dở */
function capTrang(s){if(!window.__setDoc)return;for(const k in s){if(k in GOC&&!bang(s[k],GOC[k])&&bang(window.__setDoc(k),GOC[k])){window.__setGhi(k,ban(s[k]));GOC[k]=ban(s[k])}else if(!(k in GOC)&&window.__setDoc(k)===undefined){window.__setGhi(k,ban(s[k]));GOC[k]=ban(s[k])}}}
if(V)V.gopCaiDat=(xa,gan,goc)=>{const o={};for(const k of new Set([...Object.keys(gan||{}),...Object.keys(xa||{})])){const v=gop3(k,(goc||{})[k],(xa||{})[k],(gan||{})[k]);if(v!==undefined)o[k]=v}return o};
if(V)V.coCaiDat=()=>{try{capTrang(getSet())}catch(e){}};
/* hai thiết bị cùng sửa một hồ sơ: bản của thiết bị kia được giữ thành bản cũ, không mất */
if(V)V.xungDot=async(k,xa,gan)=>{
  if(k.startsWith(VK)){const A=await docBan(xa),B=await docBan(gan),L=[...B];A.forEach(x=>{if(!L.some(y=>y.ts===x.ts))L.push(x)});return goiBan(L)}
  if(k.startsWith(CK)&&xa&&xa.state&&JSON.stringify(xa.state)!==JSON.stringify(gan&&gan.state)){await giuBan(k.slice(CK.length),xa,"thiết bị khác");say("Hồ sơ “"+(xa.title||"")+"” vừa được sửa ở thiết bị khác. Bản đó đã giữ trong ⋯ › Công cụ khác › Lịch sử thay đổi.",9000)}};
const caseKeys=()=>DB.keys(CK);
function listCases(){
  return caseKeys().map(k=>{const d=jget(k,null);if(!d||d._del)return null;const v=(d.state||{}).values||{};const org=v.loai_vp==="Tổ chức"||v.loai_vp==="Hộ kinh doanh";
    const sub=[org?v.tc_ten:v.cn_hoten,org?v.cn_hoten:v.tc_ten].filter(Boolean).join(" · ");
    const st=d.state||{};
    return {name:k.slice(CK.length),title:d.title||k.slice(CK.length),sub,loai:v.loai_vp||"",nbeh:(st.behs||[]).length,when:dmy(d._when||0)+" "+hm(d._when||0),_t:d._when||0,
      status:st.status||"",tien:(st.behs||[]).reduce((s,b)=>s+(b.amount||0),0),ngay:v.qd_ngay||v.vphc_ngay||"",so_bb:v.vphc_so||"",so_qd:v.qd_so||"",hv:(st.behs||[]).map(b=>b.quy_dinh||""),vphc_ngay:v.vphc_ngay||"",qd_ngay:v.qd_ngay||"",giao:st.giao||"",cap:st.cap||0,gtyc:!!st.gtYeuCau,ts:d._when||0}})
    .filter(Boolean).sort((a,b)=>b._t-a._t).map(({_t,...r})=>r)}
/* --- thùng rác: xóa hồ sơ chỉ ĐÁNH DẤU (_del), giữ 30 ngày rồi mới xóa hẳn --- */
const TRASH_MS=30*864e5;
function listTrash(){return caseKeys().map(k=>{const d=jget(k,null);if(!d||!d._del)return null;const v=(d.state||{}).values||{};
  return {name:k.slice(CK.length),title:d.title||k.slice(CK.length),sub:v.cn_hoten||v.tc_ten||"",del:d._del}}).filter(Boolean).sort((a,b)=>b.del-a.del)}
function purgeTrash(){for(const k of caseKeys()){const d=jget(k,null);if(d&&d._del&&Date.now()-d._del>TRASH_MS)xoaHan(k)}}
const xoaHan=k=>{DB.del(k);DB.del(VK+k.slice(CK.length))};
window.__trashCount=()=>listTrash().length;
setTimeout(()=>{try{purgeTrash()}catch(e){}},4000);   /* sau khi dữ liệu tài khoản đã nạp */
window.__openTrash=drop=>{if(drop)drop.classList.remove("show");
  const draw=()=>{const L=listTrash();const rows=L.length?L.map(c=>{const left=Math.max(0,Math.ceil((TRASH_MS-(Date.now()-c.del))/864e5));
    return h("div",{style:"display:flex;gap:8px;align-items:center;padding:10px 0;border-bottom:1px solid #f1e6e3"},
      h("div",{style:"flex:1;min-width:0"},h("b",{},c.title),c.sub&&c.sub!==c.title?h("small",{style:"display:block;color:#7f7471"},c.sub):null,h("small",{style:"display:block;color:#7f7471"},"Xóa "+dmy(c.del)+" · còn "+left+" ngày")),
      h("button",{class:"btn sm",onclick:()=>{const d=jget(CK+c.name,null);if(d){delete d._del;jset(CK+c.name,d)}say("Đã khôi phục: "+c.title);draw()}},"Khôi phục"),
      h("button",{class:"btn sm",style:"color:#b3261e",onclick:()=>{if(confirm("Xóa vĩnh viễn '"+c.title+"'? Không thể khôi phục.")){xoaHan(CK+c.name);draw()}}},"Xóa hẳn"))}):[h("div",{style:"padding:16px 0;color:#7f7471"},"Thùng rác trống.")];
    modal(h("h2",{},"Thùng rác"),h("p",{class:"s"},"Hồ sơ đã xóa được giữ 30 ngày rồi tự xóa hẳn."),h("div",{style:"max-height:50vh;overflow:auto"},...rows),h("div",{class:"mf"},h("button",{class:"btn",onclick:closeModal},"Đóng")))};
  draw()};
function readDraft(){const d=jget("vphc_draft",null);if(!d)return null;if(Date.now()-d.when>3*864e5){DB.del("vphc_draft");return null}d.when_txt=hm(d.when)+" "+dmy(d.when);return d}
const BLOBS=new Map();
window.__dl=path=>{const b=BLOBS.get(path);if(!b)return alert("Không còn dữ liệu file này. Hãy xuất lại.");const a=document.createElement("a");a.href=URL.createObjectURL(b.blob);a.download=b.name;document.body.append(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},4000)};
/* gửi thẳng file Word qua Zalo, thư… (chỉ hiện khi máy cho phép chia sẻ loại file này) */
window.__shareBtn=report=>{try{const fs=report.filter(x=>x.ok&&x.path&&x.code!=="zip").map(x=>BLOBS.get(x.path)).filter(Boolean).map(b=>new File([b.blob],b.name,{type:b.blob.type}));
  if(!fs.length||!navigator.canShare||!navigator.canShare({files:fs}))return null;
  return h("button",{class:"btn pri",onclick:()=>navigator.share({files:fs}).catch(e=>{if(e.name!=="AbortError")alert("Không chia sẻ được, hãy dùng nút Tải.")})},"Chia sẻ (Zalo…)")}catch(e){return null}};
/* --- hồ sơ ⇄ file (.vphc.json): tải về, sao lưu tất cả, mở lại --- */
const dlBlob=(blob,name)=>{const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download=name;document.body.append(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},4000)};
const say=(t,ms)=>{try{toast(t,ms)}catch(e){alert(t)}};
const stamp=()=>{const d=new Date();return d.getFullYear()+p2(d.getMonth()+1)+p2(d.getDate())+"_"+p2(d.getHours())+p2(d.getMinutes())};
window.__caseDl=name=>{const d=jget(CK+safe(name),null);if(!d)return say("Không tìm thấy hồ sơ");
  dlBlob(new Blob([JSON.stringify({app:"vphc",v:1,cases:[{name:safe(name),data:d}]})],{type:"application/json"}),safe(d.title||name)+".vphc.json");say("Đã tải hồ sơ: "+(d.title||name))};
window.__backupAll=()=>{const cs=caseKeys().map(k=>({name:k.slice(CK.length),data:jget(k,null)})).filter(c=>c.data&&!c.data._del);if(!cs.length)return say("Chưa có hồ sơ nào để sao lưu");
  dlBlob(new Blob([JSON.stringify({app:"vphc",v:1,cases:cs})],{type:"application/json"}),"Sao_luu_VPHC_"+stamp()+".vphc.json");say("Đã tải bản sao lưu "+cs.length+" hồ sơ")};
function putCase(name,data){const base=safe(name);let n=base,i=2;while(DB.get(CK+n)!==undefined)n=base+" ("+(i++)+")";data._when=data._when||Date.now();jset(CK+n,data);return n}
window.__importFiles=async files=>{let ok=0,bad=0,last=null;
  for(const f of files){try{const j=JSON.parse(await f.text());const list=j&&j.app==="vphc"&&Array.isArray(j.cases)?j.cases:(j&&j.state?[{name:j.title||f.name,data:j}]:null);
    if(!list)throw 0;for(const c of list){if(!c||!c.data||!c.data.state)throw 0;last=putCase(c.data.title||c.name,c.data);ok++}}catch(e){bad++}}
  if(ok&&window.__reloadCases)window.__reloadCases();
  say(ok?("Đã mở "+ok+" hồ sơ từ file"+(bad?" ("+bad+" file không hợp lệ)":"")+" — xem ở nút Mở hồ sơ"):"File không phải hồ sơ của công cụ này",3500);return {ok,bad,last}};
window.__caseFoot=drop=>{const inp=document.createElement("input");inp.type="file";inp.accept=".json,.vphc,application/json";inp.multiple=true;inp.style.display="none";
  inp.onchange=async()=>{await window.__importFiles([...inp.files]);inp.value="";drop.classList.remove("show")};
  const mk=(t,fn)=>{const b=document.createElement("button");b.textContent=t;b.style.cssText="flex:1;padding:9px 6px;border:1px solid #dfd6d4;background:#fcf6f5;border-radius:8px;font:inherit;font-size:13px;cursor:pointer";b.onclick=e=>{e.stopPropagation();fn()};return b};
  const r=document.createElement("div");r.style.cssText="display:flex;gap:8px;padding:10px;position:sticky;bottom:0;background:#fff;border-top:1px solid #f1e6e3";
  const nt=window.__trashCount();
  r.append(mk("Mở từ file…",()=>inp.click()),mk("Sao lưu tất cả",window.__backupAll),mk("Thùng rác"+(nt?" ("+nt+")":""),()=>window.__openTrash(drop)),inp);r.addEventListener("click",e=>e.stopPropagation());return r};
addEventListener("dragover",e=>{if(e.dataTransfer&&[...e.dataTransfer.types].includes("Files"))e.preventDefault()});
addEventListener("drop",e=>{const fs=[...(e.dataTransfer&&e.dataTransfer.files||[])].filter(f=>/\.(vphc\.)?json$|\.vphc$/i.test(f.name));if(fs.length){e.preventDefault();window.__importFiles(fs)}});
/* --- cầu nối tới Python (Web Worker) --- */
const worker=new Worker("worker.js");let seq=0;const pend=new Map();
const boot=()=>{const d=document.createElement("div");d.id="vboot";d.innerHTML='<b style="font-size:18px">Đang chuẩn bị công cụ…</b><span id="vbs">Khởi động</span><small>Lần đầu cần khoảng 10–20 giây để nạp bộ xử lý. Các lần sau mở rất nhanh và dùng được cả khi không có mạng.</small>';document.body.append(d)};
if(document.body)boot();else document.addEventListener("DOMContentLoaded",boot);
worker.onmessage=e=>{const m=e.data;
  if(m.status){const s=document.getElementById("vbs");if(s)s.textContent=m.status;const p=document.getElementById("pv-cho");if(p)p.textContent=m.status==="Sẵn sàng"?"Đang dựng bản xem trước…":m.status+" Bạn có thể nhập liệu ngay.";return}
  const p=pend.get(m.id);if(!p)return;pend.delete(m.id);m.ok?p.res(m.res):p.rej(new Error(m.error))};
const call=(fn,arg)=>new Promise((res,rej)=>{const id=++seq;pend.set(id,{res,rej});worker.postMessage({id,fn,arg})});
let LIBP=null;const lib=()=>LIBP||(LIBP=rf("library.json").then(r=>r.json()));
let METAC=null,SESSION=false;
async function resetSession(){if(SESSION)return;SESSION=true;const s=getSet();let ch=false;
  if((s.counters&&Object.keys(s.counters).length)||(s.defaults&&Object.keys(s.defaults).length)){s.counters={};s.defaults={};ch=true}
  try{const sup=(await lib()).superseded||[];const old=(s.history||[]).filter(h=>sup.some(k=>(h.quy_dinh||"").includes(k)));if(old.length){s.history=s.history.filter(h=>!old.includes(h));ch=true}}catch(e){}
  if(ch)jset("vphc_settings",s)}
const nofile={ok:false,error:"Bản web không có chức năng mở bằng Word. Hãy xuất file .docx (nút Xuất file) rồi mở bằng Word."};
const API={
  hello:async()=>({app:"vphc"}),
  async meta(){const first=!METAC;const mp=first?rf("meta.json").then(r=>{if(!r.ok)throw 0;return r.text()}).catch(()=>call("meta","")).then(r=>{METAC=JSON.parse(r)}):null;
    if(V){await V.gate();if(first)V.bindUI();else await V.refresh()}
    if(mp)await mp;await resetSession();if(first){const s=getSet();for(const k in s)GOC[k]=ban(s[k])}const v=document.getElementById("vboot");if(v)v.remove();
    return {meta:JSON.parse(JSON.stringify(METAC.meta)),settings:getSet(),cases:listCases(),css:METAC.css,outRoot:"thư mục Tải xuống của trình duyệt",draft:readDraft()}},
  library:async()=>{const l=await lib();return {docs:l.docs,cu:l.cu,canh_bao:l.canh_bao}},
  async phrases(d){const s=getSet();if(d&&d.reset){s.lib={};jset("vphc_settings",s)}const lb=s.lib||{};return {lib:lb,files:s.libn||0,phrases:Object.values(lb).reduce((a,v)=>a+v.length,0),folder:"",web:true}},
  async learn(d){const r=JSON.parse(await call("learn",JSON.stringify(d)));const s=getSet(),lb=s.lib||{},cnt={};
    for(const [c,t] of r.pairs){const a=lb[c]=lb[c]||[];const i=a.indexOf(t);if(i>=0)a.splice(i,1);a.unshift(t);if(a.length>14)a.length=14}
    s.lib=lb;s.libn=(s.libn||0)+(d.files||[]).length;jset("vphc_settings",s);return {added:r.pairs.length}},
  async preview(d){return JSON.parse(await call("preview",JSON.stringify(d)))},
  async export(d){d.zip=true;d.pdf=false;const r=JSON.parse(await call("export",JSON.stringify(d)));
    for(const [path,b64] of Object.entries(r.files||{})){const bin=atob(b64),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);
      BLOBS.set(path,{name:path.split("/").pop(),blob:new Blob([u],{type:path.endsWith(".zip")?"application/zip":"application/vnd.openxmlformats-officedocument.wordprocessingml.document"})})}
    const s=getSet(),year=String(new Date().getFullYear());s.counters=s.counters||{};
    {const lb=s.lib=s.lib||{};for(const [c,t] of (r.learned||[])){const a=lb[c]=lb[c]||[];const i=a.indexOf(t);if(i>=0)a.splice(i,1);a.unshift(t);if(a.length>14)a.length=14}s.libn=(s.libn||0)+1}
    for(const [key,code] of [["vphc_so","vphc"],["xm_so","xm"],["lv_so","lv"],["qd_so","qd"]]){const m=/^\s*(\d+)/.exec(String((d.values||{})[key]||""));
      if(m){let c=s.counters[code]||{};const n=parseInt(m[1],10);if(c.year!==year||n>(c.last||0))s.counters[code]={year,last:n}}}
    jset("vphc_settings",s);return {folder:r.folder,report:r.report}},
  async save_case(d){const cur=d.file?safe(d.file):null;let name;
    if(cur&&DB.get(CK+cur)!==undefined){name=cur;giuBan(name,DB.get(CK+cur),"",d.auto?6e5:0)}else{const base=safe(d.name);name=base;let n=2;while(DB.get(CK+name)!==undefined)name=base+" ("+(n++)+")"}
    d.data.title=d.name||name;d.data._when=Date.now();jset(CK+name,d.data);return {name,file:name,cases:listCases()}},
  async load_case(d){const r=jget(CK+safe(d.name),null);if(!r)throw new Error("Không tìm thấy hồ sơ");return r},
  async delete_case(d){const k=CK+safe(d.name),r=jget(k,null);if(r){r._del=Date.now();jset(k,r)}return {cases:listCases()}},
  async list_trash(){return {items:listTrash().map(c=>({file:c.name,name:c.name,title:c.title,sub:c.sub,del_:c.del}))}},
  async restore_trash(d){const k=CK+safe(d.file),r=jget(k,null);if(r){delete r._del;jset(k,r)}return {name:safe(d.file),cases:listCases()}},
  async purge_trash(d){xoaHan(CK+safe(d.file));return {ok:true}},
  async case_versions(d){await verQ;const L=await docBan(DB.get(VK+safe(d.name)));return {items:L.map(x=>({file:String(x.ts),ts:x.luc||x.ts,tu:x.tu||""}))}},
  async restore_version(d){await verQ;const n=safe(d.name),x=(await docBan(DB.get(VK+n))).find(y=>String(y.ts)===String(d.file));if(!x)throw new Error("Không tìm thấy bản cũ");
    giuBan(n,DB.get(CK+n));await verQ;jset(CK+n,Object.assign({},x.data,{_when:Date.now()}));return {name:n,cases:listCases()}},
  async settings(d){const s=getSet();for(const k of ["defaults","presets","history","recent","pairs","naming","kho","to","hide_heads","lib","hidden","abbr","diaban","nghi"])if(k in d){const m=k in GOC?gop3(k,GOC[k],s[k],d[k]):d[k];s[k]=ban(m);GOC[k]=ban(d[k])}jset("vphc_settings",s);capTrang(s);return s},
  async save_draft(d){jset("vphc_draft",{when:Date.now(),title:d.title||"",state:d.state});return {ok:true}},
  async clear_draft(){DB.del("vphc_draft");return {ok:true}},
  open:async()=>({ok:true}),open_root:async()=>({ok:true,path:"thư mục Tải xuống"}),quit:async()=>({ok:true}),
  open_word:async()=>nofile,word_poll:async()=>({updates:[],watching:0}),convert:async()=>({results:[]})
};
window.fetch=(u,o)=>{
  if(typeof u==="string"&&u.startsWith("/api/")){
    const name=u.slice(5).split("?")[0],body=o&&o.body?JSON.parse(o.body):{};
    return (API[name]?API[name](body):Promise.reject(new Error("Không có chức năng: "+name)))
      .then(r=>new Response(JSON.stringify(r),{headers:{"Content-Type":"application/json"}}))
      .catch(e=>new Response(JSON.stringify({error:e.message}),{headers:{"Content-Type":"application/json"}}))}
  return rf(u,o)};
try{navigator.storage&&navigator.storage.persist&&navigator.storage.persist()}catch(e){}
})();
</script>
"""
CFG = {}
cfgp = HERE / "web_config.json"
if cfgp.exists():
    CFG = json.loads(cfgp.read_text(encoding="utf-8-sig"))
ACCOUNTS = bool(CFG.get("url") and CFG.get("anon"))
w("config.js", "window.VPHC_CONFIG=" + json.dumps(dict(url=CFG.get("url", ""), anon=CFG.get("anon", ""), domain=CFG.get("domain", "vphc.vn")), ensure_ascii=False) + ";\n")
(OUT / "vault.js").write_text((HERE / "web_vault.js").read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
print("Tài khoản (Supabase):", "BẬT" if ACCOUNTS else "tắt (lưu cục bộ trong trình duyệt)")
if ACCOUNTS:
    rep("#bWord,#bQuit,#bRoot{display:none!important}", "#bWord,#bRoot{display:none!important}")
    rep("#bRoot,#bQuit{display:none!important}", "#bRoot{display:none!important}")
    rep("Bản nháp chỉ nằm trên máy này và tự xóa sau 3 ngày hoặc khi xuất file.", "Bản nháp được mã hóa và lưu trong tài khoản của bạn, tự xóa sau 3 ngày hoặc khi xuất file.")
rep("<head>", '<head><script src="config.js"></script><script src="vault.js"></script>' + SHIM)

UPD = r"""
<div id="vupd"><span id="vupt">Có bản mới của công cụ.</span><button id="vupb">Cập nhật ngay</button></div>
<script>
/* Tự cập nhật: mỗi lần mở (và mỗi 30 phút) hỏi máy chủ có bản mới không. Bản nháp luôn được lưu tự động nên cập nhật không mất dữ liệu. */
(()=>{
if(!("serviceWorker" in navigator))return;
const bar=document.getElementById("vupd");let waiting=null;
const show=(w,note)=>{waiting=w;document.getElementById("vupt").textContent="Có bản mới"+(note?": "+note:"")+".";bar.style.display="flex"};
document.getElementById("vupb").onclick=()=>{if(waiting)waiting.postMessage("skip");else location.reload()};
navigator.serviceWorker.register("sw.js").then(reg=>{
  const watch=r=>{const w=r.installing;if(!w)return;w.addEventListener("statechange",()=>{if(w.state==="installed"&&navigator.serviceWorker.controller)verNote().then(n=>show(w,n))})};
  if(reg.waiting&&navigator.serviceWorker.controller)verNote().then(n=>show(reg.waiting,n));
  reg.addEventListener("updatefound",()=>watch(reg));
  const chk=()=>reg.update().catch(()=>{});chk();setInterval(chk,30*60*1000);
  document.addEventListener("visibilitychange",()=>{if(document.visibilityState==="visible")chk()})}).catch(()=>{});
const verNote=()=>fetch("version.json",{cache:"no-store"}).then(r=>r.json()).then(v=>v.ghi_chu||"").catch(()=>"");
let rl=false;const had=!!navigator.serviceWorker.controller;navigator.serviceWorker.addEventListener("controllerchange",()=>{if(rl||!had)return;rl=true;location.reload()});
})();
</script>
"""
INST = r"""
<div id="vinst" style="display:none;position:fixed;left:10px;right:10px;bottom:78px;max-width:460px;margin:0 auto;background:#fff;color:#7a1616;border-radius:12px;box-shadow:0 8px 28px #0005;padding:12px 14px;z-index:9997;font:14px Segoe UI,system-ui,sans-serif;gap:10px;align-items:center">
<span id="vinst-t" style="flex:1"></span><button id="vinst-b" style="background:#b3261e;color:#fff;border:0;border-radius:8px;padding:8px 12px;font-weight:700;cursor:pointer">Cài</button>
<button id="vinst-x" aria-label="Đóng" style="background:none;border:0;font-size:20px;cursor:pointer;color:#7f7471">×</button></div>
<script>
/* Gợi ý cài như ứng dụng (mở nhanh từ màn hình chính, chạy toàn màn hình). Hiện tối đa một lần mỗi thiết bị nếu bấm ×. */
(()=>{
const box=document.getElementById("vinst"),t=document.getElementById("vinst-t"),b=document.getElementById("vinst-b"),x=document.getElementById("vinst-x");
const standalone=matchMedia("(display-mode: standalone)").matches||navigator.standalone;
const K="vphc_inst_no";let no=false;try{no=!!localStorage.getItem(K)}catch(e){}
if(standalone||no)return;
const hide=()=>{box.style.display="none";try{localStorage.setItem(K,"1")}catch(e){}};x.onclick=hide;
let ev=null;
addEventListener("beforeinstallprompt",e=>{e.preventDefault();ev=e;t.textContent="Cài công cụ lên màn hình chính để mở nhanh như một ứng dụng.";b.style.display="";box.style.display="flex"});
b.onclick=async()=>{if(!ev)return hide();ev.prompt();try{await ev.userChoice}catch(e){}ev=null;hide()};
const ua=navigator.userAgent,ipadOS=navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1,ios=(/iPhone|iPad|iPod/.test(ua)||ipadOS)&&!/CriOS|FxiOS|EdgiOS/.test(ua);
if(ios){setTimeout(()=>{t.innerHTML="Để cài: bấm nút <b>Chia sẻ</b> (ô vuông có mũi tên) rồi chọn <b>Thêm vào MH chính</b>.";b.style.display="none";box.style.display="flex"},6000)}
addEventListener("appinstalled",()=>{box.style.display="none"});
})();
</script>
"""
rep("</body>", UPD + INST + "</body>")
(OUT / "index.html").write_text(html, encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- 4. worker, manifest, phiên bản
w("worker.js", r"""/* Chạy Python (Pyodide) ngoài luồng giao diện để thao tác không bị đơ. Mọi file lấy từ chính trang này, không gọi dịch vụ ngoài. */
importScripts("pyodide.js");
let py=null;
const ready=(async()=>{
  const say=s=>postMessage({status:s});
  say("Nạp bộ xử lý Python…");
  py=await loadPyodide({indexURL:"./"});
  say("Nạp thư viện xử lý Word…");
  await py.loadPackage(["lxml","typing-extensions"]);
  const whl=await (await fetch("python_docx-1.2.0-py3-none-any.whl")).arrayBuffer();
  py.unpackArchive(whl,"wheel");
  say("Nạp biểu mẫu…");
  const pack=await (await fetch("pack.zip")).arrayBuffer();
  py.unpackArchive(pack,"zip",{extractDir:"/"});
  py.runPython("import sys\nsys.path.insert(0,'/app')\nimport webapi\nwebapi.meta('')");
  say("Sẵn sàng");
})();
onmessage=async e=>{
  const {id,fn,arg}=e.data;
  try{await ready;const r=py.pyimport("webapi")[fn](arg);postMessage({id,ok:true,res:r})}
  catch(err){postMessage({id,ok:false,error:String(err&&err.message||err).split("\n").slice(-3).join(" ")})}
};
""")

w("manifest.webmanifest", json.dumps(dict(
    name="Lập hồ sơ xử phạt VPHC", short_name="Hồ sơ VPHC", description="Lập hồ sơ xử phạt vi phạm hành chính — hồ sơ được mã hóa trước khi lưu, chỉ bạn mở được",
    start_url="./", scope="./", display="standalone", background_color="#8f0d1f", theme_color="#8f0d1f", lang="vi",
    icons=[dict(src="icon-192.png", sizes="192x192", type="image/png", purpose="any"),
           dict(src="icon-512.png", sizes="512x512", type="image/png", purpose="any"),
           dict(src="icon-maskable-512.png", sizes="512x512", type="image/png", purpose="maskable")]), ensure_ascii=False, indent=1))
w("version.json", json.dumps(dict(phien_ban=VER, ghi_chu=NOTE, luat=luat_date), ensure_ascii=False, indent=1))

# ---------------------------------------------------------------- 5. icon
logo = re.search(r'<div class="logo">\s*(<svg.*?</svg>)', (HERE / "web" / "index.html").read_text(encoding="utf-8"), re.S).group(1)
try:
    if os.environ.get("VPHC_SKIP_ICONS"):   # đám mây không có Edge: giữ icon đã có trong kho
        raise RuntimeError("bỏ qua dựng icon (VPHC_SKIP_ICONS) — dùng icon sẵn có")
    import core
    edge = core.find_edge()
    for name, size, pad in (("icon-192.png", 192, 0.06), ("icon-512.png", 512, 0.06), ("icon-maskable-512.png", 512, 0.2)):
        bg = "#7a1616" if "maskable" in name else "transparent"
        page = OUT / "_icon.html"
        page.write_text(f'<!doctype html><meta charset=utf-8><body style="margin:0;background:{bg}"><div style="width:{size}px;height:{size}px;padding:{int(size*pad)}px;box-sizing:border-box">'
                        f'<div style="width:100%;height:100%">{logo.replace("<svg", "<svg style=width:100%;height:100%", 1)}</div></div>', encoding="utf-8")
        subprocess.run([edge, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000" if bg == "transparent" else "--default-background-color=ff0f2a4a",
                        f"--screenshot={OUT / name}", f"--window-size={size},{size}", page.as_uri()], timeout=90, capture_output=True)
        page.unlink(missing_ok=True)
except Exception as ex:
    print("Không tạo được icon:", ex)

# ---------------------------------------------------------------- 6. service worker (bộ nhớ đệm + cập nhật)
SKIP_TOP = {".git", "_nguon", ".github", "node_modules"}   # không phục vụ trên web → không đưa vào danh sách tải sẵn
assets = sorted(str(p.relative_to(OUT)).replace("\\", "/") for p in OUT.rglob("*")
                if p.is_file() and p.name not in ("sw.js",) and p.relative_to(OUT).parts[0] not in SKIP_TOP)
assets = ["./"] + assets
w("sw.js", f"""/* Tự sinh bởi build_web.py — phiên bản {VER} */
const VER="{VER}",CACHE="vphc-"+VER,ASSETS={json.dumps(assets, ensure_ascii=False)};
self.addEventListener("install",e=>{{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)))}});
self.addEventListener("activate",e=>{{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith("vphc-")&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))}});
self.addEventListener("message",e=>{{if(e.data==="skip")self.skipWaiting()}});
self.addEventListener("fetch",e=>{{
  if(e.request.method!=="GET")return;
  const u=new URL(e.request.url);if(u.origin!==location.origin)return;
  if(u.pathname.endsWith("/version.json")){{e.respondWith(fetch(e.request,{{cache:"no-store"}}).catch(()=>caches.match(e.request)));return}}
  e.respondWith(caches.match(e.request,{{ignoreSearch:true}}).then(r=>r||fetch(e.request)))}});
""")
print("Xong. Phiên bản", VER, "→", OUT)

