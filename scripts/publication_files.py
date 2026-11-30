"""One file policy for publication copies, standalone checks and fixity manifests."""
import os
from pathlib import Path

EXCLUDED_DIRS = {'.git', '__pycache__', '.venv', 'venv', 'env', '.tox', '.nox',
                 '.pytest_cache', '.mypy_cache', '.ruff_cache', '.idea', '.vscode',
                 '.ipynb_checkpoints', 'node_modules'}


def excluded_name(name):
    return name in EXCLUDED_DIRS or name == '.DS_Store' or name.startswith('._') or name.endswith(('.pyc', '.pyo'))


def ignore_names(directory, names):
    root = Path(directory)
    return [n for n in names if excluded_name(n) or (root / n).is_dir() and (root / n / 'pyvenv.cfg').is_file()]


def release_files(root):
    root = Path(root)
    paths = []
    for directory, dirs, files in os.walk(root, followlinks=False):
        excluded = set(ignore_names(directory, dirs + files))
        dirs[:] = sorted(n for n in dirs if n not in excluded)
        for n in dirs + files:
            if n not in excluded and (Path(directory) / n).is_symlink():
                raise ValueError('Publication copy must not follow symlinks: ' + str(Path(directory) / n))
        paths.extend(Path(directory) / n for n in files if n not in excluded)
    return sorted(paths)
