# Alison Scorpion Index Search Tool - Seek Scoped File Search

ASISTS is a Linux desktop app for searching files in folders you select. It builds a local index of paths and filenames; optional content indexing adds extracted document text. Searches use the saved index, and **Update index** reconciles additions, changes, and removals. The interface is inspired by Catfish File Search.

## Install and run

This preserved build needs Linux, Python 3.12 with Tk, and `uv`. The launcher uses `uv` to provide `tkinterdnd2`. Install `jdupes` separately if you want duplicate searches.

```bash
./fseek-app
```

To add an application-menu shortcut and command symlinks:

```bash
./install.sh
```

The installer creates `~/bin/fseek-app` and `~/.local/bin/fseek-app` symlinks and writes the desktop entry under `~/.local/share/applications`. It refuses to overwrite an unrelated file or symlink at either command path.

## Use

Open **Settings**, add only the folders you want searched, and build or refresh the index. Search from the main window. **Help** contains the query guide and current changelog; **About**, immediately to its right, explains the app. The results table supports opening files and exporting visible rows. Duplicate queries use the optional `jdupes` command against the selected folders.

The selected folders and settings are stored in `~/.config/fseek-app/config.json`. The saved index is stored in `~/.cache/fseek-app/search.idx`. Those local state files are not included in this repository.

## What is included

The core application is preserved as CPython 3.12 bytecode in `runtime/`. Complete matching source for those modules was not recovered. Readable launch and runtime overlays are `run_from_pyc.py`, `fseek_incremental_runtime.py`, `fseek_update_reset.py`, and `asists_ui.py`. The launcher, installer, desktop template, icon, Help text, and changelog are also included.

The Codex development copy and local audit records are separate from this public package. This repository does not include a license grant.
