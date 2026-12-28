import tomllib
from pathlib import Path


def test_runtime_dependencies_declared():
    data = tomllib.loads((Path(__file__).resolve().parents[1] / "pyproject.toml").read_text())
    deps = data["project"]["dependencies"]
    for name in ("openpyxl", "typer", "python-dateutil", "python-dotenv", "rich"):
        assert any(dep.startswith(name + ">=") for dep in deps)
