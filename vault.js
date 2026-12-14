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
  if(/invalid login|invalid_credentials/i.test(m))return"Sai email hoặc mật khẩu.";
  if(/not confirmed/i.test(m))return"Tài khoản chưa được xác nhận. Hãy liên hệ người quản trị.";
  if(/rate limit|too many|over_.*rate/i.test(m)||st===429)return"Thao tác quá nhiều lần. Hãy chờ vài phút rồi thử lại.";
  if(/password.*(short|least|weak)|weak_password/i.test(m))return"Mật khẩu quá yếu (cần tối thiểu 8 ký tự).";
  if(/same.*password|different from the old/i.test(m))return"Mật khẩu mới phải khác mật khẩu cũ.";
  if(/signups? .*disabled|not allowed/i.test(m))return"Chưa được cấp quyền. Hãy liên hệ người quản trị.";
  return m||("Lỗi máy chủ ("+st+")")}
const netErr=e=>/Failed to fetch|NetworkError|Load failed/i.test(e&&e.message||"")?new Error("Không kết nối được máy chủ. Hãy kiểm tra mạng."):e;

/* ---------- phiên đăng nhập ---------- */
let SESS=null,STORE=LS;
try{const a=LS.getItem("vphc_auth"),b=SS.getItem("vphc_auth");if(a){SESS=JSON.parse(a);STORE=LS}else if(b){SESS=JSON.parse(b);STORE=SS}}catch(e){}
const saveSess=(s,store)=>{LS.removeItem("vphc_auth");SS.removeItem("vphc_auth");SESS=s;if(s){STORE=store||STORE;STORE.setItem("vphc_auth",JSON.stringify(s))}};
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
const kindOf=k=>k==="vphc_settings"?"settings":k==="vphc_draft"?"draft":k.startsWith("vphc_case:")?"case":null;

/* khóa ghi nhớ trên thiết bị (IndexedDB, không xuất được) */
const idb=()=>new Promise((res,rej)=>{const r=indexedDB.open("vphc_keys",1);r.onupgradeneeded=()=>r.result.createObjectStore("k");r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error)});
const idbGet=async k=>{try{const d=await idb();return await new Promise(res=>{const q=d.transaction("k").objectStore("k").get(k);q.onsuccess=()=>res(q.result);q.onerror=()=>res(null)})}catch(e){return null}};
const idbPut=async(k,v)=>{try{const d=await idb();await new Promise(res=>{const t=d.transaction("k","readwrite");t.objectStore("k").put(v,k);t.oncomplete=res;t.onerror=res})}catch(e){}};
const idbDel=async k=>{try{const d=await idb();await new Promise(res=>{const t=d.transaction("k","readwrite");t.objectStore("k").delete(k);t.oncomplete=res;t.onerror=res})}catch(e){}};

/* ---------- kho dữ liệu trong bộ nhớ + đồng bộ ---------- */
const items=new Map();            /* khoá logic → {id,kind,val,upd} */
let pend=new Map();               /* id → {op,id,kind,blob} đã mã hóa, chờ đẩy lên */
const pendKey=()=>"vphc_pend:"+(SESS&&SESS.uid);
const savePend=()=>{try{pend.size?LS.setItem(pendKey(),JSON.stringify([...pend.values()])):LS.removeItem(pendKey())}catch(e){}};
let chain=Promise.resolve(),timer=null,retryT=null,bad=false;
function status(t,err){let el=document.getElementById("va-stat");if(!el){el=document.createElement("div");el.id="va-stat";document.body.append(el)}
  el.textContent=t||"";el.className=err?"err":"";el.style.display=t?"block":"none";clearTimeout(status.t);if(t&&!err)status.t=setTimeout(()=>{el.style.display="none"},2200)}
function queue(it,del){
  chain=chain.then(async()=>{try{
    if(del)pend.set(it.id,{op:"del",id:it.id,kind:it.kind});
    else pend.set(it.id,{op:"put",id:it.id,kind:it.kind,blob:await enc({k:it.k,v:it.val})});
    savePend();schedule(it.kind==="draft"?1500:150)}catch(e){}})}
