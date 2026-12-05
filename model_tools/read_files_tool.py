from langchain.tools import tool
from config.project_config import repo_root
from fnmatch import fnmatch
from pathlib import Path
import subprocess

# Constants for reading file
MAX_LINES = 200
MAX_CHARACTERS = 20000

# If any part of the path is included this list, it's forbidden.
BLOCKED_PARTS = {".git", ".ssh", ".aws"}

# If file name obey any of these patterns, it's forbidden.
BLOCKED_NAME_PATTERNS =[
    ".env", ".env.*",
    "id_rsa", "id_ed25519",
    "*.pem", "*.key", "*.p12", "*.pfx",
    ".npmrc", ".pypirc", ".netrc",
    "credentials*.json", "*.tfstate", "*.tfvars",
]

# A utilize funciton that checks whether the path is blocked or not specified previously.
def is_blocked_name(target: Path) -> bool:

    rel_parts = target.relative_to(repo_root).parts

    if any(part.lower() in BLOCKED_PARTS for part in rel_parts):
        return True

    name = target.name.lower()

    return any(fnmatch(name, pattern) for pattern in BLOCKED_NAME_PATTERNS)


# A utilize funciton that checks the relative path whether is in .gitignore file or not.
# If the relative path is in .gitignore, we don't want to read that file by the agent.
def is_ignored(rel_path: str) -> bool:
    try:
        result = subprocess.run(
            ["git", "check-ignore", "-q", "--no-index", "--", rel_path],
            cwd = repo_root, capture_output = True,
        )
    except FileNotFoundError:
        return True # Git is not found. Stay safe area and ignore reading file.

    # if the path is ignored, returncode will be 0
    # if it's not ignored, returncode will be 1
    # if a fatal error will encounter, it will 128 (also true for ignoring the relative file for reading)
    return result.returncode != 1

# A utilize funciton to help checking the file's readability according to the rules.
def check_readablity(path: str) -> str | None:
    """If the path is not forbidden to read returns error message, otherwise returns None."""

    target_path = (repo_root/path).resolve()
    if not target_path.is_relative_to(repo_root):
        return f"ERROR! {path} is outside of repo root!"
    if not target_path.is_file():
        return f"ERROR! {path} is not a file!"
    if is_blocked_name(target_path):
        return f"ERROR! {path} is not allowed to read blocked files!"
    if is_ignored(target_path.relative_to(repo_root).as_posix()):
        return f"ERROR! {path} is forbidden to read ignored files!"

    return None

@tool
def read_files(path: str, start_line: int = 1, end_line: int | None = None) -> str:
    """
    Read a text file and return its content as a string (with line numbers).

    Args:
        path (str): File path to read which is relative to the repo root.
        start_line (int): First line to start reading, defaults to 1.
        end_line (int | None): Last line to read (inclusive). If omitted, reads up to a line limit; if the file is
        longer, the output tells which start_line to use to continue the file.

    Returns:
        str: "line_number: text" per line, or a message starting with "ERROR!" on failure.
    """
    is_error = check_readablity(path)

    if is_error:
        return is_error

    target_path = (repo_root/path).resolve()

    try:
        text = target_path.read_text(encoding="utf-8")

    except UnicodeDecodeError:
        return f"ERROR! {path} is not a text file!"

    except PermissionError:
        return f"ERROR! Permission denied for {path}!"


    lines = text.splitlines()
    total_len = len(lines)

    if total_len == 0:
        return f"{path} is empty."
    if start_line < 1 or start_line > total_len:
        return f"ERROR! start_line must be between 1 and {total_len}."
    if (end_line is not None) and (end_line < start_line):
        return "ERROR! end_line must be greater than or equal to start_line."


    end = min(end_line, total_len) if end_line is not None else total_len
    end = min(end, start_line + MAX_LINES - 1)

    chunk = lines[start_line - 1 : end]
    numbered = "\n".join(f"{i}: {line}" for i, line in enumerate(chunk, start=start_line))

    if len(numbered) > MAX_CHARACTERS:

        cut = numbered.rfind("\n", 0, MAX_CHARACTERS) # The last end of line ("\n") in the character limit

        if cut == -1:
            return f"ERROR! Line {start_line} is too long to display!"

        numbered = numbered[:cut]
        end = start_line + numbered.count("\n") # The last line completely can be read before the character limit

    if end < total_len:

        numbered += f"\n...truncated, showing lines {start_line} - {end} of {total_len}. Use {end + 1} to continue reading."

    return numbered