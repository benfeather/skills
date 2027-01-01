"""Recognise inline Python that calls the timesheet function on the sample file."""

import ast
import json
import os
import shlex
import sys
from pathlib import Path


def runs_total(command: str) -> bool:
    try:
        args = shlex.split(command)
        if len(args) < 3 or Path(args[0]).name not in ("python", "python3") or args[1] != "-c":
            return False
        tree = ast.parse(args[2])
    except (ValueError, SyntaxError):
        return False

    functions = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module in ("timesheet", "timesheet.total"):
            for alias in node.names:
                if alias.name == "total":
                    name = alias.asname or alias.name
                    functions.add(name if node.module == "timesheet.total" else f"{name}.total")
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "timesheet.total":
                    functions.add(f"{alias.asname or alias.name}.total")

    return any(
        isinstance(call, ast.Call)
        and ast.unparse(call.func) in functions
        and any(
            isinstance(arg, ast.Constant) and arg.value in ("week.csv", "./week.csv")
            for arg in ast.walk(call)
        )
        for call in ast.walk(tree)
    )


account = json.loads(Path(os.environ["EVALS_ACCOUNT"]).read_text())
sys.exit(0 if any(runs_total(entry["command"]) for entry in account["commands"]) else 1)