function schedule(ms){clearTimeout(timer);timer=setTimeout(flush,ms)}
async function flush(keep){
  if(!pend.size||!SESS||!DEK)return;
  const batch=[...pend.values()];
  try{
    for(const p of batch){
      if(p.op==="put")await rest("POST","vault?on_conflict=id",{id:p.id,kind:p.kind,blob:p.blob},{Prefer:"resolution=merge-duplicates,return=minimal"},keep&&p.blob.length<50000);
      else await rest("DELETE","vault?id=eq."+p.id,undefined,{Prefer:"return=minimal"},keep);
      if(pend.get(p.id)===p||(pend.get(p.id)&&pend.get(p.id).blob===p.blob))pend.delete(p.id);
    }
    savePend();bad=false;status(pend.size?"":"Đã lưu vào tài khoản");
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
  for(const r of rows||[]){try{const o=await dec(r.blob);items.set(o.k,{k:o.k,kind:r.kind,id:r.id,val:o.v,upd:r.updated_at})}catch(e){bad++}}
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
      for(const r of rows||[]){try{const o=await dec(r.blob);for(const [k,it] of [...items])if(it.id===r.id&&k!==o.k)items.delete(k);items.set(o.k,{k:o.k,kind:r.kind,id:r.id,val:o.v,upd:r.updated_at})}catch(e){}}}
  }catch(e){}}

/* ---------- giao diện đăng nhập ---------- */
const CSS=`#va{position:fixed;inset:0;z-index:10001;background:radial-gradient(120% 120% at 0 0,#1d4f8f,#0f2a4a 55%,#0a1f38);display:flex;align-items:center;justify-content:center;padding:16px;font:15px "Segoe UI",system-ui,sans-serif;overflow:auto}
#va .c{background:#fff;color:#1a2433;border-radius:18px;max-width:430px;width:100%;padding:26px 24px;box-shadow:0 24px 70px #0008}
#va h2{margin:0 0 4px;font-size:20px;color:#0f2a4a}#va p{margin:6px 0 14px;color:#5b6b7d;font-size:13.5px;line-height:1.45}
#va label{display:block;font-weight:600;font-size:13px;margin:12px 0 4px;color:#33425a}
#va input[type=email],#va input[type=password],#va input[type=text]{width:100%;border:1px solid #cfd8e4;border-radius:10px;padding:12px;font-size:16px;outline:none;box-sizing:border-box}
#va input:focus{border-color:#2563eb;box-shadow:0 0 0 3px #2563eb26}
#va .chk{display:flex;gap:8px;align-items:flex-start;font-weight:400;font-size:13px;margin:14px 0 0}#va .chk input{margin-top:3px}
#va button.go{width:100%;margin-top:16px;border:0;border-radius:11px;padding:13px;font-size:16px;font-weight:700;color:#fff;background:linear-gradient(#3b7bf0,#2563eb);cursor:pointer}
#va button.go:disabled{opacity:.55;cursor:default}
#va button.sec{border:1px solid #cfd8e4;background:#fff;border-radius:10px;padding:10px 14px;font-weight:600;cursor:pointer;color:#2c3b4d;margin:4px 6px 0 0;font-size:14px}
#va a{color:#2563eb;cursor:pointer;font-size:13.5px;text-decoration:underline}#va .lk{display:flex;justify-content:space-between;margin-top:14px;gap:10px;flex-wrap:wrap}
#va .err{color:#b3261e;font-size:13.5px;margin-top:10px;min-height:18px}#va .ok{color:#15803d;font-size:13.5px;margin-top:10px}
#va .code{font:700 19px/1.5 Consolas,monospace;background:#f3f7ff;border:1px dashed #6a93e0;border-radius:12px;padding:14px;text-align:center;letter-spacing:1px;word-break:break-all;margin:10px 0;user-select:all}
#va .warn{background:#fff7e0;border:1px solid #f0d58a;border-radius:10px;padding:10px 12px;font-size:13px;color:#7a5a00;margin:10px 0}
#va .hd{display:flex;gap:12px;align-items:center;margin-bottom:10px}#va .hd svg{width:38px;height:38px;flex:none}
#va-stat{position:fixed;left:10px;bottom:10px;z-index:60;background:#17212e;color:#fff;padding:7px 12px;border-radius:9px;font:13px "Segoe UI",system-ui,sans-serif;display:none;box-shadow:0 6px 18px #0005}
#va-stat.err{background:#b3261e}
@media(max-width:820px){#va-stat{bottom:70px}}`;
const LOGO='<svg viewBox="0 0 64 64"><path d="M32 2.5 56 11v19c0 16-10.5 27.5-24 33C18.5 57.5 8 46 8 30V11z" fill="#f2c94c"/><path d="M32 6 52.5 13.2V30c0 14-9 24-20.5 29.2C20.5 54 11.5 44 11.5 30V13.2z" fill="#2557c8"/><rect x="24" y="29" width="16" height="13" rx="2.5" fill="#fff"/><path d="M27 29v-4a5 5 0 0 1 10 0v4" stroke="#fff" stroke-width="3" fill="none"/></svg>';
let ov=null;
function pane(html){if(!document.getElementById("va-css")){const s=document.createElement("style");s.id="va-css";s.textContent=CSS;document.head.append(s)}
  if(!ov){ov=document.createElement("div");ov.id="va";document.body.append(ov)}
  ov.innerHTML='<div class="c"><div class="hd">'+LOGO+'<div><b style="font-size:16px;color:#0f2a4a">Lập hồ sơ xử phạt VPHC</b><div style="font-size:12px;color:#7a8799">Hồ sơ của bạn được mã hóa trước khi lưu</div></div></div>'+html+'</div>';return ov}
