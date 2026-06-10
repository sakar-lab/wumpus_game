from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class TimelinePanel(tk.LabelFrame):
    def __init__(self, master, on_previous, on_next, on_live):
        super().__init__(master, text="Visual timeline", background="#111827", foreground="#fbbf24", padx=10, pady=8)
        self.configure(font=("Segoe UI", 10, "bold"))
        self.status = tk.StringVar(value="Viewing live state")
        ttk.Button(self, text="Previous Move", command=on_previous).grid(row=0, column=0, sticky="ew", padx=3, pady=3)
        ttk.Button(self, text="Next Move", command=on_next).grid(row=0, column=1, sticky="ew", padx=3, pady=3)
        ttk.Button(self, text="Return to Live", command=on_live).grid(row=0, column=2, sticky="ew", padx=3, pady=3)
        tk.Label(
            self,
            textvariable=self.status,
            anchor="w",
            background="#111827",
            foreground="#cbd5e1",
            font=("Segoe UI", 9),
        ).grid(row=1, column=0, columnspan=3, sticky="ew", padx=3, pady=(3, 0))
        for i in range(3):
            self.grid_columnconfigure(i, weight=1)

    def set_status(self, text: str) -> None:
        self.status.set(text)
