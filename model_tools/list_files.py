from langchain.tools import tool
from config.project_config import repo_root

MAX_ENTRIES = 50


@tool
def list_files(path: str = ".") -> list[str]:
    """
    List all files and subdirectories within the given path which is relative to the root of the repo (for root directory use path= ".").
    Args:
        path(str): The relative path of the directory to list files and subdirectories from ( "." for root directory).

    Returns:
        list[str]: A list of the files and subdirectories of relative path. Directory names end with '/'.

    """

    target_path = (repo_root / path).resolve()
    if not target_path.is_relative_to(repo_root):
        return [f"ERROR! {path} must be inside the project root."]

    if not target_path.is_dir():
        return [f"ERROR! {path} is not a directory."]


    entries: list[str] = []

    for entry in target_path.iterdir():
        entries.append((entry.name + "/") if entry.is_dir() else entry.name)

    result = sorted(entries)


    if len(result) > MAX_ENTRIES:
        return result[:MAX_ENTRIES] + [f"...truncated, {len(result) - MAX_ENTRIES} more entries."]

    return result