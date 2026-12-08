/* Chạy Python (Pyodide) ngoài luồng giao diện để thao tác không bị đơ. Mọi file lấy từ chính trang này, không gọi dịch vụ ngoài. */
importScripts("pyodide/pyodide.js");
let py=null;
const ready=(async()=>{
  const say=s=>postMessage({status:s});
  say("Nạp bộ xử lý Python…");
  py=await loadPyodide({indexURL:"pyodide/"});
  say("Nạp thư viện xử lý Word…");
  await py.loadPackage(["lxml","typing-extensions"]);
  const whl=await (await fetch("pyodide/python_docx-1.2.0-py3-none-any.whl")).arrayBuffer();
  py.unpackArchive(whl,"wheel");
  say("Nạp biểu mẫu…");
  const pack=await (await fetch("pack.zip")).arrayBuffer();
  py.unpackArchive(pack,"zip",{extractDir:"/"});
  py.runPython("import sys\nsys.path.insert(0,'/app')\nimport webapi");
  say("Sẵn sàng");
})();
onmessage=async e=>{
  const {id,fn,arg}=e.data;
  try{await ready;const r=py.pyimport("webapi")[fn](arg);postMessage({id,ok:true,res:r})}
  catch(err){postMessage({id,ok:false,error:String(err&&err.message||err).split("\n").slice(-3).join(" ")})}
};
