"""Repair Update index routing after a failed FSeek search."""

from __future__ import annotations

from types import ModuleType
from typing import Any


def install_update_reset(app: ModuleType) -> None:
    """Route stale operation flags to a fresh update, not Stop update."""
    app_class = app.FseekApp
    original_init = app_class.__init__
    original_update = app_class.update_index
    original_update_button = app_class.on_update_button
    original_finish = app_class._finish_update
    original_finish_stop = app_class._finish_stop
    original_finish_search_error = app_class._finish_search_error

    def reset_visible_results(self: Any) -> None:
        self._clear_result_rows()
        self.results = []
        self.result_filter.set("")
        self._sync_result_filter()
        self.filter_count.set("0 / 0")
        self._sync_export_button()
        self._hide_search_progress()

    def reset_scope_file_count(self: Any) -> None:
        """Reset the selected-scope file count for an explicit index update."""
        cancel_event = getattr(self, "_scope_count_cancel_event", None)
        if cancel_event is not None:
            cancel_event.set()
        if hasattr(self, "_scope_count_generation"):
            self._scope_count_generation += 1
        self.scope_counts = {}
        self.scope_total = 0
        self.scope_count.set("Files in scope: 0")
        self._refresh_scope()

    def init(self: Any, root: Any) -> None:
        self._fseek_index_update_active = False
        self._fseek_explicit_update_pending = False
        self._fseek_explicit_update_requested = False
        self._fseek_search_failed = False
        self._fseek_hold_scope_zero = False
        original_init(self, root)

    def update_index(self: Any, *args: Any, **kwargs: Any) -> Any:
        # The recovered desktop UI wires the button directly to this method;
        # on_update_button() is not on that path. Use the visible action label
        # to recognize a manual click even when a failed search left the
        # background-refresh flag stale. Automatic refreshes are invoked while
        # the button says "Stop update" and retain their existing counts.
        try:
            update_button_text = self.update_button.cget("text")
        except Exception:
            update_button_text = ""

        # The recovered bytecode refuses to start while `indexing` is true.
        # A failed search can leave that flag stale, so trust the explicit
        # lifecycle marker maintained by this wrapper instead.
        if self.indexing and not self._fseek_index_update_active:
            self.indexing = False
        # The recovered UI binds the button directly to this method, so labels
        # such as "Stop count" can arrive here without passing through
        # on_update_button(). Treat any update/count label as a manual request
        # when no update is actually active. The scheduled-refresh marker is
        # authoritative for automatic startup work; background_refresh alone
        # may be stale after a failed search.
        automatic_update_active = bool(
            getattr(self, "_fseek_automatic_update_requested", False)
            or getattr(self, "_fseek_index_update_active", False)
        )
        visible_update_action = update_button_text in {
            "Update index",
            "Stop update",
            "Stop count",
        }
        explicit_update = bool(
            getattr(self, "_fseek_explicit_update_requested", False)
            or (visible_update_action and not automatic_update_active)
            or (not getattr(self, "background_refresh", False) and not automatic_update_active)
        )
        if explicit_update:
            # The visible button ultimately reaches this method. Cancel the
            # saved-index warm-up as well as the stale search; otherwise the
            # recovered updater sees loading_saved_index=True and returns
            # before starting the requested refresh.
            if getattr(self, "loading_saved_index", False):
                cancel_saved_load = getattr(self, "_cancel_saved_index_load", None)
                if callable(cancel_saved_load):
                    cancel_saved_load()
                else:
                    cancel_event = getattr(self, "saved_index_load_cancel_event", None)
                    if cancel_event is not None:
                        cancel_event.set()
                    if hasattr(self, "saved_index_load_generation"):
                        self.saved_index_load_generation += 1
                    self.loading_saved_index = False

            search_cancel_event = getattr(self, "search_cancel_event", None)
            if search_cancel_event is not None:
                search_cancel_event.set()
            self.search_generation = getattr(self, "search_generation", 0) + 1
            self.searching = False
            self.background_refresh = False
            self._fseek_explicit_update_pending = True
            # If this click is recovering from a failed search, keep the
            # selected-scope counter at zero after the update finishes. A
            # completion-time recount would immediately undo the reset.
            self._fseek_hold_scope_zero = bool(
                getattr(self, "_fseek_search_failed", False)
            )
            self._fseek_search_failed = False
            reset_visible_results(self)
            reset_scope_file_count(self)
        try:
            result = original_update(self, *args, **kwargs)
        except Exception:
            self._fseek_explicit_update_pending = False
            self._fseek_index_update_active = False
            if not self._fseek_hold_scope_zero:
                self.root.after_idle(self._start_scope_count)
            self._fseek_hold_scope_zero = False
            raise
        if self.indexing:
            self._fseek_index_update_active = True
        elif explicit_update:
            # If the updater declined to start, do not carry this reset into
            # a later unrelated search or automatic refresh.
            self._fseek_explicit_update_pending = False
            if not self._fseek_hold_scope_zero:
                self.root.after_idle(self._start_scope_count)
            self._fseek_hold_scope_zero = False
        return result

    def on_update_button(self: Any) -> Any:
        button_text = self.update_button.cget("text")

        # The recovered app uses "Stop count" while a saved-index load is
        # active. After a failed operation, that label or loading flag can be
        # stale; the original callback would cancel and return without starting
        # the requested refresh. Preserve stop behavior only while the saved
        # index worker still has a live cancellation event.
        saved_load_cancel = getattr(self, "saved_index_load_cancel_event", None)
        saved_load_active = (
            getattr(self, "loading_saved_index", False)
            and (saved_load_cancel is None or not saved_load_cancel.is_set())
        )
        if button_text == "Stop count" and saved_load_active:
            return original_update_button(self)

        if (
            button_text == "Stop update"
            and getattr(self, "_fseek_index_update_active", False)
        ):
            return original_update_button(self)

        if button_text not in {"Update index", "Stop update", "Stop count"}:
            return original_update_button(self)

        # The visible manual action is authoritative even if a failed operation
        # left background_refresh=True. Mark the call and clear that stale mode
        # before entering update_index, where the reset and cancellation live.
        self._fseek_explicit_update_requested = True
        self.background_refresh = False
        try:
            return self.update_index()
        finally:
            self._fseek_explicit_update_requested = False

    def finish_update(self: Any, count: int) -> None:
        original_finish(self, count)
        self._fseek_index_update_active = False
        if self._fseek_explicit_update_pending:
            reset_visible_results(self)
            self._fseek_explicit_update_pending = False
            if not self._fseek_hold_scope_zero:
                self.root.after_idle(self._start_scope_count)
            self._fseek_hold_scope_zero = False

    def finish_stop(self: Any) -> None:
        original_finish_stop(self)
        self._fseek_index_update_active = False
        if self._fseek_explicit_update_pending:
            reset_visible_results(self)
            self._fseek_explicit_update_pending = False
            if not self._fseek_hold_scope_zero:
                self.root.after_idle(self._start_scope_count)
            self._fseek_hold_scope_zero = False

    def finish_search_error(
        self: Any, generation: int, *args: Any, **kwargs: Any
    ) -> Any:
        # The recovered handler updates the error message but retains the
        # previous query's rows. Clear them only when this is still the active
        # generation; a cancelled search must not erase results from a newer
        # search.
        # The recovered callback may clear `searching` before it is invoked.
        # The generation is the reliable stale-callback guard: a canceled or
        # superseded search has an older generation and must not arm recovery.
        is_current_failure = generation == getattr(self, "search_generation", None)
        result = original_finish_search_error(self, generation, *args, **kwargs)
        if is_current_failure:
            self._fseek_search_failed = True
            reset_visible_results(self)
        return result

    app_class.__init__ = init
    app_class.update_index = update_index
    app_class.on_update_button = on_update_button
    app_class._finish_update = finish_update
    app_class._finish_stop = finish_stop
    app_class._finish_search_error = finish_search_error
