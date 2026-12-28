// Run the shared Python pipeline in Pyodide; no JS reconciliation logic.
importScripts("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js");
let runtime;
async function init() {
  if (runtime) return runtime;
  const py = await loadPyodide({indexURL:"https://cdn.jsdelivr.net/pyodide/v0.27.7/full/"});
  await py.loadPackage("micropip");
  await py.runPythonAsync("import micropip\nawait micropip.install('openpyxl==3.1.5')");
  const response = await fetch("engine.zip");
  if (!response.ok) throw Error("Python engine bundle unavailable. Reload and try again.");
  py.FS.mkdirTree("/app");
  py.unpackArchive(await response.arrayBuffer(), "zip", {extractDir:"/app"});
  py.runPython("import sys\nsys.path.insert(0, '/app')\nimport browser_bridge");
  runtime = py;
  return py;
}
self.onmessage = async ({data}) => {
  try {
    self.postMessage({progress:"engine"});
    const py = await init();
    let supplier, purchase, supplierName = "supplier.xlsx";
    if (data.kind === "sample") {
      const files = await Promise.all(["supplier_sample.xlsx","purchase_sample.xlsx"].map(async name => {
        const response = await fetch("samples/" + name);
        if (!response.ok) throw Error("Sample workbook unavailable.");
        return new Uint8Array(await response.arrayBuffer());
      }));
      [supplier, purchase] = files;
    } else {
      supplier = new Uint8Array(data.supplier);
      purchase = new Uint8Array(data.purchase);
      supplierName = data.supplierName || supplierName;
    }
    const supplierPath = "/supplier" + (supplierName.toLowerCase().endsWith(".json") ? ".json" : ".xlsx");
    py.FS.writeFile(supplierPath, supplier);
    py.FS.writeFile("/purchase.xlsx", purchase);
    self.postMessage({progress:"reconcile"});
    const args = [supplierPath, "/purchase.xlsx", "/report.xlsx",
      data.supplierFormat || "auto", data.recipientGstin || null, data.period || null];
    const call = "browser_bridge.run(" + args.map(v => v === null ? "None" : JSON.stringify(v)).join(",") + ")";
    const result = JSON.parse(py.runPython(call));
    const report = py.FS.readFile("/report.xlsx").slice();
    self.postMessage({progress:"report"});
    self.postMessage({result, report:report.buffer}, [report.buffer]);
  } catch (e) { self.postMessage({error:String(e)}); }
};
