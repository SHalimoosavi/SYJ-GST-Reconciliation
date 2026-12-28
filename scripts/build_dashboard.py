"""Build a static preview from the current checkout, never a second engine."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import shutil

root = Path(__file__).resolve().parents[1]
dashboard = root / "dashboard"
with ZipFile(dashboard / "engine.zip", "w", ZIP_DEFLATED) as archive:
    for package in ("core", "config", "models", "utils"):
        for path in sorted((root / package).rglob("*.py")):
            archive.write(path, path.relative_to(root))
    archive.write(root / "browser_bridge.py", "browser_bridge.py")
samples = dashboard / "samples"
samples.mkdir(exist_ok=True)
for name in ("supplier_sample.xlsx", "purchase_sample.xlsx"):
    shutil.copyfile(root / "samples" / name, samples / name)
