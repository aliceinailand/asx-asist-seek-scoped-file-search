from __future__ import annotations

from tkinter import ttk
import tkinter as tk
from types import ModuleType


APP_TITLE = "Alison Scorpion Index Search Tool - Seek Scoped File Search"
ABOUT_TEXT = (
    "Alison Scorpion Index Search Tool Seek (ASISTS) searches files in the "
    "folders you choose. It builds a local index of paths and filenames so "
    "repeated searches can use the saved index. When content indexing is "
    "enabled, it can also search extracted document text. Update index "
    "reconciles the saved snapshot with files that were added, changed, or "
    "removed. Folders outside the selected scope are not included.\n\n"
    "Inspired by Catfish File Search."
)


def install(app_module: ModuleType) -> None:
    app_class = app_module.FseekApp
    replacements = {
        "_build_ui": {"fseek": APP_TITLE},
        "_configure_window": {"fseek": APP_TITLE},
        "_set_window_title": {"fseek": APP_TITLE, "fseek: ": f"{APP_TITLE}: "},
        "open_help": {
            "fseek help": f"{APP_TITLE} - Help",
            "HOW TO USE FSEEK": "HOW TO USE ASISTS",
        },
        "open_settings": {
            "fseek settings": f"{APP_TITLE} - Settings",
            "Clear temporary search folders when fseek exits":
                "Clear temporary search folders when ASISTS exits",
        },
        "add_folder": {"Include folder in fseek": "Include folder in ASISTS"},
        "export_results": {
            "Export current fseek results": "Export current ASISTS results",
            "fseek-results.csv": "asists-results.csv",
        },
        "show_context_menu": {
            "Open selected in fseek folder": "Open selected in ASISTS folder",
        },
    }
    for name, values in replacements.items():
        method = getattr(app_class, name)
        method.__code__ = method.__code__.replace(
            co_consts=tuple(values.get(value, value) for value in method.__code__.co_consts)
        )

    original_build_ui = app_class._build_ui

    def build_ui(self) -> None:
        original_build_ui(self)
        help_button = next(
            (
                child
                for child in self.header.winfo_children()
                if isinstance(child, ttk.Button) and child.cget("text") == "Help"
            ),
            None,
        )
        if help_button is None:
            raise RuntimeError("Help button not found in the application header")
        self.about_button = ttk.Button(
            self.header, text="About", width=7, style="Action.TButton", command=self.open_about
        )
        self.about_button.pack(side="right", padx=(8, 0), before=help_button)

    def open_about(self) -> None:
        dialog = tk.Toplevel(self.root)
        dialog.title("About ASISTS")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill="both", expand=True)
        ttk.Label(
            frame,
            text="Alison Scorpion Index Search Tool Seek (ASISTS)",
            font=("Sans", 13, "bold"),
            wraplength=520,
        ).pack(anchor="w", pady=(0, 12))
        ttk.Label(frame, text=ABOUT_TEXT, wraplength=520, justify="left").pack(anchor="w")
        ttk.Button(frame, text="Close", command=dialog.destroy).pack(anchor="e", pady=(18, 0))
        dialog.bind("<Escape>", lambda _event: dialog.destroy())
        dialog.grab_set()

    app_class._build_ui = build_ui
    app_class.open_about = open_about
