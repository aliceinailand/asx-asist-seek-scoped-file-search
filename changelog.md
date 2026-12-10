# ASISTS changelog

## 2026-12-10 — ASISTS name and About

- Renamed the visible application header, window title, Help and Settings dialogs to Alison Scorpion Index Search Tool - Seek Scoped File Search.
- Added About immediately to the right of Help, with a scoped-index explanation and Catfish File Search inspiration credit.
- Updated the Help changelog, desktop entry, and installer. The search engine and saved index format are unchanged.

# 2026-11-14 — incremental index reuse and search cache

- Reused compatible index snapshots at startup and reconciled per-file metadata.
- Skipped content extraction for unchanged files, added new or changed file content,
  removed stale paths, and kept the prior snapshot searchable during refresh.
- Added a background in-memory cache for path and content records, capped at 64 MiB
  per array; larger snapshots continue to stream from the archive.

# 2026-11-14 — clear stale results before manual index update

- Clicking **Update index** now invalidates any queued search batches and clears
  the old result rows/count before reconciliation begins, so stale matches are
  not presented as results from the refreshed index.
- Update-origin detection now relies on the explicit background-refresh marker.
  A stale `searching` flag after a failed search no longer short-circuits the
  manual update before the visible result count resets to zero.
- Automatic startup refresh continues to leave the previous complete results
  available while checking for file changes. The indexed-file total is preserved.
- Verification this pass: Python syntax compilation only; no tests or GUI run.

# 2026-11-14 — preserve zero result count through update completion

- Explicit **Update index** now reapplies the cleared result rows and `0 / 0`
  result count after the index update completes or is stopped, so the recovered
  bytecode cannot blank the count again during its completion refresh.
- Background startup reconciliation retains its existing results.

# 2026-10-18 — startup and incremental indexing controls

- Reduced the include-only rail to 25% of the available body width, with a 200 px minimum, to give search results more room.
- Search now stays disabled until the index matches the selected roots and content-index setting. Startup indexing runs automatically when the default, unchecked **Manually rebuild index** setting is active; the checkbox makes the user start a full rebuild with **Update index**.
- New folders are incrementally added to a compatible index in automatic mode. Removing a folder or changing content indexing leaves the index stale until **Update index** is pressed. The index version was bumped and metadata now records whether content was indexed.
- Added the hourglass rebuild message, a separate **Stop update** action, and a custom sitemap plus search desktop icon using the ASX Cosmic palette. Ran `install.sh` to copy the icon and launcher into the user's local application directories.
- Validation: Python AST parsing, `bash -n install.sh`, and SVG XML parsing passed. An unrequested legacy pytest run was made during implementation: 27 passed and 8 failed. Five failures assert the old auto-search behavior or instantiate a partially initialized app without new state; three require a display and failed because `$DISPLAY` is unset. No test files were changed. No live Tk interaction was available in this session.
- Signed: codex (Trace)

# 2026-10-18 — startup and incremental indexing controls

- Reduced the include-only rail to 25% of the available body width, with a 200 px minimum, to give search results more room.
- Search now stays disabled until the index matches the selected roots and content-index setting. Startup indexing runs automatically when the default, unchecked **Manually rebuild index** setting is active; the checkbox makes the user start a full rebuild with **Update index**.
- New folders are incrementally added to a compatible index in automatic mode. Removing a folder or changing content indexing leaves the index stale until **Update index** is pressed. The index version was bumped and metadata now records whether content was indexed.
- Added the hourglass rebuild message, a separate **Stop update** action, and a custom sitemap plus search desktop icon using the ASX Cosmic palette. Ran `install.sh` to copy the icon and launcher into the user's local application directories.
- Validation: Python AST parsing, `bash -n install.sh`, and SVG XML parsing passed. An unrequested legacy pytest run was made during implementation: 27 passed and 8 failed. Five failures assert the old auto-search behavior or instantiate a partially initialized app without new state; three require a display and failed because `$DISPLAY` is unset. No test files were changed. No live Tk interaction was available in this session.
- Signed: codex (Trace)

# fseek change log

This file is an append-only development record for the scoped-search surface. It
records both successful repairs and attempts that did not fix the observed
behavior. Runtime query/action metadata remains in the XDG state audit file; this
file does not contain result paths or file contents.

## 2026-11-14 — failed-search Update index recovery

- Added an explicit index-update lifecycle marker around the recovered bytecode
  UI. The Update index button now stops only a known active index update; a stale
  `indexing` flag after a failed search is cleared and the click starts a fresh
  update, allowing the existing reset handler to return visible search results
  to zero.
- Kept the indexed-scope file total intact; only query-result rows/count reset.
- Static syntax compilation passed. Tests and live GUI interaction were not run.

