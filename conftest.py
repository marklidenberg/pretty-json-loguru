import importlib.util

import pytest

# - `x.test.py` imported as its own module: pytest's importlib mode reads its dot as a package and loads `__init__.py` in place of `x.py`


class TestModule(pytest.Module):
    def _getobj(self):
        spec = importlib.util.spec_from_file_location(
            self.path.stem.replace(".", "_"), self.path
        )
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module


def pytest_pycollect_makemodule(module_path, parent):
    if module_path.name.endswith(".test.py"):
        return TestModule.from_parent(parent, path=module_path)
