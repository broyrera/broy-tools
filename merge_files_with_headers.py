import os
import argparse

# ================= CONFIGURATION =================
# Folders to always ignore
IGNORE_FOLDERS = {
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
    "examples",
    "scripts"
}

# Files to always ignore
IGNORE_FILES = {"package-lock.json", "yarn.lock", ".DS_Store", "Thumbs.db"}

# =================================================


def is_ignored(path, root_dir):
    """Check if the path should be ignored based on common patterns."""
    parts = path.split(os.sep)
    for part in parts:
        if part in IGNORE_FOLDERS:
            return True
    return False


def merge_files(directories, extensions, output_file):
    root_dir = os.getcwd()
    files_found = 0

    print(f"Starting merge process...")
    print(f"Output file: {output_file}")
    print(f"Searching in: {directories}")
    print(f"Including extensions: {extensions}")

    try:
        with open(output_file, "w", encoding="utf-8") as outfile:
            # Write global header
            outfile.write("=" * 80 + "\n")
            outfile.write(f"MERGED CODEBASE REPORT\n")
            outfile.write(f"Generated from directories: {', '.join(directories)}\n")
            outfile.write(f"Included extensions: {', '.join(extensions)}\n")
            outfile.write("=" * 80 + "\n\n")

            for dir_name in directories:
                dir_path = os.path.join(root_dir, dir_name)

                if not os.path.exists(dir_path):
                    print(f"Warning: Directory not found: {dir_path}")
                    # Write separate warning in the output file too
                    outfile.write(
                        f"\nWarning: Directory '{dir_name}' was not found/skipped.\n\n"
                    )
                    continue

                for root, dirs, files in os.walk(dir_path):
                    # Modify dirs in-place to skip ignored folders
                    dirs[:] = [d for d in dirs if d not in IGNORE_FOLDERS]

                    for filename in files:
                        if filename in IGNORE_FILES:
                            continue

                        file_ext = os.path.splitext(filename)[1].lower()

                        if file_ext in extensions:
                            full_path = os.path.join(root, filename)
                            rel_path = os.path.relpath(full_path, root_dir)

                            # Skip the output file itself if it's in the way
                            if filename == output_file:
                                continue

                            try:
                                with open(
                                    full_path, "r", encoding="utf-8", errors="ignore"
                                ) as infile:
                                    content = infile.read()

                                    # Write File Header
                                    outfile.write("\n" + "#" * 80 + "\n")
                                    outfile.write(f"### FILE: {rel_path}\n")
                                    outfile.write("#" * 80 + "\n")

                                    outfile.write(content)
                                    outfile.write("\n\n")  # Add spacing between files

                                    print(f"Merged: {rel_path}")
                                    files_found += 1
                            except Exception as e:
                                print(f"Error reading {rel_path}: {e}")
                                outfile.write(
                                    f"\n# Error reading file: {rel_path} ({e})\n\n"
                                )

        print(f"\nSuccess! Merged {files_found} files into '{output_file}'.")

    except PermissionError:
        print(f"Error: Permission denied when writing to {output_file}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    # You can customize these lists here directly or add argparse support

    # 1. Directories to include (relative to where script is run)
    target_dirs = [
        "src",
        "examples",
        # Add more paths here e.g. "tests", "lib"
    ]

    # 2. Whitelisted Extensions
    target_extensions = [
        ".py",
        # ".js",
        # ".css",
        # ".html",
        # ".md",
        # ".json"
    ]

    # 3. Output Filename
    output_filename = "merged_codebase.txt"

    merge_files(target_dirs, target_extensions, output_filename)
