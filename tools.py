import json
import os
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


def cwd() -> str:
    return os.getcwd()


cwd_tool: Tool = Tool(
    name="cwd",
    description="Get current working directory",
    parameters={},
    func=cwd,
)


def list_files(path: str) -> str:
    try:
        _, folders, files = next(os.walk(path))
    except StopIteration:
        raise FileNotFoundError(path)
    dirs = [folder + "/" for folder in folders]
    return json.dumps(dirs + files)


list_files_tool: Tool = Tool(
    name="list_files",
    description="List files and directories",
    parameters={
        "path": "Path of folder to list files of",
    },
    func=list_files,
)


def read_file(path: str) -> str:
    with open(path) as file:
        return file.read()


read_file_tool = Tool(
    name="read_file",
    description="Read file",
    parameters={
        "path": "Path of file to read",
    },
    func=read_file,
)


def edit_file(path: str, old_chunk: str, new_chunk: str) -> str:
    if not os.path.exists(path) and not old_chunk:
        with open(path, 'w') as f:
            f.write(new_chunk)
    else:
        with open(path, 'r') as file:
            content = file.read()

        if old_chunk not in content:
            raise ValueError(f"old_chunk not found in file {path}")

        content = content.replace(old_chunk, new_chunk)

        with open(path, 'w') as file:
            file.write(content)

    return format_change(path, old_chunk, new_chunk)


def format_change(path: str, old_chunk: str, new_chunk: str) -> str:
    old_lines = old_chunk.splitlines()
    new_lines = new_chunk.splitlines()
    diff_lines = []
    for line in old_lines:
        diff_lines.append(f"\033[91m-{line}\033[0m")
    for line in new_lines:
        diff_lines.append(f"\033[92m+{line}\033[0m")
    return "\n".join([path] + diff_lines)


edit_file_tool = Tool(
    name="edit_file",
    description="Edit file, replacing old_chunk with new_chunk. If file does not exist, create it.",
    parameters={
        "path": "Path of file to edit",
        "old_chunk": "Chunk to replace - must be in file exactly and must only have one match exactly",
        "new_chunk": "Replacement chunk",
    },
    func=edit_file,
)


def mkdir(path: str) -> str:
    os.makedirs(path, exist_ok=True)
    return f"Created directory {path}/"


mkdir_tool = Tool(
    name="mkdir",
    description="Create directory",
    parameters={
        "path": "Path of directory to create, potentially nested",
    },
    func=mkdir,
)
