import subprocess
from dataclasses import dataclass
from typing import Callable


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict[str, str]
    func: Callable


def bc(expression: str) -> str:
    return subprocess.run("bc", input=expression, text=True, capture_output=True, check=True).stdout.strip()


bc_tool = Tool(
    name="bc",
    description="bc UNIX calculator",
    parameters={
        "expression": "Expression to compute",
    },
    func=bc,
)
