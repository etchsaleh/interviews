"""Per-part solutions for multi-part problems: how the answer grows and gets refactored.

Each module defines STEPS = {problem_id: [(code, note), ...]} with one entry per part. `code` is
the whole program after that part (passing every test up to it); the last part's code is None,
meaning the problem's final `solution`. `note` says what changed and why, in a sentence or three.
"""
import importlib
import pkgutil

STEPS = {}
for _info in pkgutil.iter_modules(__path__):
    _module = importlib.import_module(f"{__name__}.{_info.name}")
    for _pid, _steps in _module.STEPS.items():
        assert _pid not in STEPS, f"steps for {_pid} defined twice"
        STEPS[_pid] = _steps