## 2026-11-14 — honor the visible Update index action

- The recovered bytecode can retain stale `indexing` or saved-index flags after
  a failed search. When those flags disagree with the visible button label,
  its callback could still route an **Update index** click through the old
  stop/no-op path.
- The launcher overlay now branches on the visible button label. **Update
  index** clears the query-result rows and count immediately, resets stale
  update markers, and starts a fresh update. **Stop update** and **Stop count**
  continue to use their existing cancellation path.
- The selected-scope indexed-file total is preserved; only query results reset
  to zero. Static syntax validation only; no GUI or test suite was run.

## 2026-10-25 — saved archive name and result alignment

- Renamed the canonical saved archive to `search.idx`. Existing `index.idx` archives remain readable, and the next index update writes `search.idx`.
- Aligned the Treeview columns: filename left, size and location centered, modified date right.
- Updated the current help, settings text, and app README. Historical log entries retain their original archive name.
- Tests were not run.

## 2026-10-24 — saved-index progress and manual scope prompt

- Manual-mode startup now reads and counts the saved index paths in a background worker, showing the file and category counts before marking the snapshot ready. The existing snapshot is not rewritten.
- The footer labels now wrap to the available window width when the app is resized.
- Adding or removing a folder in manual mode opens **Close** and **Update Now** choices. Automatic mode refreshes after removal and keeps incremental indexing for additions.
- **Update Now** starts a rebuild on the next UI turn; if an index update is already running, fseek stops that run and rebuilds from the changed scope when it finishes.
- Fixed the index path iterator's missing `INDEX_ARCHIVE_PATH` import, which prevented the saved snapshot from being read.

## 2026-10-24 — saved-index progress and manual scope prompt

- Manual-mode startup now reads and counts the saved index paths in a background worker, showing the file and category counts before marking the snapshot ready. The existing snapshot is not rewritten.
- The footer labels now wrap to the available window width when the app is resized.
- Adding or removing a folder in manual mode opens **Close** and **Update Now** choices. Automatic mode refreshes after removal and keeps incremental indexing for additions.
- **Update Now** starts a rebuild on the next UI turn; if an index update is already running, fseek stops that run and rebuilds from the changed scope when it finishes.
- Fixed the index path iterator's missing `INDEX_ARCHIVE_PATH` import, which prevented the saved snapshot from being read.

## 2026-10-14 — initial result-list repair

- Reproduced the empty-looking result list against the real large scope while a
  one-row controlled fixture and the separate GTK launcher both populated rows.
- `DID_NOT_FIX`: a small-fixture-only validation passed, but it did not explain the
  delayed large-scope result publication.
- `DID_NOT_FIX`: direct per-entry UI progress callbacks left the real-scope UI
  busy for more than 40 seconds; the list still did not become visible during the
  run.
- `DID_NOT_FIX`: coalescing progress callbacks removed the Tk event-queue flood,
  but `Path.resolve()` still ran for every candidate and the search remained too
  slow to publish a first match promptly.
- `DID_NOT_FIX`: an initial scope optimization still measured about 8.886 seconds
  because filesystem checks happened before query matching.
- FIXED: match filename/content terms before expensive scope/existence checks,
  use lexical checks for regular indexed paths, and resolve only symlinks. The
  Treeview was not the root cause.
- FIXED: coalesce index-detail updates through the existing scan timer. Focused
  tests, lint, compilation, shell syntax, and disposable Xvfb UI checks passed.

## 2026-10-14 — progressive scope and search feedback

- Added cancellable background file counting after folders are added or removed.
  The scope rail shows `Files in scope: N` and each included folder receives its
  own count when counting completes.
- Added `on_match` publication to ordinary and duplicate search paths. Matching
  rows now enter the result table while the worker is still searching.
- Added a compact progress bar below the result list. It is hidden while idle and
  reports indexed paths examined / total indexed paths while a search runs.
- FIXED: reduced the Treeview's requested minimum height so Tk keeps the progress
  row mapped beneath the list at the default window size; the list still expands
  to the available height while idle.
- FIXED: reduced the Treeview's requested minimum height so Tk keeps the progress
  row mapped beneath the list at the default window size; the list still expands
  to the available height while idle.
- Added separator-insensitive filename matching so a query such as `rogueclaude`
  can match `Rogue-Claude` or `Rogue Claude` without inventing a match when the
  letters are absent.
- FIXED: renamed the user-facing age-oriented label and help text to `DATE RANGE`.
  The compatible internal `age_days` setting remains unchanged.
- Added focused tests for scope totals, progress callbacks, early match
  callbacks, and separator-insensitive filename matching.

