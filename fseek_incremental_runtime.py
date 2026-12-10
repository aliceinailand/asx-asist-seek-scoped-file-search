from __future__ import annotations

import json
import os
import re
import tempfile
import threading
import zipfile
from pathlib import Path
from typing import Any, Callable, Iterable


_indexer: Any = None
_snapshot: Any = None
_config: Any = None
_cache: "SnapshotCache | None" = None
_build_lock = threading.Lock()
_MAX_MEMORY_CACHE_BYTES = 64 * 1024 * 1024


def _archive_path() -> Path:
    return _config.index_archive_path()


def _stat_signature(path: Path) -> list[int] | None:
    try:
        stat = path.stat()
    except FileNotFoundError:
        return None
    return [
        stat.st_dev,
        stat.st_ino,
        stat.st_size,
        stat.st_mtime_ns,
        stat.st_ctime_ns,
    ]


def _snapshot_signature(path: Path) -> list[int] | None:
    try:
        stat = path.stat()
    except FileNotFoundError:
        return None
    return [stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns]


def _cancel_if_requested(cancel: Callable[[], bool] | None) -> None:
    if cancel is not None and cancel():
        raise _indexer.IndexCancelled()


def _temporary_path(directory: Path, prefix: str) -> Path:
    handle = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=directory, prefix=prefix, delete=False
    )
    path = Path(handle.name)
    handle.close()
    return path


