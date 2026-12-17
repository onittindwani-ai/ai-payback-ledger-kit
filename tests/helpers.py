import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))


def path(*parts):
    return os.path.join(ROOT, *parts)


def text_files():
    """Every text file in the kit that we check for dashes and private strings."""
    exts = (".md", ".txt", ".csv", ".py", ".yml", ".gitignore")
    found = []
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        for name in files:
            if name.endswith(exts) or name in ("LICENSE", ".gitignore"):
                found.append(os.path.join(folder, name))
    return found