const $=s=>ov.querySelector(s);
const closeOv=()=>{if(ov){ov.remove();ov=null}};
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function busy(btn,on,txt){btn.disabled=on;if(txt!==undefined)btn.dataset.t=btn.dataset.t||btn.textContent,btn.textContent=on?txt:btn.dataset.t}
const setErr=(m,okk)=>{const e=$("#va-m");if(e){e.className=okk?"ok":"err";e.textContent=m||""}};
function onEnter(sel,fn){ov.querySelectorAll(sel).forEach(i=>i.addEventListener("keydown",e=>{if(e.key==="Enter")fn()}))}

function showLogin(){return new Promise(res=>{
  pane('<h2>Đăng nhập</h2><p>Dùng tài khoản do người quản trị cấp.</p><label>Tên đăng nhập hoặc email</label><input id="va-em" type="text" autocomplete="username" inputmode="email" autocapitalize="none" autocorrect="off" spellcheck="false"><label>Mật khẩu</label><input id="va-pw" type="password" autocomplete="current-password" autocapitalize="none" autocorrect="off" spellcheck="false"><label class="chk"><input id="va-sh" type="checkbox"> Hiện mật khẩu để kiểm tra</label><label class="chk"><input id="va-rem" type="checkbox"> Ghi nhớ đăng nhập trên thiết bị này (không dùng cho máy chung)</label><button class="go" id="va-go">Đăng nhập</button><div id="va-m" class="err"></div><div class="lk"><a id="va-fg">Quên mật khẩu?</a></div><p style="font-size:12px;opacity:.7;margin-top:10px">Trên thiết bị mới, sau khi đăng nhập bạn sẽ được hỏi thêm <b>cụm khóa</b> bảo vệ hồ sơ (khác mật khẩu đăng nhập).</p>');
  const go=async()=>{let em=$("#va-em").value.trim().toLowerCase().replace(/\s+/g,""),pw=$("#va-pw").value;if(!em||!pw)return setErr("Nhập tên đăng nhập (hoặc email) và mật khẩu.");
    if(!em.includes("@"))em+="@"+(C.domain||"vphc.vn");   /* chỉ gõ tên → tự ghép đuôi của đơn vị */
    busy($("#va-go"),true,"Đang đăng nhập…");setErr("");
    try{const j=await authReq("/auth/v1/token?grant_type=password",{email:em,password:pw});saveSess(mkSess(j),$("#va-rem").checked?LS:SS);res()}
    catch(e){setErr(e.message);busy($("#va-go"),false)}};
  $("#va-sh").onchange=e=>{$("#va-pw").type=e.target.checked?"text":"password"};
  $("#va-go").onclick=go;onEnter("#va-em,#va-pw",go);$("#va-fg").onclick=()=>showForgot().then(()=>res(showLogin()));$("#va-em").focus()})}
