// The worker runs the checkout's Python engine. No reconciliation rules live here.
importScripts("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js");
let runtime;
async function init() {
  if (runtime) return runtime;
  const py = await loadPyodide({indexURL:"https://cdn.jsdelivr.net/pyodide/v0.27.7/full/"});
  await py.loadPackage("micropip");
  await py.runPythonAsync("import micropip\nawait micropip.install('openpyxl==3.1.5')");
  const response = await fetch("engine.zip");
  if (!response.ok) throw Error("Engine bundle unavailable; build the dashboard first.");
  py.FS.mkdirTree("/app");
  py.unpackArchive(await response.arrayBuffer(), "zip", {extractDir:"/app"});
  py.runPython("import sys\nsys.path.insert(0, '/app')\nimport browser_bridge");
  runtime = py;
  return py;
}
self.onmessage = async ({data}) => {
  try {
    const py = await init();
    let supplier, purchase;
    if (data.kind === "sample") {
      const files = await Promise.all(["supplier_sample.xlsx","purchase_sample.xlsx"].map(async name => {
        const response = await fetch("samples/" + name);
        if (!response.ok) throw Error("Sample workbook unavailable");
        return new Uint8Array(await response.arrayBuffer());
      }));
      [supplier, purchase] = files;
    } else {
      supplier = new Uint8Array(data.supplier);
      purchase = new Uint8Array(data.purchase);
    }
    py.FS.writeFile("/supplier.xlsx", supplier);
    py.FS.writeFile("/purchase.xlsx", purchase);
    const result = JSON.parse(py.runPython("browser_bridge.run('/supplier.xlsx', '/purchase.xlsx', '/report.xlsx')"));
    const report = py.FS.readFile("/report.xlsx").slice();
    self.postMessage({result, report:report.buffer}, [report.buffer]);
  } catch (e) { self.postMessage({error:String(e)}); }
};
