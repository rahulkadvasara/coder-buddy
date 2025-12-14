import pathlib
import subprocess
from typing import Tuple

from langchain_core.tools import tool, StructuredTool
from pydantic import BaseModel, Field

PROJECT_ROOT = pathlib.Path.cwd() / "generated_project"


def safe_path_for_project(path: str) -> pathlib.Path:
    p = (PROJECT_ROOT / path).resolve()
    if PROJECT_ROOT.resolve() not in p.parents and PROJECT_ROOT.resolve() != p.parent and PROJECT_ROOT.resolve() != p:
        raise ValueError("Attempt to write outside project root")
    return p


@tool
def write_file(path: str, content: str) -> str:
    """Writes content to a file at the specified path within the project root."""
    p = safe_path_for_project(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    return f"WROTE:{p}"


@tool
def read_file(path: str) -> str:
    """Reads content from a file at the specified path within the project root."""
    p = safe_path_for_project(path)
    if not p.exists():
        return ""
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


@tool
def get_current_directory() -> str:
    """Returns the current working directory."""
    return str(PROJECT_ROOT)


@tool
def list_files(directory: str = ".") -> str:
    """Lists all files in the specified directory within the project root."""
    p = safe_path_for_project(directory)
    if not p.is_dir():
        return f"ERROR: {p} is not a directory"
    files = [str(f.relative_to(PROJECT_ROOT)) for f in p.glob("**/*") if f.is_file()]
    return "\n".join(files) if files else "No files found."

@tool
def open_file(path: str) -> str:
    """Opens and reads content from a file at the specified path within the project root. Alias for read_file."""
    return read_file.run(path)

# Input schemas for repo_browser tools
class OpenFileInput(BaseModel):
    path: str = Field(description="Path to the file to read")

class ListFilesInput(BaseModel):
    directory: str = Field(default=".", description="Directory to list files from")

class WriteFileInput(BaseModel):
    path: str = Field(description="Path to the file to write")
    content: str = Field(description="Content to write to the file")

# Helper functions for repo_browser tools
def _repo_browser_open_file(path: str) -> str:
    """Opens and reads content from a file at the specified path within the project root."""
    return read_file.run(path)

def _repo_browser_list_files(directory: str = ".") -> str:
    """Lists all files in the specified directory within the project root."""
    return list_files.run(directory)

def _repo_browser_write_file(path: str, content: str) -> str:
    """Writes content to a file at the specified path within the project root."""
    return write_file.run(path, content)

# Create repo_browser prefixed tools that the LLM expects
repo_browser_open_file = StructuredTool.from_function(
    name="repo_browser.open_file",
    description="Opens and reads content from a file at the specified path within the project root.",
    func=_repo_browser_open_file,
    args_schema=OpenFileInput
)

repo_browser_list_files = StructuredTool.from_function(
    name="repo_browser.list_files", 
    description="Lists all files in the specified directory within the project root.",
    func=_repo_browser_list_files,
    args_schema=ListFilesInput
)

repo_browser_write_file = StructuredTool.from_function(
    name="repo_browser.write_file",
    description="Writes content to a file at the specified path within the project root.",
    func=_repo_browser_write_file,
    args_schema=WriteFileInput
)

@tool
def run_cmd(cmd: str, cwd: str = None, timeout: int = 30) -> Tuple[int, str, str]:
    """Runs a shell command in the specified directory and returns the result."""
    cwd_dir = safe_path_for_project(cwd) if cwd else PROJECT_ROOT
    res = subprocess.run(cmd, shell=True, cwd=str(cwd_dir), capture_output=True, text=True, timeout=timeout)
    return res.returncode, res.stdout, res.stderr


def init_project_root():
    """Initialize project root directory and clean it for new generation"""
    # Remove existing files if any
    if PROJECT_ROOT.exists():
        import shutil
        shutil.rmtree(PROJECT_ROOT)
    
    # Create fresh directory
    PROJECT_ROOT.mkdir(parents=True, exist_ok=True)
    return str(PROJECT_ROOT)
