importScripts("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js");
let runtime;
self.onmessage=async()=>{
 try{
  if(!runtime) runtime=await loadPyodide({indexURL:"https://cdn.jsdelivr.net/pyodide/v0.27.7/full/"});
  const result=runtime.runPython(`
import json
supplier = {"INV001": 118, "INV002": 236}
purchase = {"INV001": 118, "INV003": 354}
shared = supplier.keys() & purchase.keys()
json.dumps({
 "matched": sorted(k for k in shared if supplier[k] == purchase[k]),
 "amount_mismatch": sorted(k for k in shared if supplier[k] != purchase[k]),
 "supplier_only": sorted(supplier.keys() - purchase.keys()),
 "purchase_only": sorted(purchase.keys() - supplier.keys())
}, indent=2)
`);
  self.postMessage({result});
 }catch(e){self.postMessage({error:String(e)});}
};
