import os
import argparse
import fnmatch
from pathlib import Path
import sys

# Force UTF-8 encoding for stdout to prevent UnicodeEncodeError on Windows
if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass  # Python < 3.7 doesn't support reconfigure


# ================= CONFIGURATION =================

# 1. BLACKLIST (Items to ALWAYS ignore)
# Files or folders matching these patterns will be skipped entirely.
DEFAULT_BLACKLIST = [
    # Folders
    ".git",
    "__pycache__",
    "node_modules",
    "venv",
    ".env",
    ".idea",
    ".vscode",
    "dist",
    "build",
    "logs",
    "results",
    ".sessions",
    "temp",
    "coverage",
    "site-packages",
    # Files
    ".DS_Store",
    "Thumbs.db",
    "*.pyc",
    "*.pyo",
    "*.log",
    ".gitignore",
    "LICENSE",
    "README.md",  # Optional: comment out if you want to see READMEs
]

# 2. WHITELIST (Items to ALWAYS inlude)
# If this list is populated, ONLY files matching these patterns will be shown.
# NOTE: Directories are still traversed unless they are blacklisted.
DEFAULT_WHITELIST = [
    # Example: "*.py", "*.json", "*.yaml"
    # Leave empty [] to include ALL files that aren't blacklisted.
]


def should_exclude(name, blacklist):
    """Check if name matches any pattern in blacklist."""
    for pattern in blacklist:
        if fnmatch.fnmatch(name, pattern):
            return True
    return False


def should_include(name, whitelist):
    """Check if name matches any pattern in whitelist.
    If whitelist is empty, everything is included.
    """
    if not whitelist:
        return True

    for pattern in whitelist:
        if fnmatch.fnmatch(name, pattern):
            return True
    return False


def get_filtered_children(path, whitelist, blacklist):
    """
    Returns a sorted list of children (names) that should be processed.
    """
    try:
        children = os.listdir(path)
    except PermissionError:
        return []
    except FileNotFoundError:
        return []

    valid_children = []

    for child in children:
        # 1. GLOBAL BLACKLIST CHECK
        if should_exclude(child, blacklist):
            continue

        full_path = os.path.join(path, child)
        is_dir = os.path.isdir(full_path)

        # 2. WHITELIST CHECK (Files only)
        # If it's a file, it must match whitelist (if one exists)
        if not is_dir:
            if not should_include(child, whitelist):
                continue

        valid_children.append(child)

    return sorted(valid_children)


def print_tree(
    directory,
    padding="",
    is_last=True,
    whitelist=None,
    blacklist=None,
    is_root=True,
    stats=None,
):
    if stats is None:
        stats = {"dirs": 0, "files": 0}

    path_obj = Path(directory)
    name = path_obj.name

    if is_root:
        file_path_str = str(path_obj.resolve())
        print(f"\nProject Tree: {file_path_str}")
        print("=" * 60)
        print(name if name else file_path_str)
    else:
        connector = "└── " if is_last else "├── "
        print(f"{padding}{connector}{name}")

    # Check if we should traverse deeper
    if not os.path.isdir(directory):
        stats["files"] += 1
        return

    if not is_root:
        stats["dirs"] += 1

    # Get filtered children to know lines to draw
    children = get_filtered_children(directory, whitelist, blacklist)
    count = len(children)

    # Prepare padding for children
    child_padding = padding + ("    " if is_last else "│   ")
    if is_root:
        child_padding = ""

    for index, child in enumerate(children):
        is_last_child = index == count - 1

        print_tree(
            os.path.join(directory, child),
            padding=child_padding,
            is_last=is_last_child,
            whitelist=whitelist,
            blacklist=blacklist,
            is_root=False,
            stats=stats,
        )

    if is_root:
        print("=" * 60)
        print(f"Summary: {stats['dirs']} directories, {stats['files']} files.")
        print("=" * 60 + "\n")


if __name__ == "__main__":
    # ================= USER CONFIGURATION =================

    # 1. Target Directory (Absolute or Relative Path)
    # Use "." for current directory, or provide full path e.g. "C:/Users/Project"
    TARGET_DIR = "."

    # 2. BLACKLIST (Items to ALWAYS ignore)
    # Merging with DEFAULT_BLACKLIST from above to keep common junk out
    # You can also just define a new list here.
    ACTIVE_BLACKLIST = DEFAULT_BLACKLIST + [
        # Add extra custom excludes here
        # "secret_folder",
        # "*.tmp"
        "logs",
        "private",
    ]

    # 3. WHITELIST (Items to ALWAYS include)
    # Leave empty [] to include ALL files (except blacklisted ones).
    # If populated, ONLY matching files will be shown.
    ACTIVE_WHITELIST = [
        # "*.py",
        # "*.json",
        # "README.md"
    ]

    # ======================================================

    if not os.path.exists(TARGET_DIR):
        print(f"Error: Path '{TARGET_DIR}' does not exist.")
        sys.exit(1)

    # De-duplicate blacklist
    ACTIVE_BLACKLIST = list(set(ACTIVE_BLACKLIST))

    print_tree(TARGET_DIR, whitelist=ACTIVE_WHITELIST, blacklist=ACTIVE_BLACKLIST)