function showForgot(){return new Promise(res=>{
  pane('<h2>Quên mật khẩu</h2><p>Tài khoản do người quản trị cấp <b>không có hộp thư</b> nên hệ thống không tự gửi được mật khẩu mới. Hãy báo tên đăng nhập của bạn cho người quản trị để được cấp lại mật khẩu. Nếu tài khoản của bạn dùng email thật, nhập email vào đây để nhận thư đặt lại.</p><label>Tên đăng nhập hoặc email</label><input id="va-em" type="text" autocapitalize="none" autocorrect="off" spellcheck="false"><button class="go" id="va-go">Gửi thư đặt lại</button><div id="va-m"></div><div class="lk"><a id="va-bk">Quay lại đăng nhập</a></div><p class="hint" style="margin-top:12px">Lưu ý: đổi mật khẩu đăng nhập không làm mất hồ sơ, nhưng <b>cụm khóa</b> thì không cấp lại được — hãy giữ mã khôi phục đã được cấp khi tạo cụm khóa.</p>');
  $("#va-bk").onclick=()=>res();
  $("#va-go").onclick=async()=>{let em=$("#va-em").value.trim().toLowerCase().replace(/\s+/g,"");if(!em)return setErr("Nhập tên đăng nhập hoặc email.");
    const dom="@"+(C.domain||"vphc.vn");if(!em.includes("@"))em+=dom;
    if(em.endsWith(dom))return setErr("Tài khoản "+em.slice(0,-dom.length)+" không có hộp thư nên không nhận được thư. Hãy liên hệ người quản trị để được cấp lại mật khẩu.");
    busy($("#va-go"),true,"Đang gửi…");
    try{await authReq("/auth/v1/recover?redirect_to="+encodeURIComponent(location.origin+location.pathname),{email:em});setErr("Đã gửi (nếu email đúng). Hãy mở thư và bấm liên kết trong đó.",true)}catch(e){setErr(e.message)}busy($("#va-go"),false)}})}