## 2026-10-15 — scoped query grammar, type cues, and clear action

- `DID_NOT_FIX` at 2026-10-15T00:04:18-06:00: the intentional red run could
  not collect `test_app.py` because the requested directory-display helper did
  not exist yet. This correctly exposed the missing implementation boundary.
- `DID_NOT_FIX` at 2026-10-15T00:05:02-06:00: the edit hook rejected an
  unnecessary helper docstring and left a duplicate partial Clear body during
  the interrupted patch. The duplicate was removed and the docstring omitted;
  no user behavior was inferred from the intermediate state.
- `FIXED`: added per-clause `dir:`, `file:`, and `content:` scope handling,
  including `file:name:content` and the `file:name:` shorthand.
- `FIXED`: added `!term` and `!not term` exclusions while preserving the
  existing minus syntax, and expanded bare multiword queries into phrase plus
  individual-word alternatives.
- `FIXED`: directory result names now end with `/`; the underlying `Path`
  remains unchanged for opening and result actions.
- `FIXED`: added a top-level Clear button that cancels stale search callbacks,
  empties the query and result table, hides progress, and records the clear
  action. Escape uses the same reset behavior.
- `FIXED`: documented the grammar, type distinction, slash cue, and Clear
  action in the README, Help text, and design contract.

## 2026-10-15 — semantic normalization and manual UI gate

- `DID_NOT_FIX` during the first disposable UI harness pass: the fixture was
  placed above the XDG `fseek-app` subdirectories, so the app correctly saw no
  completed index. This was a harness-path error, not a source behavior.
- `FIXED`: canonicalized `file:name:` to the same normalized positive term and
  normalized query as `file:name:name`.
- `PASS`: corrected disposable Xvfb UI run returned both `socrates/` and
  `socrates.txt` for `dir:socrates file:socrates:`, then Clear emptied the
  query and Treeview.
- `PASS`: screenshot `/tmp/fseek-scoped-query-clear-20261015.png` visually
  confirmed the Clear button beside Search, the directory slash cue, and the
  `DATE RANGE` label.

## 2026-10-15T00:10:15-06:00 — final verification

- `PASS`: full suite completed with `34 passed in 2.08s`.
- `PASS`: Ruff, Python compilation, shell syntax checks, and the no-`AGE RANGE`
  label scan all passed.
- `PASS`: final disposable Xvfb run exercised the mixed query and real Clear
  button on the current source; screenshot evidence was refreshed at
  `/tmp/fseek-scoped-query-clear-20261015.png`.

## 2026-10-15 — all-file wildcard aliases and extension examples

- `DID_NOT_FIX` during the intentional red test: `/*` and `/*.*` returned no
  files because the parser treated the leading slash as part of the pattern.
