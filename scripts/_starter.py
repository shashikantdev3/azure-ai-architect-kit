"""Gives the module scripts your functions from a starter file.

A function that you have not written yet is taken from solution.py, and the script says so.
So every command on a module page works before the coding task, and uses your code after it.
"""

from __future__ import annotations

import importlib
import inspect
import os
import sys
from pathlib import Path
from types import ModuleType

MARK = "raise NotImplementedError"


def load_starter(folder: Path, name: str) -> ModuleType:
    sys.path.insert(0, str(folder))
    reference = importlib.import_module("solution")
    if os.environ.get("STARTER_IMPL") == "solution":
        return reference
    mine = importlib.import_module(name)
    missing = [
        key
        for key, function in inspect.getmembers(mine, inspect.isfunction)
        if function.__module__ == name and MARK in inspect.getsource(function)
    ]
    for key in missing:
        # Set it inside the module, so that your finished functions can call it too.
        setattr(mine, key, getattr(reference, key))
    if missing:
        print(f"Not written yet in {name}.py: {', '.join(missing)}.")
        print("The reference answer is used for them.\n")
    return mine