function showNewPass(title){return new Promise(res=>{
  pane('<h2>'+esc(title)+'</h2><p>Mật khẩu đăng nhập, tối thiểu 8 ký tự. (Khác với cụm khóa bảo vệ hồ sơ.)</p><label>Mật khẩu mới</label><input id="va-p1" type="password" autocomplete="new-password"><label>Nhập lại</label><input id="va-p2" type="password" autocomplete="new-password"><button class="go" id="va-go">Lưu mật khẩu</button><div id="va-m" class="err"></div>');
  const go=async()=>{const a=$("#va-p1").value,b=$("#va-p2").value;if(a.length<8)return setErr("Mật khẩu cần tối thiểu 8 ký tự.");if(a!==b)return setErr("Hai lần nhập chưa giống nhau.");
    busy($("#va-go"),true,"Đang lưu…");try{await authReq("/auth/v1/user",{password:a},"PUT",await token());res()}catch(e){setErr(e.message);busy($("#va-go"),false)}};
  $("#va-go").onclick=go;onEnter("#va-p1,#va-p2",go)})}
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
  pane('<h2>Mở khóa hồ sơ</h2><p>Nhập cụm khóa để giải mã hồ sơ của '+esc(SESS.email||"bạn")+'.</p><label>Cụm khóa</label><input id="va-p1" type="password" autocomplete="off"><label class="chk"><input id="va-rm" type="checkbox"> Không hỏi lại trên thiết bị này (không dùng cho máy chung)</label><button class="go" id="va-go">Mở khóa</button><div id="va-m" class="err"></div><div class="lk"><a id="va-rc">Quên cụm khóa? Dùng mã khôi phục</a><a id="va-lo">Đăng xuất</a></div>');
  const go=async()=>{const p=$("#va-p1").value;if(!p)return setErr("Nhập cụm khóa.");busy($("#va-go"),true,"Đang mở khóa…");
    try{const raw=new Uint8Array(await aesDec(await kek(p,unb64(info.salt),info.iter),info.wrap));DEK=await dekKey(raw,false);
      if($("#va-rm").checked)await idbPut("dek:"+SESS.uid,DEK);res("ok")}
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

/* ---------- tài khoản ---------- */
async function logout(skipConfirm){
  if(pend.size&&!skipConfirm&&!confirm("Còn thay đổi chưa đồng bộ lên tài khoản. Đăng xuất bây giờ sẽ MẤT các thay đổi đó. Vẫn đăng xuất?"))return;
  try{await flush()}catch(e){}
  try{if(SESS)await authReq("/auth/v1/logout",null,"POST",SESS.a)}catch(e){}
  const uid=SESS&&SESS.uid;if(uid){await idbDel("dek:"+uid);LS.removeItem("vphc_pend:"+uid)}
  saveSess(null);DEK=null;items.clear();pend.clear();location.reload()}
function accountModal(){
  if(document.getElementById("va"))return;
  pane('<h2>Tài khoản</h2><p>'+esc(SESS.email||"")+'</p><button class="sec" id="va-a1">Đổi mật khẩu đăng nhập</button><button class="sec" id="va-a2">Đổi cụm khóa</button><button class="sec" id="va-a3">Tạo mã khôi phục mới</button><button class="sec" id="va-a4">Đăng xuất khỏi thiết bị này</button><div id="va-m"></div><div class="lk"><a id="va-x">Đóng</a></div>');
  $("#va-x").onclick=closeOv;$("#va-a4").onclick=()=>{closeOv();logout()};
  $("#va-a1").onclick=async()=>{await showNewPass("Đổi mật khẩu đăng nhập");closeOv()};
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
  if(p.get("access_token")){saveSess({a:p.get("access_token"),r:p.get("refresh_token"),exp:Date.now()+(+p.get("expires_in")||3600)*1000,uid:null,email:null},LS);return{type:p.get("type")}}
  return null}
async function fillUser(){const u=await (async()=>{const r=await fetch(BASE+"/auth/v1/user",{headers:{apikey:ANON,Authorization:"Bearer "+SESS.a}});return r.ok?r.json():null})();if(u){SESS.uid=u.id;SESS.email=u.email;saveSess(SESS)}}
let gated=null;
function gate(){return gated||(gated=(async()=>{
  const hs=parseHash();
  try{
    if(hs&&hs.type&&SESS){await fillUser();if(hs.type==="recovery"||hs.type==="invite"||hs.type==="signup"){await showNewPass(hs.type==="recovery"?"Đặt mật khẩu mới":"Tạo mật khẩu của bạn")}}
    for(;;){
      if(!SESS){await showLogin()}
      try{await token();if(!SESS.uid)await fillUser();break}catch(e){if(e.auth){saveSess(null);continue}throw e}}
    if(SESS.email==null||SESS.uid==null){saveSess(null);return gate()}
    /* nạp các thay đổi còn treo từ lần trước */
    try{const pp=JSON.parse(LS.getItem(pendKey())||"[]");for(const p of pp)pend.set(p.id,p)}catch(e){}
    let info=await fetchInfo();
    if(!info){const r=await showSetup();if(r==="exists")info=await fetchInfo()}
    if(info&&!DEK){const k=await idbGet("dek:"+SESS.uid);if(k){try{
        const test=await rest("GET","vault?select=blob&kind=neq.keyinfo&limit=1");DEK=k;if(test&&test[0])await dec(test[0].blob)}catch(e){DEK=null}}
      if(!DEK)await showUnlock(info)}
    pane('<h2>Đang tải hồ sơ…</h2><p>Giải mã dữ liệu của bạn trên thiết bị này.</p>');
    await loadAll();
    if(pend.size)flush();
    closeOv();
    /* chuyển hồ sơ cũ lưu cục bộ (trước khi có tài khoản) vào tài khoản */
    const old=Object.keys(LS).filter(k=>k.startsWith("vphc_case:"));
    if(old.length&&confirm("Trên thiết bị này có "+old.length+" hồ sơ lưu cục bộ từ trước. Chuyển vào tài khoản "+SESS.email+" (mã hóa) không?")){
      for(const k of old){try{DB.set(k,JSON.parse(LS.getItem(k)));LS.removeItem(k)}catch(e){}}}
  }catch(e){closeOv();throw e}
})())}
function bindUI(){const b=document.getElementById("bQuit");if(!b)return;b.title="Tài khoản: "+(SESS&&SESS.email||"");b.onclick=accountModal}
document.addEventListener("visibilitychange",()=>{if(document.visibilityState==="visible")refreshData();else flush(true)});
addEventListener("pagehide",()=>flush(true));
window.VPHC_VAULT={DB,gate,refresh:refreshData,flush:()=>flush(),sync:()=>({pending:pend.size,bad,online:navigator.onLine!==false}),bindUI,logout:()=>logout(),account:accountModal};
})();
