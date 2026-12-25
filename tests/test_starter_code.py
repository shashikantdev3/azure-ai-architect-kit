"""The module scripts must work before and after the reader has written the starter functions."""

import importlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import _starter

SOLUTION = "def one():\n    return 1\n\n\ndef two():\n    return 2\n"
STARTER = "def one():\n    raise NotImplementedError\n\n\ndef two():\n    return one() + 10\n"


@pytest.fixture
def module_folder(tmp_path, monkeypatch):
    (tmp_path / "solution.py").write_text(SOLUTION)
    (tmp_path / "demo_starter.py").write_text(STARTER)
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.delenv("STARTER_IMPL", raising=False)
    for name in ("solution", "demo_starter"):
        monkeypatch.delitem(sys.modules, name, raising=False)
    importlib.invalidate_caches()
    yield tmp_path
    for name in ("solution", "demo_starter"):
        sys.modules.pop(name, None)


def test_a_function_that_is_not_written_yet_comes_from_the_reference(module_folder, capsys):
    code = _starter.load_starter(module_folder, "demo_starter")
    assert code.one() == 1
    assert code.two() == 11  # the reader's own function, which calls the borrowed one
    assert "Not written yet in demo_starter.py: one." in capsys.readouterr().out


def test_nothing_is_said_when_everything_is_written(module_folder, capsys):
    (module_folder / "demo_starter.py").write_text("def one():\n    return 5\n")
    assert _starter.load_starter(module_folder, "demo_starter").one() == 5
    assert capsys.readouterr().out == ""