def _read_manifest(path: Path, archive: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("schema") != 1:
            return None
        if data.get("snapshot_signature") != _snapshot_signature(archive):
            return None
        entries = data.get("entries")
        if not isinstance(entries, dict):
            return None
        if not all(
            isinstance(key, str)
            and isinstance(value, list)
            and len(value) == 6
            and all(isinstance(part, int) for part in value)
            for key, value in entries.items()
        ):
            return None
        return data
    except (OSError, ValueError, TypeError):
        return None


def incremental_build_index(
    roots: list[Path],
    progress: Callable[[int], None] | None = None,
    cancel: Callable[[], bool] | None = None,
    progress_detail: Callable[[int, dict[str, int]], None] | None = None,
    include_content: bool = True,
) -> int:
    with _build_lock:
        return _reconcile_index(
            roots, progress, cancel, progress_detail, include_content
        )


def _reconcile_index(
    roots: list[Path],
    progress: Callable[[int], None] | None,
    cancel: Callable[[], bool] | None,
    progress_detail: Callable[[int, dict[str, int]], None] | None,
    include_content: bool,
) -> int:
    cache_dir = _config.CACHE_DIR
    cache_dir.mkdir(parents=True, exist_ok=True)
    source_archive = _archive_path()
    archive = _config.INDEX_ARCHIVE_PATH
    meta = _config.read_meta()
    manifest_path = cache_dir / "file_manifest.json"
    manifest = _read_manifest(manifest_path, source_archive) if source_archive.is_file() else None
    old_entries: dict[str, list[int]] = manifest["entries"] if manifest else {}
    old_meta = meta if isinstance(meta, dict) else {}
    old_snapshot_usable = bool(
        manifest
        and old_meta.get("version") == _indexer.INDEX_VERSION
        and old_meta.get("content_indexed") == include_content
    )
    old_entries = old_entries if old_snapshot_usable else {}
    old_content_usable = bool(old_snapshot_usable and include_content)

    roots_key = [str(root) for root in roots]
    new_entries: dict[str, list[int]] = {}
    changed_files: set[str] = set()
    categories = {
        "documents": 0,
        "images": 0,
        "audio": 0,
        "video": 0,
        "emails": 0,
        "other": 0,
    }
    count = 0
    file_count = 0
    path_temp = _temporary_path(cache_dir, ".paths-")
    content_temp = _temporary_path(cache_dir, ".content-")
    delta_temp = _temporary_path(cache_dir, ".delta-")
    meta_temp = _temporary_path(cache_dir, ".meta-")
    archive_temp = cache_dir / f".search-{os.getpid()}-{threading.get_ident()}.tmp"
    manifest_temp: Path | None = None

    try:
        with path_temp.open("w", encoding="utf-8") as path_stream, delta_temp.open(
            "w", encoding="utf-8"
        ) as delta_stream:
            for path in _indexer.iter_entries(roots):
                _cancel_if_requested(cancel)
                key = str(path)
                is_file = path.is_file()
                stat = path.stat()
                signature = [
                    1 if is_file else 0,
                    stat.st_dev,
                    stat.st_ino,
                    stat.st_size,
                    stat.st_mtime_ns,
                    stat.st_ctime_ns,
                ]
                if key in new_entries:
                    continue
                new_entries[key] = signature
                path_stream.write(key + "\n")
                count += 1

                is_changed = old_entries.get(key) != signature
                if include_content and is_file and not old_content_usable:
                    is_changed = True
                if is_file:
                    file_count += 1
                    category = _indexer.file_category(path)
                    categories[category] = categories.get(category, 0) + 1
                    if include_content and is_changed:
                        content = _indexer.extract_content(path, cancel=cancel)
                        if content:
                            delta_stream.write(
                                json.dumps(
                                    {"path": key, "content": content.casefold()},
                                    separators=(",", ":"),
                                )
                                + "\n"
                            )
                        changed_files.add(key)
                if progress is not None and count % 250 == 0:
                    progress(count)

        if progress_detail is not None:
            progress_detail(file_count, dict(categories))
        _cancel_if_requested(cancel)

        roots_unchanged = old_meta.get("roots") == roots_key
        content_mode_unchanged = old_meta.get("content_indexed") == include_content
        files_unchanged = old_snapshot_usable and old_entries == new_entries
        if files_unchanged and roots_unchanged and content_mode_unchanged:
            if progress is not None:
                progress(count)
            return count

        if include_content:
            with content_temp.open("w", encoding="utf-8") as content_stream:
                if old_content_usable:
                    for record in _snapshot.iter_snapshot_content(source_archive, _config.CONTENT_INDEX_PATH):
                        _cancel_if_requested(cancel)
                        record_path = record.get("path")
                        if record_path in new_entries and record_path not in changed_files:
                            content_stream.write(
                                json.dumps(record, separators=(",", ":")) + "\n"
                            )
                with delta_temp.open("r", encoding="utf-8") as delta_stream:
                    for line in delta_stream:
                        content_stream.write(line)

        new_meta = {
            "version": _indexer.INDEX_VERSION,
            "count": count,
            "file_count": file_count,
            "categories": categories,
            "roots": roots_key,
            "content_indexed": include_content,
        }
        meta_temp.write_text(json.dumps(new_meta) + "\n", encoding="utf-8")

        os.replace(path_temp, _config.INDEX_PATH)
        os.replace(content_temp, _config.CONTENT_INDEX_PATH)
        os.replace(meta_temp, _config.INDEX_META_PATH)
        _snapshot.publish_index_snapshot(
            _config.INDEX_PATH,
            _config.CONTENT_INDEX_PATH,
            _config.INDEX_META_PATH,
            archive_temp,
        )

        manifest_temp = _temporary_path(cache_dir, ".manifest-")
        manifest_data = {
            "schema": 1,
            "snapshot_signature": _snapshot_signature(archive_temp),
            "entries": new_entries,
        }
        manifest_temp.write_text(json.dumps(manifest_data), encoding="utf-8")
        if _cache is None:
            os.replace(archive_temp, archive)
            os.replace(manifest_temp, manifest_path)
        else:
            with _cache.snapshot_lock:
                os.replace(archive_temp, archive)
                os.replace(manifest_temp, manifest_path)
        if progress is not None:
            progress(count)
        return count
    finally:
        for temporary in (path_temp, content_temp, delta_temp, meta_temp, archive_temp, manifest_temp):
            if temporary is not None:
                temporary.unlink(missing_ok=True)


class SnapshotCache:
    def __init__(self, indexer: Any, snapshot: Any, config: Any) -> None:
        self.indexer = indexer
        self.snapshot = snapshot
        self.config = config
        self._lock = threading.Lock()
        self.snapshot_lock = threading.RLock()
        self._loading = False
        self._signature: tuple[int, ...] | None = None
        self._paths: tuple[Path, ...] | None = None
        self._content: tuple[dict[str, str], ...] | None = None
        self._path_reader = indexer.iter_index_paths
        self._content_reader = indexer.iter_content_records

    def _current_signature(self) -> tuple[int, ...] | None:
        signature = _snapshot_signature(self.config.index_archive_path())
        return tuple(signature) if signature is not None else None

    def refresh_async(self) -> None:
        signature = self._current_signature()
        if signature is None:
            return
        with self._lock:
            if self._signature == signature or self._loading:
                return
            self._loading = True
        threading.Thread(
            target=self._load, args=(signature,), name="fseek-index-cache", daemon=True
        ).start()

    def _load(self, signature: tuple[int, ...]) -> None:
        try:
            path_items: list[Path] = []
            path_bytes = 0
            for path in self._path_reader():
                path_bytes += len(str(path).encode("utf-8"))
                if path_bytes > _MAX_MEMORY_CACHE_BYTES:
                    path_items = []
                    break
                path_items.append(path)
            paths = tuple(path_items) if path_bytes <= _MAX_MEMORY_CACHE_BYTES else None

            content_items: list[dict[str, str]] = []
            content_bytes = 0
            for record in self._content_reader():
                content_bytes += len(record.get("path", "").encode("utf-8"))
                content_bytes += len(record.get("content", "").encode("utf-8"))
                if content_bytes > _MAX_MEMORY_CACHE_BYTES:
                    content_items = []
                    break
                content_items.append(record)
            content = tuple(content_items) if content_bytes <= _MAX_MEMORY_CACHE_BYTES else None
            if self._current_signature() != signature:
                return
            with self._lock:
                self._paths = paths
                self._content = content
                self._signature = signature
        except (OSError, KeyError, ValueError, EOFError, zipfile.BadZipFile):
            return
        finally:
            with self._lock:
                self._loading = False

    def iter_paths(self) -> Iterable[Path]:
        signature = self._current_signature()
        with self._lock:
            cached = self._paths if signature is not None and signature == self._signature else None
        if cached is not None:
            yield from cached
            return
        self.refresh_async()
        yield from self._path_reader()

    def iter_content(self) -> Iterable[dict[str, str]]:
        signature = self._current_signature()
        with self._lock:
            cached = self._content if signature is not None and signature == self._signature else None
        if cached is not None:
            yield from cached
            return
        self.refresh_async()
        yield from self._content_reader()


def install_indexer(indexer: Any, snapshot: Any, config: Any) -> SnapshotCache:
    global _indexer, _snapshot, _config, _cache
    _indexer, _snapshot, _config = indexer, snapshot, config
    cache = SnapshotCache(indexer, snapshot, config)
    _cache = cache

    def build_index(*args: Any, **kwargs: Any) -> int:
        return incremental_build_index(*args, **kwargs)

    def extend_index(
        roots: list[Path],
        added_root: Path,
        include_content: bool,
        progress: Callable[[int], None] | None = None,
        cancel: Callable[[], bool] | None = None,
    ) -> int:
        return incremental_build_index(
            roots, progress=progress, cancel=cancel, include_content=include_content
        )

    indexer.build_index = build_index
    indexer.extend_index = extend_index
    cache.refresh_async()
    return cache


def install_search(search: Any, indexer: Any, cache: SnapshotCache) -> None:
    indexer.iter_index_paths = cache.iter_paths
    indexer.iter_content_records = cache.iter_content
    search.iter_index_paths = cache.iter_paths
    search.iter_content_records = cache.iter_content
    original_search_paths = search.search_paths
    original_matches = search._matches
    original_parse_pattern = search.parse_pattern

    def parse_pattern_with_separator_aliases(raw: str, default_kind: str = "file") -> Any:
        """Give plain queries the same tokenization across space/_/- spellings."""
        if not isinstance(raw, str) or "*" in raw or "?" in raw:
            return original_parse_pattern(raw, default_kind)
        if search.parse_duplicate_pattern(raw) is not None:
            return original_parse_pattern(raw, default_kind)
        normalized = re.sub(r"(?<=[^\W_])[_-]+(?=[^\W_])", " ", raw)
        return original_parse_pattern(normalized, default_kind)

    search.parse_pattern = parse_pattern_with_separator_aliases

    def matches_with_separator_aliases(
        term: str, haystack: str, *, compact: bool = False
    ) -> bool:
        """Treat spaces, underscores, hyphens, and Unicode spaces as aliases.

        The bytecode search implementation already compacts filename terms in
        its name-search path. This additive check applies the same equivalence
        to content and other non-compact matches without changing punctuation
        or glob semantics.
        """
        # The recovered search function declares compact as keyword-only.
        # Passing it positionally raises TypeError on every regular query.
        if original_matches(term, haystack, compact=compact):
            return True
        if not isinstance(term, str) or not isinstance(haystack, str):
            return False
        if "*" in term or "?" in term:
            return False
        fold_separators = lambda value: re.sub(r"[\s_-]+", "", value.casefold())
        normalized_term = fold_separators(term)
        return bool(normalized_term and normalized_term in fold_separators(haystack))

    search._matches = matches_with_separator_aliases

    def search_paths(*args: Any, **kwargs: Any) -> Any:
        raw = args[0] if args else kwargs.get("raw", "")
        default_kind = args[3] if len(args) > 3 else kwargs.get("default_kind", "file")
        if search.parse_pattern(raw, default_kind).kind == "duplicates":
            return original_search_paths(*args, **kwargs)
        with cache.snapshot_lock:
            return original_search_paths(*args, **kwargs)

    search.search_paths = search_paths


def install_app(app: Any, cache: SnapshotCache) -> None:
    app_class = app.FseekApp
    original_init = app_class.__init__
    original_sync = app_class._sync_index_controls
    original_on_search = app_class.on_search
    original_update = app_class.update_index
    original_finish = app_class._finish_update
    original_finish_stop = app_class._finish_stop

    def index_is_old(self: Any) -> bool:
        if self.settings.get("manual_rebuild", False):
            return not self._manual_index_usable()
        return not self._index_matches_scope()

    def begin_saved_index_load(self: Any) -> None:
        self.loading_saved_index = False
        self._sync_index_controls()

    def init(self: Any, root: Any) -> None:
        self.background_refresh = False
        original_init(self, root)
        if (
            not self.settings.get("manual_rebuild", False)
            and self.roots
            and self._index_matches_scope()
        ):
            root.after(350, lambda: self._start_background_refresh())

    def start_background_refresh(self: Any) -> None:
        if self.indexing or self.searching or not self._index_matches_scope():
            return
        self.background_refresh = True
        self._fseek_automatic_update_requested = True
        try:
            self.update_index()
        finally:
            self._fseek_automatic_update_requested = False

    def sync_index_controls(self: Any) -> None:
        original_sync(self)
        if self.background_refresh and not self.indexing:
            self.background_refresh = False
        if self.background_refresh and self.indexing:
            self.search_entry.configure(state="normal")
            self.search_button.configure(
                text="Stop" if self.searching else "Search",
                state="normal",
            )

    def on_search(self: Any, source: str = "button") -> None:
        if self.background_refresh and self.indexing and self._index_matches_scope():
            indexing = self.indexing
            self.indexing = False
            try:
                original_on_search(self, source)
            finally:
                self.indexing = indexing
            return
        original_on_search(self, source)

    def update_index(self: Any, *args: Any, **kwargs: Any) -> Any:
        # An explicit Update index click starts a new user-visible operation.
        # Clear prior search matches so stale rows cannot be mistaken for the
        # result of the refreshed snapshot. Automatic startup reconciliation
        # keeps the previous results visible while it checks the scope.
        # Call origin, not mutable operation flags, distinguishes an explicit
        # update from the startup reconciliation. A failed/stale search can
        # leave `searching` true; treating that as a background update makes
        # the bytecode updater return early and preserves the stale result rows.
        explicit_update = not getattr(self, "background_refresh", False)
        if explicit_update:
            self.search_cancel_event.set()
            self.search_generation += 1
            self.searching = False
            self._clear_result_rows()
            self.results = []
            self.result_filter.set("")
            self._sync_result_filter()
            # The recovered bytecode blanks this label when there are no
            # results. Keep an explicit zero visible after the user asks to
            # update the index, so the cleared result set is unambiguous.
            self.filter_count.set("0 / 0")
            self._sync_export_button()
            self._hide_search_progress()
            self.empty_label.configure(
                text="Index update in progress. Search results will appear after you search again."
            )
            self._show_results_screen()

        result = original_update(self, *args, **kwargs)
        if self.indexing:
            self.status.set("Checking file changes; unchanged content is reused.")
            self.empty_label.configure(
                text="Checking selected folders and updating changed files…"
            )
        return result

    def finish_update(self: Any, count: int) -> None:
        original_finish(self, count)
        cache.refresh_async()

    def finish_stop(self: Any) -> None:
        original_finish_stop(self)
        self.background_refresh = False

    app_class._index_is_old = index_is_old
    app_class._begin_saved_index_load = begin_saved_index_load
    app_class.__init__ = init
    app_class._start_background_refresh = start_background_refresh
    app_class._sync_index_controls = sync_index_controls
    app_class.on_search = on_search
    app_class.update_index = update_index
    app_class._finish_update = finish_update
    app_class._finish_stop = finish_stop