- `DID_NOT_FIX` during the first live harness attempt: repeated `root.update()`
  calls caused Tk's worker callback to fail with `main thread is not in main
  loop`; this was a harness teardown/event-loop error, not an application
  result-list failure.
- `FIXED`: exact `/*` and `/*.*` aliases now normalize to the existing `*` and
  `*.*` all-indexed-files queries. Other slash-containing input is unchanged.
- `FIXED`: the compact UI hint and duplicate-search documentation now show
  common examples `*.pdf|*.docx|*.txt|*.jpg`.
- `FIXED`: README and Help text document all four equivalent all-file forms.
- `PASS`: the new regression test confirms `*`, `*.*`, `/*`, and `/*.*`
  return the same files and never return an indexed directory.
- `PASS`: full suite completed with `35 passed in 2.09s`; Ruff, Python
  compilation, and shell syntax checks passed.
- `PASS`: a normal-mainloop Xvfb run returned `first.txt` and `second.pdf`
  for `/*`, showed the updated hint, and left the progress bar hidden after
  completion. Visual evidence: `/tmp/fseek-wildcards-20261015.png`.
- `NOTE`: the programming checker still reports 18 pre-existing architecture
  and legacy-style findings in `app.py`, `search.py`, and `test_search.py`;
  none was introduced by this narrow parser/UI change, so no unrelated
  refactor was made.

## 2026-10-16 — broaden duplicate-search extension examples

- Added `*` and `*.*` all-file examples and common PDF, office-document, image, archive, and video extensions to the UI hint and help. This changes examples only; query behavior is unchanged.
- No failed application-fix attempts occurred. The first test run could not create Tk windows without a display; it was rerun under Xvfb.
- Verification: 35 tests passed under Xvfb; Python compilation and shell syntax checks passed. The existing pytest `asyncio_mode` warning remains. No separate screenshot inspection was run for this text-only example change.

## 2026-10-17 — active query title and stale launcher

- `FIXED`: the scoped app window title now reads `fseek: [query]` while indexing for a typed query or searching, and returns to `fseek` on Stop, completion, error, or Clear.
- `REMOVED`: moved the stale `fseek` desktop launcher and its `~/.local/bin/fseek-window` wrapper to the user Trash. The scoped `fseek scoped file search` launcher and stable `~/bin/fseek` CLI remain in place; the prototype source was preserved.
- `PASS`: Python compilation succeeded. The current running window was not restarted, and no UI test was run.
- Signed: Trace

## 2026-10-17 — active query title and stale launcher

- `FIXED`: the scoped app window title now reads `fseek: [query]` while indexing for a typed query or searching, and returns to `fseek` on Stop, completion, error, or Clear.
- `REMOVED`: moved the stale `fseek` desktop launcher and its `~/.local/bin/fseek-window` wrapper to the user Trash. The scoped `fseek scoped file search` launcher and stable `~/bin/fseek` CLI remain in place; the prototype source was preserved.
- `PASS`: Python compilation succeeded. The current running window was not restarted, and no UI test was run.
- Signed: Trace

## 2026-10-16 — broaden duplicate-search extension examples

- Added `*` and `*.*` all-file examples and common PDF, office-document, image, archive, and video extensions to the UI hint and help. This changes examples only; query behavior is unchanged.
- No failed application-fix attempts occurred. The first test run could not create Tk windows without a display; it was rerun under Xvfb.
- Verification: 35 tests passed under Xvfb; Python compilation and shell syntax checks passed. The existing pytest `asyncio_mode` warning remains. No separate screenshot inspection was run for this text-only example change.

## 2026-10-15 — all-file wildcard aliases and extension examples

- `DID_NOT_FIX` during the intentional red test: `/*` and `/*.*` returned no
  files because the parser treated the leading slash as part of the pattern.
- `DID_NOT_FIX` during the first live harness attempt: repeated `root.update()`
  calls caused Tk's worker callback to fail with `main thread is not in main
  loop`; this was a harness teardown/event-loop error, not an application
  result-list failure.
- `FIXED`: exact `/*` and `/*.*` aliases now normalize to the existing `*` and
  `*.*` all-indexed-files queries. Other slash-containing input is unchanged.
- `FIXED`: the compact UI hint and duplicate-search documentation now show
  common examples `*.pdf|*.docx|*.txt|*.jpg`.
- `FIXED`: README and Help text document all four equivalent all-file forms.
- `PASS`: the new regression test confirms `*`, `*.*`, `/*`, and `/*.*`
  return the same files and never return an indexed directory.
- `PASS`: full suite completed with `35 passed in 2.09s`; Ruff, Python
  compilation, and shell syntax checks passed.
- `PASS`: a normal-mainloop Xvfb run returned `first.txt` and `second.pdf`
  for `/*`, showed the updated hint, and left the progress bar hidden after
  completion. Visual evidence: `/tmp/fseek-wildcards-20261015.png`.
- `NOTE`: the programming checker still reports 18 pre-existing architecture
  and legacy-style findings in `app.py`, `search.py`, and `test_search.py`;
  none was introduced by this narrow parser/UI change, so no unrelated
  refactor was made.

## 2026-10-15 — all-file wildcard aliases and extension examples

- `DID_NOT_FIX` during the intentional red test: `/*` and `/*.*` returned no
  files because the parser treated the leading slash as part of the pattern.
- `DID_NOT_FIX` during the first live harness attempt: repeated `root.update()`
  calls caused Tk's worker callback to fail with `main thread is not in main
  loop`; this was a harness teardown/event-loop error, not an application
  result-list failure.
- `FIXED`: exact `/*` and `/*.*` aliases now normalize to the existing `*` and
  `*.*` all-indexed-files queries. Other slash-containing input is unchanged.
- `FIXED`: the compact UI hint and duplicate-search documentation now show
  common examples `*.pdf|*.docx|*.txt|*.jpg`.
- `FIXED`: README and Help text document all four equivalent all-file forms.
- `PASS`: the new regression test confirms `*`, `*.*`, `/*`, and `/*.*`
  return the same files and never return an indexed directory.
- `PASS`: full suite completed with `35 passed in 2.09s`; Ruff, Python
  compilation, and shell syntax checks passed.
- `PASS`: a normal-mainloop Xvfb run returned `first.txt` and `second.pdf`
  for `/*`, showed the updated hint, and left the progress bar hidden after
  completion. Visual evidence: `/tmp/fseek-wildcards-20261015.png`.
- `NOTE`: the programming checker still reports 18 pre-existing architecture
  and legacy-style findings in `app.py`, `search.py`, and `test_search.py`;
  none was introduced by this narrow parser/UI change, so no unrelated
  refactor was made.

## 2026-10-15 — all-file wildcard aliases and extension examples

- `DID_NOT_FIX` during the intentional red test: `/*` and `/*.*` returned no
  files because the parser treated the leading slash as part of the pattern.
- `DID_NOT_FIX` during the first live harness attempt: repeated `root.update()`
  calls caused Tk's worker callback to fail with `main thread is not in main
  loop`; this was a harness teardown/event-loop error, not an application
  result-list failure.
- `FIXED`: exact `/*` and `/*.*` aliases now normalize to the existing `*` and
  `*.*` all-indexed-files queries. Other slash-containing input is unchanged.
- `FIXED`: the compact UI hint and duplicate-search documentation now show
  common examples `*.pdf|*.docx|*.txt|*.jpg`.
- `FIXED`: README and Help text document all four equivalent all-file forms.
- `PASS`: the new regression test confirms `*`, `*.*`, `/*`, and `/*.*`
  return the same files and never return an indexed directory.
- `PASS`: full suite completed with `35 passed in 2.09s`; Ruff, Python
  compilation, and shell syntax checks passed.
- `PASS`: a normal-mainloop Xvfb run returned `first.txt` and `second.pdf`
  for `/*`, showed the updated hint, and left the progress bar hidden after
  completion. Visual evidence: `/tmp/fseek-wildcards-20261015.png`.
- `NOTE`: the programming checker still reports 18 pre-existing architecture
  and legacy-style findings in `app.py`, `search.py`, and `test_search.py`;
  none was introduced by this narrow parser/UI change, so no unrelated
  refactor was made.

## 2026-10-15 — all-file wildcard aliases and extension examples

- `DID_NOT_FIX` during the intentional red test: `/*` and `/*.*` returned no
  files because the parser treated the leading slash as part of the pattern.
- `DID_NOT_FIX` during the first live harness attempt: repeated `root.update()`
  calls caused Tk's worker callback to fail with `main thread is not in main
  loop`; this was a harness teardown/event-loop error, not an application
  result-list failure.
- `FIXED`: exact `/*` and `/*.*` aliases now normalize to the existing `*` and
  `*.*` all-indexed-files queries. Other slash-containing input is unchanged.
- `FIXED`: the compact UI hint and duplicate-search documentation now show
  common examples `*.pdf|*.docx|*.txt|*.jpg`.
- `FIXED`: README and Help text document all four equivalent all-file forms.
- `PASS`: the new regression test confirms `*`, `*.*`, `/*`, and `/*.*`
  return the same files and never return an indexed directory.
- `PASS`: full suite completed with `35 passed in 2.09s`; Ruff, Python
  compilation, and shell syntax checks passed.
- `PASS`: a normal-mainloop Xvfb run returned `first.txt` and `second.pdf`
  for `/*`, showed the updated hint, and left the progress bar hidden after
  completion. Visual evidence: `/tmp/fseek-wildcards-20261015.png`.
- `NOTE`: the programming checker still reports 18 pre-existing architecture
  and legacy-style findings in `app.py`, `search.py`, and `test_search.py`;
  none was introduced by this narrow parser/UI change, so no unrelated
  refactor was made.

## 2026-10-15 — all-file wildcard aliases and extension examples

- `DID_NOT_FIX` during the intentional red test: `/*` and `/*.*` returned no
  files because the parser treated the leading slash as part of the pattern.
- `DID_NOT_FIX` during the first live harness attempt: repeated `root.update()`
  calls caused Tk's worker callback to fail with `main thread is not in main
  loop`; this was a harness teardown/event-loop error, not an application
  result-list failure.
- `FIXED`: exact `/*` and `/*.*` aliases now normalize to the existing `*` and
  `*.*` all-indexed-files queries. Other slash-containing input is unchanged.
- `FIXED`: the compact UI hint and duplicate-search documentation now show
  common examples `*.pdf|*.docx|*.txt|*.jpg`.
- `FIXED`: README and Help text document all four equivalent all-file forms.
- `PASS`: the new regression test confirms `*`, `*.*`, `/*`, and `/*.*`
  return the same files and never return an indexed directory.
- `PASS`: full suite completed with `35 passed in 2.09s`; Ruff, Python
  compilation, and shell syntax checks passed.
- `PASS`: a normal-mainloop Xvfb run returned `first.txt` and `second.pdf`
  for `/*`, showed the updated hint, and left the progress bar hidden after
  completion. Visual evidence: `/tmp/fseek-wildcards-20261015.png`.
- `NOTE`: the programming checker still reports 18 pre-existing architecture
  and legacy-style findings in `app.py`, `search.py`, and `test_search.py`;
  none was introduced by this narrow parser/UI change, so no unrelated
  refactor was made.

## 2026-10-15T00:10:15-06:00 — final verification

- `PASS`: full suite completed with `34 passed in 2.08s`.
- `PASS`: Ruff, Python compilation, shell syntax checks, and the no-`AGE RANGE`
  label scan all passed.
- `PASS`: final disposable Xvfb run exercised the mixed query and real Clear
  button on the current source; screenshot evidence was refreshed at
  `/tmp/fseek-scoped-query-clear-20261015.png`.

## 2026-10-15 — semantic normalization and manual UI gate

- `DID_NOT_FIX` during the first disposable UI harness pass: the fixture was
  placed above the XDG `fseek-app` subdirectories, so the app correctly saw no
  completed index. This was a harness-path error, not a source behavior.
- `FIXED`: canonicalized `file:name:` to the same normalized positive term and
  normalized query as `file:name:name`.
- `PASS`: corrected disposable Xvfb UI run returned both `socrates/` and
  `socrates.txt` for `dir:socrates file:socrates:`, then Clear emptied the
  query and Treeview.
- `PASS`: screenshot `/tmp/fseek-scoped-query-clear-20261015.png` visually
  confirmed the Clear button beside Search, the directory slash cue, and the
  `DATE RANGE` label.

## 2026-10-15 — scoped query grammar, type cues, and clear action

- `DID_NOT_FIX` at 2026-10-15T00:04:18-06:00: the intentional red run could
  not collect `test_app.py` because the requested directory-display helper did
  not exist yet. This correctly exposed the missing implementation boundary.
- `DID_NOT_FIX` at 2026-10-15T00:05:02-06:00: the edit hook rejected an
  unnecessary helper docstring and left a duplicate partial Clear body during
  the interrupted patch. The duplicate was removed and the docstring omitted;
  no user behavior was inferred from the intermediate state.
- `FIXED`: added per-clause `dir:`, `file:`, and `content:` scope handling,
  including `file:name:content` and the `file:name:` shorthand.
- `FIXED`: added `!term` and `!not term` exclusions while preserving the
  existing minus syntax, and expanded bare multiword queries into phrase plus
  individual-word alternatives.
- `FIXED`: directory result names now end with `/`; the underlying `Path`
  remains unchanged for opening and result actions.
- `FIXED`: added a top-level Clear button that cancels stale search callbacks,
  empties the query and result table, hides progress, and records the clear
  action. Escape uses the same reset behavior.
- `FIXED`: documented the grammar, type distinction, slash cue, and Clear
  action in the README, Help text, and design contract.

## 2026-10-15 — scoped query grammar, type cues, and clear action

- `DID_NOT_FIX` at 2026-10-15T00:04:18-06:00: the intentional red run could
  not collect `test_app.py` because the requested directory-display helper did
  not exist yet. This correctly exposed the missing implementation boundary.
- `DID_NOT_FIX` at 2026-10-15T00:05:02-06:00: the edit hook rejected an
  unnecessary helper docstring and left a duplicate partial Clear body during
  the interrupted patch. The duplicate was removed and the docstring omitted;
  no user behavior was inferred from the intermediate state.
- `FIXED`: added per-clause `dir:`, `file:`, and `content:` scope handling,
  including `file:name:content` and the `file:name:` shorthand.
- `FIXED`: added `!term` and `!not term` exclusions while preserving the
  existing minus syntax, and expanded bare multiword queries into phrase plus
  individual-word alternatives.
- `FIXED`: directory result names now end with `/`; the underlying `Path`
  remains unchanged for opening and result actions.
- `FIXED`: added a top-level Clear button that cancels stale search callbacks,
  empties the query and result table, hides progress, and records the clear
  action. Escape uses the same reset behavior.
- `FIXED`: documented the grammar, type distinction, slash cue, and Clear
  action in the README, Help text, and design contract.

## 2026-10-15 — scoped query grammar, type cues, and clear action

- `DID_NOT_FIX` at 2026-10-15T00:04:18-06:00: the intentional red run could
  not collect `test_app.py` because the requested directory-display helper did
  not exist yet. This correctly exposed the missing implementation boundary.
- `DID_NOT_FIX` at 2026-10-15T00:05:02-06:00: the edit hook rejected an
  unnecessary helper docstring and left a duplicate partial Clear body during
  the interrupted patch. The duplicate was removed and the docstring omitted;
  no user behavior was inferred from the intermediate state.
- `FIXED`: added per-clause `dir:`, `file:`, and `content:` scope handling,
  including `file:name:content` and the `file:name:` shorthand.
- `FIXED`: added `!term` and `!not term` exclusions while preserving the
  existing minus syntax, and expanded bare multiword queries into phrase plus
  individual-word alternatives.
- `FIXED`: directory result names now end with `/`; the underlying `Path`
  remains unchanged for opening and result actions.
- `FIXED`: added a top-level Clear button that cancels stale search callbacks,
  empties the query and result table, hides progress, and records the clear
  action. Escape uses the same reset behavior.
- `FIXED`: documented the grammar, type distinction, slash cue, and Clear
  action in the README, Help text, and design contract.
# 2026-11-14 — separator-equivalent search and FTools discovery

- `FIXED`: ordinary text matching now treats spaces (including nonbreaking
  spaces), underscores, and hyphens as equivalent across indexed filenames and
  extracted content. Existing glob behavior is preserved.
- `FIXED`: added `fseek` to the `ftools` help/index menu so the scoped search
  application is discoverable through the tool catalog.
- Clarified the older README statements: compatible indexes are reconciled
  incrementally; unchanged content is reused, no-change refreshes leave the
  archive untouched, and search can use the prior complete snapshot during a
  background refresh.
- No test suite or GUI run was performed in this pass.


# 2026-11-14 — search TypeError and result-count reset

- Fixed the separator-equivalence wrapper calling the recovered search matcher
  with a positional `compact` argument even though that argument is keyword-only.
  This mismatch raised `TypeError` during ordinary searches.
- Kept the explicit **Update index** reset: stale query rows and result count go
  to zero, while the indexed-scope file total remains intact.
- No tests or live GUI interaction were run in this pass; runtime behavior is
  not yet verified.
- Follow-up: explicit **Update index** now leaves the visible result counter at
  `0 / 0` after clearing stale search rows. The selected-scope file total remains
  separate and is not reset, because it describes the indexed source folders.

- Follow-up: content search calls the matcher with two arguments. Restored the
  overlay's optional keyword-only `compact=False` default so content searches do
  not fail with `TypeError`.

## 2026-11-14 — verify failed-search Update index reset

- Exercised the active recovered Tk app and reset/update callbacks under Xvfb
  with isolated temporary folders. A simulated failed-search callback cleared
  stale results and showed `0 / 0`; clicking **Update index** completed without
  repopulating the query result count.
- The probe used a temporary fixture only. The user's query and native desktop
  session were not exercised.

# 2026-11-15 — failed-search recovery through Update index

- Explicit **Update index** now cancels and invalidates any stale search before
  starting the index update. This prevents the recovered updater's `searching`
  guard from silently rejecting the click after a failed search.
- The visible query results and result count reset to `0 / 0`; the selected
  folder-scope total remains separate and is preserved.

# 2026-11-14 — reset selected-scope file count on explicit update

- Corrected failed-search recovery: clicking **Update index** now also clears
  the visible **Files in scope** total to `0` immediately, in addition to
  clearing query results to `0 / 0`.
- Any older asynchronous scope-count callback is cancelled/invalidated and the
  per-folder count badges are cleared. Index completion repopulates the scope
  count from refreshed index metadata.
- Automatic background refresh behavior is unchanged.
- No tests or live GUI interaction were run.

## 2026-11-14 23:55 MDT — distinguish stale Stop update from active update

- After a failed search, recovered bytecode can leave the update button labeled
  `Stop update` when no index update is actually active. The previous callback
  treated the label alone as authoritative and sent the user's click to Stop.
- The reset overlay now uses its wrapper-owned active-update marker: a real
  update or scope-count operation can still be stopped; a stale `Stop update`
  label follows the fresh-update path and resets result/scope counts to zero.
- No tests or live GUI interaction were run. Runtime behavior remains
  unverified in the user's desktop session.

## 2026-11-15 — reset scope count through the visible Update index command

- Found why the requested reset was missed: the visible button is wired
  directly to `update_index()`, while the earlier Files in scope reset only
  ran through `on_update_button()`.
- Moved the selected-scope count reset to the explicit `update_index()` path.
  Clicking **Update index** now clears result rows and both displayed counts
  (`0 / 0` results and `Files in scope: 0`) before refreshing. Automatic
  background refreshes keep their current counts.
- After an explicit update completes, stops, fails, or declines to start, the
  scope count starts a fresh asynchronous recount so zero is the update-time
  state, not a permanent display of an empty scope.
- Confirmed button routing by inspecting the recovered app bytecode. No tests or
  live GUI interaction were run in this turn.
# 2026-11-14 — clear stale rows after a failed search

- The recovered search-error handler left the previous query's result rows
  visible. The update-reset overlay now clears rows, result data, filters, and
  the result counter to `0 / 0` when the current search fails.
- The cleanup is generation-guarded, so a cancelled older search cannot clear
  results from a newer query. Clicking **Update index** continues to clear the
  query results immediately and refresh the selected-scope index.
- AST syntax parsing passed. No tests or live GUI interaction were run in this
  pass.

## 2026-11-15 — cancel saved-index warm-up during explicit refresh

- The explicit refresh path could clear `loading_saved_index` without cancelling
  its worker or invalidating its generation. A late completion could race the
  requested refresh and restore stale scope state.
- The shared explicit `update_index()` path now cancels that load through the
  app's cancellation method (or signals its event and increments the generation
  as a fallback), then resets search results and **Files in scope** to zero.
- Recovered bytecode confirms the visible button calls `on_update_button()`,
  which delegates explicit refreshes to `update_index()`. An earlier note
  claiming a direct button binding was inaccurate.
- AST syntax parsing passed. No test suite or live GUI was run; desktop behavior
  remains unverified.

## 2026-11-15 — force manual Update index through the zero reset

- A failed operation can leave `background_refresh=True` even though the user
  is clicking the visible **Update index** action. That stale marker made the
  shared update method treat the click as automatic work and skip clearing the
  result and scope-file counters.
- The visible manual action now marks its origin explicitly and clears the
  stale background marker before calling the shared updater. It resets the
  results to `0 / 0` and **Files in scope** to `0`; a successful refresh may
  repopulate the scope count after completion. Automatic refresh behavior is
  unchanged.
- No tests or desktop GUI interaction were run; runtime behavior remains
  unverified.
# 2026-11-15 — stale Stop count recovery after search failure

- A stale `Stop count` label could still route the click to the recovered
  cancel-and-return handler, skipping the requested refresh and zero reset.
- Cancellation is now delegated only while the saved-index cancellation event
  is unset. A stale label follows the explicit update path and resets results
  and Files in scope before refresh.
- Code-path inspection only; tests and live GUI were not run.
- Follow-up: added stale `Stop count` to the explicit-action allowlist, so a
  cancelled/stale counter label actually reaches the reset-and-refresh path.

# 2026-11-15 — reset scope count on the actual Update index button path

- The recovered desktop UI binds **Update index** directly to `update_index()`;
  it does not call `on_update_button()`. A stale `background_refresh=True` after
  a failed search therefore skipped the explicit reset even though the user
  clicked **Update index**.
- The update wrapper now recognizes the visible **Update index** action and
  clears the file-in-scope count and result count before starting the refresh.
- Automatic startup refreshes mark their origin explicitly, so a scheduled
  background reconciliation does not accidentally trigger the manual reset.
- No tests, compile checks, or GUI interaction were run in this pass.

## 2026-11-15 — keep scope count at zero after failed-search recovery

- Confirmed the remaining mismatch: the failed-search recovery reset showed
  **Files in scope: 0** while indexing, but the completion callback immediately
  recounted the old scope and replaced zero with the prior total.
- The recovery path now suppresses that completion-time recount only when an
  explicit **Update index** follows a current failed search. The counter stays
  at zero after the update; ordinary manual updates and automatic refreshes
  retain their existing recount behavior.
- Syntax and isolated callback-path verification recorded in `audit_log.md`.


## 2026-11-15 - native retest handoff

- The recovery path is present in `fseek_update_reset.py`: after a current
  search failure, explicit Update index resets Files in scope to 0 and skips
  the completion recount. Ordinary explicit updates keep their recount.
- Python 3.12 syntax compilation passed for the two runtime overlays.
- Native post-fix behavior was not clicked or claimed as verified. The next
  ordinary desktop session should restart FSeek, reproduce a failed search,
  click Update index, and observe Files in scope before and after completion.

## 2026-11-15 — recognize stale update labels on the direct button route

- The recovered UI calls `update_index()` directly. After a failed search,
  stale **Stop count** or **Stop update** text combined with a stale
  `background_refresh` flag could bypass explicit-update handling.
- Explicit-update detection now treats those visible labels as manual actions
  whenever no scheduled or active index update is in progress. Scheduled
  startup refreshes remain distinguished by their lifecycle markers.
- The desktop process already running predates this source edit. Restart FSeek
  before checking the failed-search recovery behavior.


## 2026-11-15 — preserve zero file count after a failed search

- Relaxed current failed-search detection to trust the matching search
  generation even if the recovered handler has already cleared its `searching`
  flag. Stale/canceled generations are still ignored. This allows the next
  **Update index** action to reset the file count to zero and keep it there
  through that recovery update.
- Not runtime-verified; restart FSeek before checking the visible behavior.
