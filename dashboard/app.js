const el = id => document.getElementById(id);
let worker, report;
const buttons = [el("sample"), el("compare")];
function busy(value) { buttons.forEach(b => b.disabled = value); }
function render(result) {
  const s = result.statistics;
  const metrics = [
    ["Supplier invoices",s.supplier_total],["Purchase invoices",s.purchase_total],
    ["Matched pairs",s.matched_total],["Perfect matches",s.perfect_matches],
    ["Mismatches",s.mismatches],["Supplier only",s.supplier_only],["Purchase only",s.purchase_only],
    ["Pair accuracy (matched pairs only)",s.match_percentage+"%"],
    ["Supplier coverage (unique valid)",s.supplier_match_rate+"%"],
    ["Purchase coverage (unique valid)",s.purchase_match_rate+"%"],
    ["Rejected rows",result.rejected_rows]
  ];
  el("cards").replaceChildren();
  for (const [name,value] of metrics) {
    const card=document.createElement("article"), number=document.createElement("strong");
    card.dataset.metric=name; number.textContent=String(value); card.append(number,document.createTextNode(name)); el("cards").append(card);
  }
  el("rows").replaceChildren();
  for (const row of result.rows) {
    const tr=document.createElement("tr");
    for (const key of ["invoice","gstin","status","details"]) {
      const td=document.createElement("td"); td.textContent=row[key] ?? ""; tr.append(td);
    }
    el("rows").append(tr);
  }
  el("output").hidden=false;
}
function fail(message) {
  el("status").textContent="Failed: "+message; busy(false); report=null; el("download").disabled=true;
}
function start(data, transfer=[]) {
  report=null; el("download").disabled=true; el("output").hidden=true;
  busy(true); el("status").textContent="Loading Python runtime and processing…";
  if (!worker) {
    worker=new Worker("worker.js");
    worker.onmessage=({data})=>{
      if(data.error){fail(data.error);return;}
      report=data.report; render(data.result); el("download").disabled=false;
      el("status").textContent="Completed — engine version "+data.result.version; busy(false);
    };
    worker.onerror=()=>{worker.terminate();worker=null;fail("Worker failed; check network access.");};
  }
  worker.postMessage(data,transfer);
}
el("sample").onclick=()=>start({kind:"sample"});
el("compare").onclick=async()=>{
  const a=el("supplier").files[0], b=el("purchase").files[0];
  if(!a || !b){el("status").textContent="Select both workbooks first.";return;}
  busy(true);
  try {
    const [supplier,purchase]=await Promise.all([a.arrayBuffer(),b.arrayBuffer()]);
    start({kind:"upload",supplier,purchase},[supplier,purchase]);
  } catch(e){fail(String(e));}
};
el("download").onclick=()=>{
  if(!report)return;
  const url=URL.createObjectURL(new Blob([report],{type:"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}));
  const a=document.createElement("a");a.href=url;a.download="Mismatch_Report.xlsx";a.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
};
