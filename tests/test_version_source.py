import tomllib
from pathlib import Path


def test_package_version_is_dynamic():
    from config.constants import VERSION
    project = tomllib.loads(Path("pyproject.toml").read_text())
    assert VERSION
    assert "version" in project["project"]["dynamic"]
    assert "version" not in project["project"]
    assert project["tool"]["setuptools"]["dynamic"]["version"]["attr"] == "config.constants.VERSION"
