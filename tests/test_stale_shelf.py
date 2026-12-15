"""The dashboard API must load even when the backend still holds another copy's ``shelf``."""
import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_plugin_api_ignores_a_shelf_package_from_another_folder(tmp_path, monkeypatch):
    stale = types.ModuleType("shelf")
    stale.__file__ = str(tmp_path / "hermes-gameshelf" / "shelf" / "__init__.py")
    stale.__path__ = [str(tmp_path / "hermes-gameshelf" / "shelf")]
    saved = {n: m for n, m in sys.modules.items() if n == "shelf" or n.startswith("shelf.")}
    for name in saved:
        monkeypatch.delitem(sys.modules, name)
    monkeypatch.setitem(sys.modules, "shelf", stale)
    try:
        spec = importlib.util.spec_from_file_location("stale_shelf_plugin_api", ROOT / "dashboard" / "plugin_api.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert Path(sys.modules["shelf"].__file__).resolve().is_relative_to(ROOT)
        assert callable(module.data_dir)
    finally:
        for name in [n for n in sys.modules if n == "shelf" or n.startswith("shelf.")]:
            del sys.modules[name]
        sys.modules.update(saved)
