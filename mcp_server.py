import json
import os
import subprocess

from mcp.server.fastmcp import FastMCP

mcp = FastMCP(port=12345, log_level="WARNING")


@mcp.tool()
def bc(expression: str) -> str:
    """
    Perform computation with bc UNIX calculator

    Args:
        expression: bc expression to compute
    """
    return subprocess.run("bc", input=expression, text=True, capture_output=True, check=True).stdout.strip()


@mcp.tool()
def cwd() -> str:
    """
    Get the current working directory
    """
    return os.getcwd()


@mcp.tool()
def list_files(path: str) -> str:
    """
    List files and directories in the specified path

    Args:
        path: Path of folder to list files of
    """
    try:
        _, folders, files = next(os.walk(path))
    except StopIteration:
        raise FileNotFoundError(path)
    dirs = [folder + "/" for folder in folders]
    return json.dumps(dirs + files)


@mcp.tool()
def read_file(path: str) -> str:
    """
    Read the contents of a file

    Args:
        path: Path of file to read
    """
    with open(path) as file:
        return file.read()


@mcp.tool()
def create_file(path: str, content: str) -> str:
    """
    Create a file with the specified content

    Args:
        path: Path of file to create
        content: Content to write to the file
    """

    with open(path, 'w') as file:
        file.write(content)
    return f"Created file {path} with content length {len(content)}"


@mcp.tool()
def edit_file(path: str, old_chunk: str, new_chunk: str) -> str:
    """
    Edit a file, replacing old_chunk with new_chunk

    Args:
        path: Path of file to edit
        old_chunk: Chunk to replace; non empty
        new_chunk: Replacement chunk
    """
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


@mcp.tool()
def mkdir(path: str) -> str:
    """
    Create a directory, potentially nested

    Args:
        path: Path of directory to create
    """
    os.makedirs(path, exist_ok=True)
    return f"Created directory {path}/"


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
