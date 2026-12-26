/* ===== Tài khoản + lưu hồ sơ MÃ HÓA ĐẦU-CUỐI (Supabase). Chỉ chạy khi config.js có url + anon; nếu không, bản web lưu cục bộ như cũ. =====
   - Máy chủ chỉ giữ dữ liệu ĐÃ MÃ HÓA (AES-GCM 256). Khóa dữ liệu (DEK) sinh ngẫu nhiên trên máy người dùng, được bọc bằng
     "cụm khóa" (PBKDF2-SHA256 600k vòng) và bằng "mã khôi phục". Cụm khóa/mã khôi phục KHÔNG bao giờ gửi lên máy chủ.
   - Mỗi người một tài khoản; quy tắc RLS ở máy chủ chỉ cho đọc/ghi hàng của chính mình. */
(()=>{
const C=window.VPHC_CONFIG||{};
if(!C.url||!C.anon){window.VPHC_VAULT=null;return}
const BASE=C.url.replace(/\/$/,""),ANON=C.anon,LS=localStorage,SS=sessionStorage;
const te=new TextEncoder(),td=new TextDecoder();
const b64=u=>{const a=new Uint8Array(u);let s="";for(let i=0;i<a.length;i++)s+=String.fromCharCode(a[i]);return btoa(s)};
const unb64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const rnd=n=>crypto.getRandomValues(new Uint8Array(n));
const ITER=600000;

/* ---------- thông báo lỗi tiếng Việt ---------- */
function viMsg(j,st){
  const m=String((j&&(j.error_description||j.msg||j.message||j.error))||"");
  if(/invalid login|invalid_credentials/i.test(m))return"Sai số hiệu hoặc mã PIN.";
  if(/not confirmed/i.test(m))return"Tài khoản chưa được xác nhận. Hãy liên hệ người quản trị.";
  if(/rate limit|too many|over_.*rate/i.test(m)||st===429)return"Thao tác quá nhiều lần. Hãy chờ vài phút rồi thử lại.";
  if(/password.*(short|least|weak)|weak_password/i.test(m))return"Mã PIN chưa đạt: ít nhất 6 chữ số.";
  if(/same.*password|different from the old/i.test(m))return"Mã PIN mới phải khác mã cũ.";
  if(/signups? .*disabled|not allowed/i.test(m))return"Chưa được cấp quyền. Hãy liên hệ người quản trị.";
  return m||("Lỗi máy chủ ("+st+")")}
const netErr=e=>/Failed to fetch|NetworkError|Load failed/i.test(e&&e.message||"")?new Error("Không kết nối được máy chủ. Hãy kiểm tra mạng."):e;

/* ---------- phiên đăng nhập ---------- */
/* phiên đăng nhập và khóa giải mã CHỈ nằm trong bộ nhớ: đóng/mở lại ứng dụng là phải nhập mật khẩu và cụm khóa lại */
let SESS=null;
try{LS.removeItem("vphc_auth");SS.removeItem("vphc_auth");indexedDB.deleteDatabase("vphc_keys")}catch(e){}   /* xóa phiên/khóa đã lưu từ bản cũ */
const saveSess=s=>{SESS=s};
addEventListener("pageshow",e=>{if(e.persisted)location.reload()});
const mkSess=j=>({a:j.access_token,r:j.refresh_token,exp:Date.now()+(j.expires_in||3600)*1000,uid:j.user&&j.user.id,email:j.user&&j.user.email});
async function authReq(path,body,method,tok){
  let r;try{r=await fetch(BASE+path,{method:method||"POST",headers:Object.assign({apikey:ANON,"Content-Type":"application/json"},tok?{Authorization:"Bearer "+tok}:{}),body:body?JSON.stringify(body):undefined})}catch(e){throw netErr(e)}
  const j=await r.json().catch(()=>({}));if(!r.ok){const er=new Error(viMsg(j,r.status));er.status=r.status;throw er}return j}
let refreshing=null;
function refresh(){if(refreshing)return refreshing;
  refreshing=(async()=>{try{const j=await authReq("/auth/v1/token?grant_type=refresh_token",{refresh_token:SESS.r});saveSess(Object.assign(mkSess(j),{email:j.user&&j.user.email||SESS.email,uid:j.user&&j.user.id||SESS.uid}))}
    catch(e){if(e.status===400||e.status===401||e.status===403){saveSess(null);const x=new Error("AUTH");x.auth=true;throw x}throw e}finally{refreshing=null}})();return refreshing}
async function token(){if(!SESS){const x=new Error("AUTH");x.auth=true;throw x}if(SESS.exp-Date.now()<60000)await refresh();return SESS.a}
async function rest(method,path,body,hdr,keep){
  const go=async()=>{const t=await token();let r;try{r=await fetch(BASE+"/rest/v1/"+path,{method,keepalive:!!keep,headers:Object.assign({apikey:ANON,Authorization:"Bearer "+t,"Content-Type":"application/json"},hdr||{}),body:body===undefined?undefined:JSON.stringify(body)})}catch(e){throw netErr(e)}return r};
  let r=await go();if(r.status===401){await refresh();r=await go()}
  if(!r.ok){const j=await r.json().catch(()=>({}));const e=new Error(viMsg(j,r.status));e.status=r.status;throw e}
  const tx=await r.text();return tx?JSON.parse(tx):null}

/* ---------- mật mã ---------- */
const ALPHA="ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
function newCode(){const a=rnd(32);let s="";for(const x of a)s+=ALPHA[x%32];return s.match(/.{4}/g).join("-")}
const normCode=c=>String(c||"").toUpperCase().replace(/[^A-Z0-9]/g,"").replace(/O/g,"0");
const codeSecret=c=>normCode(c);
async function kek(secret,salt,iter){const base=await crypto.subtle.importKey("raw",te.encode(secret),"PBKDF2",false,["deriveKey"]);
  return crypto.subtle.deriveKey({name:"PBKDF2",hash:"SHA-256",salt,iterations:iter},base,{name:"AES-GCM",length:256},false,["encrypt","decrypt"])}
const aesEnc=async(key,bytes)=>{const iv=rnd(12);return{iv:b64(iv),ct:b64(await crypto.subtle.encrypt({name:"AES-GCM",iv},key,bytes))}};
const aesDec=(key,o)=>crypto.subtle.decrypt({name:"AES-GCM",iv:unb64(o.iv)},key,unb64(o.ct));
const dekKey=(raw,ext)=>crypto.subtle.importKey("raw",raw,"AES-GCM",!!ext,["encrypt","decrypt"]);
let DEK=null;
const enc=async o=>{const iv=rnd(12);return b64(iv)+"."+b64(await crypto.subtle.encrypt({name:"AES-GCM",iv},DEK,te.encode(JSON.stringify(o))))};
const dec=async s=>{const [i,c]=s.split(".");return JSON.parse(td.decode(await crypto.subtle.decrypt({name:"AES-GCM",iv:unb64(i)},DEK,unb64(c))))};
async function detId(kind){const h=new Uint8Array(await crypto.subtle.digest("SHA-256",te.encode(SESS.uid+":"+kind)));const x=[...h.slice(0,16)].map(b=>b.toString(16).padStart(2,"0")).join("");return x.slice(0,8)+"-"+x.slice(8,12)+"-"+x.slice(12,16)+"-"+x.slice(16,20)+"-"+x.slice(20,32)}
const kindOf=k=>k==="vphc_settings"?"settings":k==="vphc_draft"?"draft":/^vphc_(case|ver):/.test(k)?"case":null;

/* ---------- kho dữ liệu trong bộ nhớ + đồng bộ ---------- */
const items=new Map();            /* khoá logic → {id,kind,val,upd} */
let pend=new Map();               /* id → {op,id,kind,blob} đã mã hóa, chờ đẩy lên */
const pendKey=()=>"vphc_pend:"+(SESS&&SESS.uid);
const savePend=()=>{try{pend.size?LS.setItem(pendKey(),JSON.stringify([...pend.values()].map(({goc,gop,...p})=>p)))   /* goc là bản chưa mã hóa: chỉ giữ trong bộ nhớ */:LS.removeItem(pendKey())}catch(e){}};
let chain=Promise.resolve(),timer=null,retryT=null,bad=false;
function status(t,err){let el=document.getElementById("va-stat");if(!el){el=document.createElement("div");el.id="va-stat";document.body.append(el)}
  el.textContent=t||"";el.className=err?"err":"";el.style.display=t?"block":"none";clearTimeout(status.t);if(t&&!err)status.t=setTimeout(()=>{el.style.display="none"},2200)}
function queue(it,del){
  chain=chain.then(async()=>{try{
    if(del)pend.set(it.id,{op:"del",id:it.id,kind:it.kind});
    else pend.set(it.id,{op:"put",id:it.id,kind:it.kind,base:it.upd||null,goc:it.kind==="settings"?JSON.stringify(it.val):undefined,blob:await enc({k:it.k,v:it.val})});
    savePend();schedule(it.kind==="draft"?1500:150)}catch(e){}})}
function schedule(ms){clearTimeout(timer);timer=setTimeout(flush,ms)}
const timId=id=>[...items.values()].find(i=>i.id===id);
/* đẩy một mục. Hồ sơ chỉ ghi đè khi máy chủ vẫn đang giữ đúng bản mà thiết bị này đã đọc; nếu thiết bị khác vừa sửa thì giữ lại bản đó trước */
async function day(p,keep){
  const tra={Prefer:"return=representation"},ghi=r=>{const it=timId(p.id);if(it&&r&&r[0])it.upd=r[0].updated_at;return !!(r&&r[0])};
  const base=p.kind!=="draft"&&((timId(p.id)||{}).upd||p.base);
  if(!base)return ghi(await rest("POST","vault?on_conflict=id&select=updated_at",{id:p.id,kind:p.kind,blob:p.blob},{Prefer:"resolution=merge-duplicates,return=representation"},keep));
  const sua=(b,u)=>rest("PATCH","vault?select=updated_at&id=eq."+p.id+"&updated_at=eq."+encodeURIComponent(u),{blob:b},tra,keep);
  if(ghi(await sua(p.blob,base)))return;
  for(let lan=0;lan<3;lan++){
    const xa=(await rest("GET","vault?select=blob,updated_at&id=eq."+p.id)||[])[0];
    if(!xa)return ghi(await rest("POST","vault?on_conflict=id&select=updated_at",{id:p.id,kind:p.kind,blob:p.blob},{Prefer:"resolution=merge-duplicates,return=representation"}));   /* thiết bị khác đã xóa hẳn */
    let blob=p.blob;
    if(xa.blob!==p.blob&&p.kind==="settings"&&API.gopCaiDat){   /* cài đặt, dữ liệu gợi ý: gộp chứ không đè */
      const a=await dec(xa.blob),g=await dec(p.blob),it=timId(p.id),goc=it&&it.goc?JSON.parse(it.goc):null,moi=API.gopCaiDat(a.v,g.v,goc);p.gop=true;blob=await enc({k:g.k,v:moi});
      if(it){const sau=pend.get(p.id)!==p;it.val=sau?API.gopCaiDat(moi,it.val,g.v):JSON.parse(JSON.stringify(moi));if(sau)queue(it)}
      if(ghi(await sua(blob,xa.updated_at))){if(it)it.goc=JSON.stringify(moi);if(API.coCaiDat)API.coCaiDat();return}
      if(it)it.goc=JSON.stringify(a.v);p.blob=blob;continue}
    if(xa.blob!==p.blob&&API.xungDot){const a=await dec(xa.blob),g=await dec(p.blob),moi=await API.xungDot(a.k,a.v,g.v);if(moi){blob=await enc({k:g.k,v:moi});const it=timId(p.id);if(it)it.val=moi}}
    if(ghi(await sua(blob,xa.updated_at)))return}
  throw new Error("Hồ sơ đang được sửa ở thiết bị khác")}
async function flush(keep){return dangDay||(dangDay=flush1(keep).then(xong=>{dangDay=null;if(xong&&pend.size)schedule(300)}))}
let dangDay=null;
async function flush1(keep){
  if(!pend.size||!SESS||!DEK)return;
  const batch=[...pend.values()];
  try{
    for(const p of batch){
      if(p.op==="put"){await day(p,keep&&p.blob.length<50000);if(p.kind==="settings"&&p.goc){const it=timId(p.id);if(it&&!p.gop)it.goc=p.goc}}
      else await rest("DELETE","vault?id=eq."+p.id,undefined,{Prefer:"return=minimal"},keep);
      if(pend.get(p.id)===p||(pend.get(p.id)&&pend.get(p.id).blob===p.blob))pend.delete(p.id);
    }
    savePend();bad=false;status(pend.size?"":"Đã lưu vào tài khoản");return true;
  }catch(e){
    if(e.auth){status("Phiên đăng nhập hết hạn — hãy tải lại trang và đăng nhập lại",true);return}
    bad=true;status("Chưa đồng bộ được (mất mạng?) — sẽ tự thử lại",true);clearTimeout(retryT);retryT=setTimeout(()=>flush(),15000)}}
addEventListener("online",()=>{if(pend.size)flush()});
const DB={
  get:k=>{const it=items.get(k);return it?it.val:undefined},
  set:(k,v)=>{const kind=kindOf(k);if(!kind)return;let it=items.get(k);
    if(!it){it={k,kind,id:null,val:v};items.set(k,it);it.id=kind==="case"?crypto.randomUUID():null}
    it.val=v;
    (async()=>{if(!it.id)it.id=await detId(kind);queue(it)})()},
  del:k=>{const it=items.get(k);if(!it)return;items.delete(k);if(it.id)queue(it,true)},
  keys:p=>[...items.keys()].filter(k=>k.startsWith(p))};
async function loadAll(){
  const rows=await rest("GET","vault?select=id,kind,blob,updated_at&kind=neq.keyinfo&order=updated_at.desc");
  items.clear();let bad=0;
  for(const r of rows||[]){try{const o=await dec(r.blob);items.set(o.k,{k:o.k,kind:r.kind,id:r.id,val:o.v,upd:r.updated_at,goc:r.kind==="settings"?JSON.stringify(o.v):undefined})}catch(e){bad++}}
  if(bad)status(bad+" mục không giải mã được (khóa không khớp)",true)}
let lastRef=0;
async function refreshData(){
  if(!DEK||!SESS||Date.now()-lastRef<8000)return;lastRef=Date.now();
  try{if(pend.size)await flush();
    const list=await rest("GET","vault?select=id,kind,updated_at&kind=neq.keyinfo");const ids=new Set((list||[]).map(r=>r.id));
    for(const [k,it] of [...items]){if(it.id&&!ids.has(it.id)&&!pend.has(it.id))items.delete(k)}
    const have=new Map([...items.values()].map(i=>[i.id,i.upd]));
    const need=(list||[]).filter(r=>!pend.has(r.id)&&have.get(r.id)!==r.updated_at).map(r=>r.id);
    if(need.length){const rows=await rest("GET","vault?select=id,kind,blob,updated_at&id=in.("+need.join(",")+")");
      for(const r of rows||[]){try{const o=await dec(r.blob);for(const [k,it] of [...items])if(it.id===r.id&&k!==o.k)items.delete(k);items.set(o.k,{k:o.k,kind:r.kind,id:r.id,val:o.v,upd:r.updated_at,goc:r.kind==="settings"?JSON.stringify(o.v):undefined});if(r.kind==="settings"&&API.coCaiDat)API.coCaiDat()}catch(e){}}}
  }catch(e){}}

/* ---------- giao diện đăng nhập ---------- */
const CSS=`#va{position:fixed;inset:0;z-index:10001;background:radial-gradient(90% 60% at 100% 45%,#a8122b,transparent 70%),#8f0d1f;display:flex;padding:16px;font:14px Inter,"Segoe UI",system-ui,sans-serif;overflow:auto}
#va .c{background:#ffe2e2;color:#272b41;border-radius:16px;max-width:473px;width:100%;margin:auto;padding:30px clamp(20px,9vw,52px);box-shadow:0 24px 70px #0006;box-sizing:border-box;height:max-content}
#va h2{margin:0 0 6px;font-size:21px;color:#ba0c2f;text-align:center;text-transform:uppercase}#va p{margin:6px 0 14px;color:#4d4650;font-size:13.5px;line-height:1.45}
#va label{display:block;font-size:14px;margin:14px 0 6px;color:#1f1f29}#va label i{color:#e5484d;font-style:normal;margin-left:2px}
#va input[type=password],#va input[type=text]{width:100%;height:40px;border:1px solid #dee2e6;border-radius:8px;padding:0 12px;font:inherit;font-size:16px;background:#fff;color:#272b41;outline:none;box-sizing:border-box}
#va input:focus{border-color:#ba0c2f;box-shadow:0 0 0 3px #ba0c2f26}
#va input.kin{-webkit-text-security:disc}#va .pw{position:relative}#va .pw input{padding-right:46px}#va .eye{position:absolute;right:2px;top:2px;width:40px;height:36px;border:0;background:none;color:#5b5f73;cursor:pointer;display:flex;align-items:center;justify-content:center;padding:0}#va .eye svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
#va .chk{display:flex;gap:8px;align-items:flex-start;font-size:13px;margin:14px 0 0}#va .chk input{margin-top:3px;accent-color:#ba0c2f}
#va button.go{width:100%;height:43px;margin-top:20px;border:0;border-radius:8px;font:700 16px Inter,"Segoe UI",system-ui,sans-serif;color:#fff;background:#ba0c2f;cursor:pointer}
#va button.go{box-shadow:0 4px 0 #6d0719,0 8px 16px #0003;transition:transform .08s,box-shadow .08s,background .15s}#va button.go:hover{background:#a50b29}
#va button.go:active{transform:translateY(4px);box-shadow:0 0 0 #6d0719}
#va button.go.phu{margin-top:14px;background:#fff;color:#ba0c2f;box-shadow:0 4px 0 #d9a3a8,0 8px 16px #0002}#va button.go.phu:active{box-shadow:0 0 0 #d9a3a8}
#va button.sec{box-shadow:0 3px 0 #d9a3a8;transition:transform .08s,box-shadow .08s}#va button.sec:active{transform:translateY(3px);box-shadow:none}
#va input[type=password],#va input[type=text]{box-shadow:inset 0 2px 4px #0000001a}
#va .c{animation:vain .22s ease-out}@keyframes vain{from{opacity:0;transform:translateY(10px)}}#va button.go:disabled{opacity:.55;cursor:default}
#va button.sec{border:1px solid #dee2e6;background:#fff;border-radius:8px;padding:10px 14px;font:inherit;font-weight:600;cursor:pointer;color:#ba0c2f;margin:4px 6px 0 0}
#va a{color:#ba0c2f;cursor:pointer;font-weight:500}#va a:hover{text-decoration:underline}#va .lk{display:flex;justify-content:space-between;margin-top:14px;gap:10px;flex-wrap:wrap}
#va .err{color:#ba0c2f;font-size:13.5px;margin-top:10px;min-height:18px}#va .ok{color:#15803d;font-size:13.5px;margin-top:10px}
#va .code{font:700 19px/1.5 Consolas,monospace;background:#fff;border:1px dashed #ba0c2f;border-radius:8px;padding:14px;text-align:center;letter-spacing:1px;word-break:break-all;margin:10px 0;user-select:all}
#va .warn{background:#fff7e0;border:1px solid #f0d58a;border-radius:8px;padding:10px 12px;font-size:13px;color:#7a5a00;margin:10px 0}
#va .hd{text-align:center;color:#ba0c2f;border-bottom:1px solid #ba0c2f;padding-bottom:14px;margin-bottom:16px}#va .hd svg{width:82px;height:82px;display:block;margin:0 auto 10px}#va .hd b{display:block;font-size:16px}#va .hd span{display:block;font-size:13.5px;margin-top:4px}
#va .ds{max-height:46vh;overflow:auto}#va .tk{display:flex;gap:10px;align-items:center;justify-content:space-between;background:#fff;border-radius:10px;padding:9px 12px;margin-bottom:8px}#va .tk.cho{border:1px solid #ba0c2f}#va .tk small{display:block;color:#6b6570;margin-top:2px}#va .tk button{flex:none}
#va-stat{position:fixed;left:10px;bottom:10px;z-index:60;background:#291f1c;color:#fff;padding:7px 12px;border-radius:9px;font:13px Inter,"Segoe UI",system-ui,sans-serif;display:none;box-shadow:0 6px 18px #0005}
#va-stat.err{background:#ba0c2f}
@media(max-width:820px){#va-stat{bottom:calc(86px + env(safe-area-inset-bottom))}#va .hd svg{width:64px;height:64px}#va .c{padding-top:22px;padding-bottom:22px}}`;
const LOGO='<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M32 2 58 11v20c0 17-11 28-26 33C17 59 6 48 6 31V11z" fill="#f5c542"/><path d="M32 7 53 14.5V31c0 13-8 22-21 27C19 53 11 44 11 31V14.5z" fill="#8e1b1b"/><path d="M32 15 35.9 24 45.7 25 38.3 31.5 40.5 41.1 32 36.1 23.5 41.1 25.7 31.5 18.3 25 28.1 24z" fill="#f5c542"/><path d="M19 46q7-4 13 1 6-5 13-1" stroke="#f5c542" stroke-width="2.6" fill="none" stroke-linecap="round"/></svg>';
let ov=null;
function pane(html){if(!document.getElementById("va-css")){const s=document.createElement("style");s.id="va-css";s.textContent=CSS;document.head.append(s)}
  if(!ov){ov=document.createElement("div");ov.id="va";document.body.append(ov)}
  ov.innerHTML='<div class="c"><div class="hd">'+LOGO+'<b>PHÒNG CSQLHC VỀ TTXH</b><span>Công cụ lập hồ sơ xử phạt vi phạm hành chính</span></div>'+html+'</div>';khongNho();return ov}
/* không cho trình duyệt lưu/tự điền tên đăng nhập, mật khẩu: ô mật khẩu là ô chữ được che bằng CSS, tên ô đổi ngẫu nhiên */
function khongNho(){const che=window.CSS&&window.CSS.supports&&window.CSS.supports("-webkit-text-security","disc");
  ov.querySelectorAll("input:not([type=checkbox])").forEach(i=>{i.setAttribute("autocomplete","off");i.setAttribute("autocapitalize",i.getAttribute("autocapitalize")||"none");i.setAttribute("autocorrect","off");i.spellcheck=false;
    i.name="f"+Math.random().toString(36).slice(2);i.setAttribute("data-lpignore","true");i.setAttribute("data-1p-ignore","");i.value="";
    if(che&&i.type==="password"){i.type="text";i.classList.add("kin");i.addEventListener("input",()=>{if(/[^\x20-\x7e]/.test(i.value))setErr("Ô này đang có dấu tiếng Việt. Nếu mật khẩu hoặc cụm khóa của bạn không dấu, hãy chuyển bàn phím sang tiếng Anh rồi gõ lại.")})}})}
/* tên đăng nhập là số hiệu 6 số (ghép thành xxx-xxx); mã PIN mới: ít nhất 6 chữ số, không trùng số hiệu */
const MA_NGANH=/^\d{3}-\d{3}$/;
const soHieu=()=>String(SESS&&SESS.email||"").split("@")[0].replace("-","");
const loiPin=p=>!/^\d{6,}$/.test(p)?"Mã PIN mới gồm ít nhất 6 chữ số.":p===soHieu()?"Mã PIN mới không được trùng số hiệu.":/^(\d)\1+$/.test(p)?"Đừng dùng một chữ số lặp lại.":"";
const EYE='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>';
const $=s=>ov.querySelector(s);
const closeOv=()=>{if(ov){ov.remove();ov=null}};
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function busy(btn,on,txt){btn.disabled=on;if(txt!==undefined)btn.dataset.t=btn.dataset.t||btn.textContent,btn.textContent=on?txt:btn.dataset.t;else if(!on&&btn.dataset.t)btn.textContent=btn.dataset.t}
const setErr=(m,okk)=>{const e=$("#va-m");if(e){e.className=okk?"ok":"err";e.textContent=m||""}};
function onEnter(sel,fn){ov.querySelectorAll(sel).forEach(i=>i.addEventListener("keydown",e=>{if(e.key==="Enter")fn()}))}

function showLogin(){return new Promise(res=>{
  pane('<h2>Đăng nhập</h2><label>Số hiệu<i>*</i></label><input id="va-em" type="text" autocomplete="off" autocapitalize="none" autocorrect="off" spellcheck="false" placeholder="VD: 288801"><label>Mã PIN<i>*</i></label><div class="pw"><input id="va-pw" type="password" autocomplete="new-password" autocapitalize="none" autocorrect="off" spellcheck="false" placeholder="Nhập mã PIN"><button type="button" class="eye" id="va-sh" title="Hiện / ẩn mã PIN" aria-label="Hiện mã PIN">'+EYE+'</button></div><button class="go" id="va-go">Đăng nhập</button><p class="hint">Lần đầu đăng nhập: mã PIN là số hiệu của đồng chí, sau đó hệ thống yêu cầu đổi mã mới.</p><div id="va-m" class="err"></div><div class="lk"><a id="va-fg">Quên mã PIN?</a><a id="va-hd">Hướng dẫn đăng nhập</a></div>');
  const go=async()=>{let em=$("#va-em").value.trim().toLowerCase().replace(/\s+/g,""),pw=$("#va-pw").value;if(!em||!pw)return setErr("Nhập số hiệu và mã PIN.");
    if(!em.includes("@")&&!MA_NGANH.test(em))return setErr("Số hiệu gồm 6 chữ số. Tài khoản cũ: nhập đầy đủ địa chỉ email.");
    if(!em.includes("@"))em+="@"+(C.domain||"vphc.vn");   /* chỉ gõ tên → tự ghép đuôi của đơn vị */
    busy($("#va-go"),true,"Đang đăng nhập…");setErr("");
    try{const j=await authReq("/auth/v1/token?grant_type=password",{email:em,password:pw});saveSess(mkSess(j));res()}
    catch(e){setErr(e.message);busy($("#va-go"),false)}};
  $("#va-sh").onclick=()=>{const p=$("#va-pw");let an;if(p.type==="password"||p.classList.contains("kin")){if(p.type==="password")p.type="text";else{p.classList.remove("kin");p.dataset.k="1"}an=false}else{if(p.dataset.k)p.classList.add("kin");else p.type="password";an=true}$("#va-sh").setAttribute("aria-label",an?"Hiện mã PIN":"Ẩn mã PIN")};
  /* gõ liền 6 số → tự chèn gạch nối */
  $("#va-em").oninput=e=>{const x=e.target.value;if(/^\d{4,6}$/.test(x))e.target.value=x.slice(0,3)+"-"+x.slice(3)};
  $("#va-hd").onclick=()=>showGuide().then(()=>res(showLogin()));
  $("#va-go").onclick=go;onEnter("#va-em,#va-pw",go);$("#va-fg").onclick=()=>showForgot().then(()=>res(showLogin()));$("#va-em").focus()})}
function showGuide(){return new Promise(res=>{
  pane('<h2>Hướng dẫn đăng nhập</h2><p><b>Số hiệu</b> gồm 6 chữ số.</p><p><b>Lần đầu</b>: mã PIN là số hiệu, sau đó phải đổi mã mới (ít nhất 6 chữ số).</p><p>Đăng nhập xong, nhập tiếp <b>cụm khóa</b> để mở hồ sơ. Mã PIN và cụm khóa không được lưu lại.</p><p>Chưa có tài khoản hoặc quên mã PIN: báo Quản trị viên.</p><button class="go" id="va-go">Quay lại đăng nhập</button>');
  $("#va-go").onclick=()=>res()})}
function showForgot(){return new Promise(res=>{
  pane('<h2>Quên mã PIN</h2><p>Báo <b>Quản trị viên</b> đặt lại; mã PIN sẽ về số hiệu của bạn. Riêng tài khoản cũ dùng email thật: nhập email vào đây để nhận thư đặt lại.</p><label>Email</label><input id="va-em" type="text" autocapitalize="none" autocorrect="off" spellcheck="false"><button class="go" id="va-go">Gửi thư đặt lại</button><div id="va-m"></div><div class="lk"><a id="va-bk">Quay lại đăng nhập</a></div><p class="hint" style="margin-top:12px">Lưu ý: đổi mật khẩu đăng nhập không làm mất hồ sơ, nhưng <b>cụm khóa</b> thì không cấp lại được — hãy giữ mã khôi phục đã được cấp khi tạo cụm khóa.</p>');
  $("#va-bk").onclick=()=>res();
  $("#va-go").onclick=async()=>{let em=$("#va-em").value.trim().toLowerCase().replace(/\s+/g,"");if(!em)return setErr("Nhập tên đăng nhập hoặc email.");
    const dom="@"+(C.domain||"vphc.vn");if(!em.includes("@"))em+=dom;
    if(em.endsWith(dom))return setErr("Tài khoản "+em.slice(0,-dom.length)+" không có hộp thư nên không nhận được thư. Hãy liên hệ người quản trị để được cấp lại mật khẩu.");
    busy($("#va-go"),true,"Đang gửi…");
    try{await authReq("/auth/v1/recover?redirect_to="+encodeURIComponent(location.origin+location.pathname),{email:em});setErr("Đã gửi (nếu email đúng). Hãy mở thư và bấm liên kết trong đó.",true)}catch(e){setErr(e.message)}busy($("#va-go"),false)}})}
function showNewPass(title){return new Promise(res=>{
  pane('<h2>'+esc(title)+'</h2><p>Ít nhất 6 chữ số, không trùng số hiệu. (Khác với cụm khóa bảo vệ hồ sơ.)</p><label>Mã PIN mới</label><input id="va-p1" type="password" inputmode="numeric"><label>Nhập lại</label><input id="va-p2" type="password" inputmode="numeric"><button class="go" id="va-go">Lưu mã PIN</button><div id="va-m" class="err"></div><div class="lk"><a id="va-lo">Đăng xuất</a></div>');
  const go=async()=>{const a=$("#va-p1").value,b=$("#va-p2").value;const loi=loiPin(a);if(loi)return setErr(loi);if(a!==b)return setErr("Hai lần nhập chưa giống nhau.");
    busy($("#va-go"),true,"Đang lưu…");try{await authReq("/auth/v1/user",{password:a},"PUT",await token());res()}catch(e){setErr(e.message);busy($("#va-go"),false)}};
  $("#va-go").onclick=go;$("#va-lo").onclick=()=>logout(true);onEnter("#va-p1,#va-p2",go);$("#va-p1").focus()})}
function showSetup(){return new Promise(res=>{
  pane('<h2>Tạo cụm khóa bảo vệ hồ sơ</h2><p>Hồ sơ được mã hóa trên máy bạn bằng <b>cụm khóa</b> này trước khi gửi đi. Người quản trị hệ thống <b>không thể đọc</b> hồ sơ của bạn.</p><div class="warn">Nếu quên cả cụm khóa lẫn mã khôi phục thì <b>không ai lấy lại được hồ sơ</b>. Hãy chọn cụm khóa dễ nhớ nhưng khó đoán (từ 10 ký tự), khác mật khẩu đăng nhập.</div><label>Cụm khóa</label><input id="va-p1" type="password" autocomplete="new-password"><label>Nhập lại cụm khóa</label><input id="va-p2" type="password" autocomplete="new-password"><button class="go" id="va-go">Tạo và tiếp tục</button><div id="va-m" class="err"></div>');
  const go=async()=>{const a=$("#va-p1").value,b=$("#va-p2").value;if(a.length<10)return setErr("Cụm khóa cần tối thiểu 10 ký tự.");if(a!==b)return setErr("Hai lần nhập chưa giống nhau.");
    busy($("#va-go"),true,"Đang tạo khóa…");
    try{const raw=rnd(32),salt=rnd(16),rsalt=rnd(16),code=newCode();
      const wrap=await aesEnc(await kek(a,salt,ITER),raw),rwrap=await aesEnc(await kek(codeSecret(code),rsalt,ITER),raw);
      const info={v:1,iter:ITER,salt:b64(salt),wrap,riter:ITER,rsalt:b64(rsalt),rwrap};
      const id=await detId("keyinfo");
      await rest("POST","vault?on_conflict=id",{id,kind:"keyinfo",blob:JSON.stringify(info)},{Prefer:"resolution=ignore-duplicates,return=minimal"});
      const got=await fetchInfo();if(!got||got.salt!==info.salt){res("exists");return}   /* thiết bị khác đã tạo trước */
      DEK=await dekKey(raw,false);showCode(code).then(()=>res("ok"))}
    catch(e){setErr(e.message);busy($("#va-go"),false)}};
  $("#va-go").onclick=go;onEnter("#va-p1,#va-p2",go)})}
function showCode(code){return new Promise(res=>{
  pane('<h2>Mã khôi phục</h2><p>Đây là cách <b>duy nhất</b> lấy lại hồ sơ nếu bạn quên cụm khóa. Hãy chép ra giấy hoặc lưu ở nơi an toàn, <b>không gửi qua Zalo/mạng xã hội</b>.</p><div class="code" id="va-cd">'+code+'</div><button class="sec" id="va-cp">Sao chép</button><button class="sec" id="va-dl">Tải về (.txt)</button><label class="chk"><input id="va-ck" type="checkbox"> Tôi đã lưu mã khôi phục ở nơi an toàn</label><button class="go" id="va-go" disabled>Tiếp tục</button>');
  $("#va-cp").onclick=async()=>{try{await navigator.clipboard.writeText(code);$("#va-cp").textContent="Đã sao chép"}catch(e){}};
  $("#va-dl").onclick=()=>{const a=document.createElement("a");a.href=URL.createObjectURL(new Blob(["Mã khôi phục hồ sơ VPHC ("+(SESS&&SESS.email||"")+"):\r\n"+code+"\r\nGiữ bí mật. Không gửi qua mạng xã hội.\r\n"],{type:"text/plain"}));a.download="ma-khoi-phuc-VPHC.txt";document.body.append(a);a.click();a.remove()};
  $("#va-ck").onchange=e=>{$("#va-go").disabled=!e.target.checked};$("#va-go").onclick=()=>res()})}
async function fetchInfo(){const r=await rest("GET","vault?select=blob&kind=eq.keyinfo");return r&&r[0]?JSON.parse(r[0].blob):null}
function showUnlock(info){return new Promise(res=>{
  pane('<h2>Mở khóa hồ sơ</h2><p>Nhập cụm khóa để giải mã hồ sơ của '+esc(SESS.email||"bạn")+'.</p><label>Cụm khóa</label><input id="va-p1" type="password" autocomplete="new-password"><button class="go" id="va-go">Mở khóa</button><div id="va-m" class="err"></div><div class="lk"><a id="va-rc">Quên cụm khóa? Dùng mã khôi phục</a><a id="va-lo">Đăng xuất</a></div>');
  const go=async()=>{const p=$("#va-p1").value;if(!p)return setErr("Nhập cụm khóa.");busy($("#va-go"),true,"Đang mở khóa…");
    try{const raw=new Uint8Array(await aesDec(await kek(p,unb64(info.salt),info.iter),info.wrap));DEK=await dekKey(raw,false);res("ok")}
    catch(e){setErr("Cụm khóa không đúng.");busy($("#va-go"),false)}};
  $("#va-go").onclick=go;onEnter("#va-p1",go);$("#va-lo").onclick=()=>logout(true);
  $("#va-rc").onclick=()=>showRecover(info).then(ok=>res(ok?"ok":showUnlock(info)));$("#va-p1").focus()})}
function showRecover(info){return new Promise(res=>{
  pane('<h2>Khôi phục bằng mã</h2><p>Nhập mã khôi phục đã lưu và đặt cụm khóa mới.</p><label>Mã khôi phục</label><input id="va-cd" type="text" autocomplete="off" autocapitalize="characters" placeholder="XXXX-XXXX-XXXX-…"><label>Cụm khóa mới</label><input id="va-p1" type="password" autocomplete="new-password"><label>Nhập lại</label><input id="va-p2" type="password" autocomplete="new-password"><button class="go" id="va-go">Khôi phục</button><div id="va-m" class="err"></div><div class="lk"><a id="va-bk">Quay lại</a></div>');
  $("#va-bk").onclick=()=>res(false);
  $("#va-go").onclick=async()=>{const code=$("#va-cd").value,a=$("#va-p1").value,b=$("#va-p2").value;if(!code.trim())return setErr("Nhập mã khôi phục.");if(a.length<10)return setErr("Cụm khóa mới cần tối thiểu 10 ký tự.");if(a!==b)return setErr("Hai lần nhập chưa giống nhau.");
    busy($("#va-go"),true,"Đang khôi phục…");
    try{let raw;try{raw=new Uint8Array(await aesDec(await kek(codeSecret(code),unb64(info.rsalt),info.riter),info.rwrap))}catch(e){throw new Error("Mã khôi phục không đúng.")}
      const salt=rnd(16);info.salt=b64(salt);info.iter=ITER;info.wrap=await aesEnc(await kek(a,salt,ITER),raw);
      await rest("POST","vault?on_conflict=id",{id:await detId("keyinfo"),kind:"keyinfo",blob:JSON.stringify(info)},{Prefer:"resolution=merge-duplicates,return=minimal"});
      DEK=await dekKey(raw,false);res(true)}
    catch(e){setErr(e.message);busy($("#va-go"),false)}}})}

/* ---------- duyệt tài khoản (cần chạy supabase_duyet.sql; chưa chạy thì bỏ qua bước này) ---------- */
let QT=false;
async function quyen(){
  try{const r=await rest("GET","duyet?select=*&user_id=eq."+SESS.uid);return r&&r[0]||{duyet:false}}
  catch(e){if(e.status===404)return null;throw e}}
function showPending(lan){return new Promise(res=>{
  pane('<h2>Chờ duyệt</h2><p>Tài khoản <b>'+esc(String(SESS.email||"").split("@")[0])+'</b> đang bị khóa hoặc chưa được người quản trị duyệt.</p><p>Hãy báo người quản trị, khi được duyệt thì bấm <b>Kiểm tra lại</b>.</p><button class="go" id="va-go">Kiểm tra lại</button><button type="button" class="go phu" id="va-lo">Đăng xuất</button><div id="va-m" class="err">'+(lan?"Vẫn chưa được duyệt.":"")+'</div>');
  $("#va-go").onclick=()=>res();$("#va-lo").onclick=()=>logout(true)})}
const dsTaiKhoan=()=>rest("GET","duyet?select=*&order=duyet.asc,tao.desc");
async function themNguoi(sh,hoTen){
  const email=sh+"@"+(C.domain||"vphc.vn");let uid;
  try{const j=await authReq("/auth/v1/signup",{email,password:sh.replace("-",""),data:{ho_ten:hoTen}});uid=j.user&&j.user.id||j.id}   /* không giữ phiên của người mới */
  catch(e){throw /already/i.test(e.message)?new Error("Số hiệu này đã có tài khoản."):e}
  if(!uid)throw new Error("Máy chủ không tạo được tài khoản.");
  await rest("PATCH","duyet?user_id=eq."+encodeURIComponent(uid),{duyet:true,phai_doi:true},{Prefer:"return=minimal"})}
async function showDuyet(thongBao){
  const T="<h2>Quản trị người dùng</h2>";
  pane(T+'<p>Đang tải…</p>');
  let ds;try{ds=await dsTaiKhoan()||[]}catch(e){pane(T+'<p>'+esc(e.message)+'</p><div class="lk"><a id="va-x">Đóng</a></div>');$("#va-x").onclick=closeOv;return}
  const sh=u=>u.email.split("@")[0];
  const dong=u=>'<div class="tk'+(u.duyet?"":" cho")+'"><div><b>'+esc(sh(u))+'</b> '+esc(u.ho_ten)+'<small>'+(u.quan_tri?"Quản trị":!u.duyet?"Đang khóa / chờ duyệt":u.phai_doi?"Chưa đổi PIN":"Đang dùng")+'</small></div>'+
    (u.quan_tri?"":'<span>'+(u.duyet&&MA_NGANH.test(sh(u))?'<button class="sec" data-pin="'+esc(u.user_id)+'" data-sh="'+esc(sh(u))+'">Đặt lại PIN</button>':"")+'<button class="sec" data-id="'+esc(u.user_id)+'" data-v="'+(u.duyet?0:1)+'">'+(u.duyet?"Khóa":"Duyệt")+'</button></span>')+'</div>';
  pane(T+'<label>Số hiệu</label><input id="va-em" type="text" inputmode="numeric" placeholder="6 chữ số"><label>Họ và tên</label><input id="va-ht" type="text" maxlength="80"><button class="go" id="va-go">Thêm người</button><div id="va-m" class="err"></div><div class="ds">'+(ds.map(dong).join("")||"Chưa có tài khoản nào.")+'</div><div class="lk"><a id="va-rl">Tải lại</a><a id="va-x">Đóng</a></div>');
  if(thongBao)setErr(thongBao,true);
  $("#va-x").onclick=closeOv;$("#va-rl").onclick=()=>showDuyet();
  $("#va-em").oninput=e=>{const x=e.target.value;if(/^\d{4,6}$/.test(x))e.target.value=x.slice(0,3)+"-"+x.slice(3)};
  const them=async()=>{const m=$("#va-em").value.trim(),ht=$("#va-ht").value.trim();if(!MA_NGANH.test(m))return setErr("Số hiệu gồm 6 chữ số.");if(!ht)return setErr("Nhập họ và tên.");
    busy($("#va-go"),true,"Đang thêm…");try{await themNguoi(m,ht);await showDuyet("Đã thêm "+m+". Mã PIN lần đầu: "+m.replace("-",""))}catch(e){setErr(e.message);busy($("#va-go"),false)}};
  $("#va-go").onclick=them;onEnter("#va-em,#va-ht",them);
  ov.querySelectorAll("button[data-id]").forEach(b=>b.onclick=async()=>{b.disabled=true;
    try{await rest("PATCH","duyet?user_id=eq."+encodeURIComponent(b.dataset.id),{duyet:b.dataset.v==="1"},{Prefer:"return=minimal"});await showDuyet()}
    catch(e){setErr(e.message);b.disabled=false}});
  ov.querySelectorAll("button[data-pin]").forEach(b=>b.onclick=async()=>{const s=b.dataset.sh;if(!confirm("Đặt lại mã PIN của "+s+" về số hiệu?"))return;b.disabled=true;
    try{await rest("POST","rpc/dat_lai_pin",{uid:b.dataset.pin});await showDuyet("Đã đặt lại. Mã PIN của "+s+": "+s.replace("-",""))}
    catch(e){setErr(e.message);b.disabled=false}})}

/* ---------- tài khoản ---------- */
async function logout(skipConfirm){
  if(pend.size&&!skipConfirm&&!confirm("Còn thay đổi chưa đồng bộ lên tài khoản. Đăng xuất bây giờ sẽ MẤT các thay đổi đó. Vẫn đăng xuất?"))return;
  try{await flush()}catch(e){}
  try{if(SESS)await authReq("/auth/v1/logout",null,"POST",SESS.a)}catch(e){}
  const uid=SESS&&SESS.uid;if(uid)LS.removeItem("vphc_pend:"+uid);
  saveSess(null);DEK=null;items.clear();pend.clear();location.reload()}
function accountModal(){
  if(document.getElementById("va"))return;
  pane('<h2>Tài khoản</h2><p>'+esc(SESS.email||"")+'</p>'+(QT?'<button class="sec" id="va-a0">Quản trị người dùng</button>':"")+'<button class="sec" id="va-a1">Đổi mã PIN</button><button class="sec" id="va-a2">Đổi cụm khóa</button><button class="sec" id="va-a3">Tạo mã khôi phục mới</button><button class="sec" id="va-a4">Đăng xuất khỏi thiết bị này</button><div id="va-m"></div><div class="lk"><a id="va-x">Đóng</a></div>');
  if(QT)$("#va-a0").onclick=()=>showDuyet();
  $("#va-x").onclick=closeOv;$("#va-a4").onclick=()=>{closeOv();logout()};
  $("#va-a1").onclick=async()=>{await showNewPass("Đổi mã PIN");closeOv()};
  const withKey=async(title,fn)=>{ /* yêu cầu nhập lại cụm khóa hiện tại để lấy khóa gốc */
    const info=await fetchInfo();
    pane('<h2>'+title+'</h2><label>Cụm khóa hiện tại</label><input id="va-p0" type="password" autocomplete="off">'+fn.html+'<button class="go" id="va-go">'+fn.btn+'</button><div id="va-m" class="err"></div><div class="lk"><a id="va-x">Hủy</a></div>');
    $("#va-x").onclick=closeOv;
    $("#va-go").onclick=async()=>{busy($("#va-go"),true,"Đang xử lý…");
      try{let raw;try{raw=new Uint8Array(await aesDec(await kek($("#va-p0").value,unb64(info.salt),info.iter),info.wrap))}catch(e){throw new Error("Cụm khóa hiện tại không đúng.")}
        await fn.run(raw,info,$)}catch(e){setErr(e.message);busy($("#va-go"),false)}}};
  $("#va-a2").onclick=()=>withKey("Đổi cụm khóa",{html:'<label>Cụm khóa mới</label><input id="va-p1" type="password" autocomplete="new-password"><label>Nhập lại</label><input id="va-p2" type="password" autocomplete="new-password">',btn:"Đổi cụm khóa",
    run:async(raw,info)=>{const a=$("#va-p1").value;if(a.length<10)throw new Error("Cụm khóa mới cần tối thiểu 10 ký tự.");if(a!==$("#va-p2").value)throw new Error("Hai lần nhập chưa giống nhau.");
      const salt=rnd(16);info.salt=b64(salt);info.iter=ITER;info.wrap=await aesEnc(await kek(a,salt,ITER),raw);
      await rest("POST","vault?on_conflict=id",{id:await detId("keyinfo"),kind:"keyinfo",blob:JSON.stringify(info)},{Prefer:"resolution=merge-duplicates,return=minimal"});
      closeOv();status("Đã đổi cụm khóa")}});
  $("#va-a3").onclick=()=>withKey("Tạo mã khôi phục mới",{html:'<p>Mã cũ sẽ không còn dùng được.</p>',btn:"Tạo mã mới",
    run:async(raw,info)=>{const code=newCode(),rsalt=rnd(16);info.rsalt=b64(rsalt);info.riter=ITER;info.rwrap=await aesEnc(await kek(codeSecret(code),rsalt,ITER),raw);
      await rest("POST","vault?on_conflict=id",{id:await detId("keyinfo"),kind:"keyinfo",blob:JSON.stringify(info)},{Prefer:"resolution=merge-duplicates,return=minimal"});
      await showCode(code);closeOv()}})}

/* ---------- cổng vào ---------- */
function parseHash(){
  const h=location.hash.replace(/^#/,"");if(!h||!/access_token|error/.test(h))return null;
  const p=new URLSearchParams(h);history.replaceState(null,"",location.pathname+location.search);
  if(p.get("error_description"))return{err:p.get("error_description").replace(/\+/g," ")};
  if(p.get("access_token")){saveSess({a:p.get("access_token"),r:p.get("refresh_token"),exp:Date.now()+(+p.get("expires_in")||3600)*1000,uid:null,email:null});return{type:p.get("type")}}
  return null}
async function fillUser(){const u=await (async()=>{const r=await fetch(BASE+"/auth/v1/user",{headers:{apikey:ANON,Authorization:"Bearer "+SESS.a}});return r.ok?r.json():null})();if(u){SESS.uid=u.id;SESS.email=u.email;saveSess(SESS)}}
let gated=null;
function gate(){return gated||(gated=(async()=>{
  const hs=parseHash();
  try{
    if(hs&&hs.type&&SESS){await fillUser();if(hs.type==="recovery"||hs.type==="invite"||hs.type==="signup"){await showNewPass("Đặt mã PIN mới")}}
    for(;;){
      if(!SESS){await showLogin()}
      try{await token();if(!SESS.uid)await fillUser();break}catch(e){if(e.auth){saveSess(null);continue}throw e}}
    if(SESS.email==null||SESS.uid==null){saveSess(null);return gate()}
    for(let lan=0;;){const q=await quyen();if(!q){QT=false;break}if(!q.duyet){await showPending(lan++);continue}if(q.phai_doi){await showNewPass("Đổi mã PIN lần đầu");continue}QT=!!q.quan_tri;break}
    /* nạp các thay đổi còn treo từ lần trước */
    try{const pp=JSON.parse(LS.getItem(pendKey())||"[]");for(const p of pp)pend.set(p.id,p)}catch(e){}
    let info=await fetchInfo();
    if(!info){const r=await showSetup();if(r==="exists")info=await fetchInfo()}
    if(info&&!DEK)await showUnlock(info);
    pane('<h2>Đang tải hồ sơ…</h2><p>Giải mã dữ liệu của bạn trên thiết bị này.</p>');
    await loadAll();
    for(const p of pend.values()){if(p.op==="del"){for(const [k,it] of [...items])if(it.id===p.id)items.delete(k);continue}   /* thay đổi chưa kịp gửi lần trước: hiện ngay bản đó */
      try{const o=await dec(p.blob);items.set(o.k,{k:o.k,kind:p.kind,id:p.id,val:o.v,upd:p.base||undefined})}catch(e){}}
    if(pend.size)flush();
    closeOv();
    if(QT)dsTaiKhoan().then(ds=>{const n=(ds||[]).filter(u=>!u.duyet).length;if(n)status("Có "+n+" tài khoản đang khóa / chờ duyệt",true)}).catch(()=>{});
    /* chuyển hồ sơ cũ lưu cục bộ (trước khi có tài khoản) vào tài khoản */
    const old=Object.keys(LS).filter(k=>k.startsWith("vphc_case:"));
    if(old.length&&confirm("Trên thiết bị này có "+old.length+" hồ sơ lưu cục bộ từ trước. Chuyển vào tài khoản "+SESS.email+" (mã hóa) không?")){
      for(const k of old){try{DB.set(k,JSON.parse(LS.getItem(k)));LS.removeItem(k)}catch(e){}}}
  }catch(e){closeOv();throw e}
})())}
function bindUI(){const b=document.getElementById("bQuit");if(!b)return;b.title="Tài khoản: "+(SESS&&SESS.email||"");b.onclick=accountModal}
document.addEventListener("visibilitychange",()=>{if(document.visibilityState==="visible")refreshData();else flush(true)});
addEventListener("pagehide",()=>flush(true));
/* phần dùng chung của đội: bảng riêng, chỉ tổ công tác, địa bàn, gõ tắt (không mã hóa đầu cuối để cả đội đọc được) */
const chung=async()=>Object.fromEntries((await rest("GET","dung_chung?select=loai,data,updated_at")||[]).map(r=>[r.loai,r]));
const guiChung=(loai,data)=>rest("POST","dung_chung?on_conflict=loai",{loai,data},{Prefer:"resolution=merge-duplicates,return=minimal"});
const API=window.VPHC_VAULT={chung,guiChung,DB,gate,refresh:refreshData,flush:()=>flush(),sync:()=>({pending:pend.size,bad,online:navigator.onLine!==false}),bindUI,logout:()=>logout(),account:accountModal};
})();
