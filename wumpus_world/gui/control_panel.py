from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from wumpus_world.core.actions import Action


class ControlPanel(tk.LabelFrame):
    def __init__(self, master, handlers: dict, agent_name: str):
        title = "Manual actions" if agent_name == "Manual" else "Game controls"
        super().__init__(master, text=title, background="#111827", foreground="#fbbf24", padx=10, pady=8)
        self.configure(font=("Segoe UI", 10, "bold"))

        if agent_name == "Manual":
            manual = tk.LabelFrame(self, text="Manual play", background="#172033", foreground="#cbd5e1", padx=6, pady=6)
            manual.pack(fill="x", padx=0, pady=(0, 8))
            buttons = [
                ("Forward", Action.FORWARD),
                ("Turn Left", Action.TURN_LEFT),
                ("Turn Right", Action.TURN_RIGHT),
                ("Grab", Action.GRAB),
                ("Shoot", Action.SHOOT),
                ("Climb", Action.CLIMB),
            ]
            for index, (label, action) in enumerate(buttons):
                ttk.Button(manual, text=label, command=lambda a=action: handlers["manual"](a)).grid(
                    row=index // 3, column=index % 3, sticky="ew", padx=3, pady=3
                )
            for i in range(3):
                manual.grid_columnconfigure(i, weight=1)

        game = tk.LabelFrame(self, text="Game", background="#172033", foreground="#cbd5e1", padx=6, pady=6)
        game.pack(fill="x", padx=0, pady=0)
        ttk.Button(game, text="Reset Same World", command=handlers["reset"]).grid(row=0, column=0, sticky="ew", padx=3, pady=3)
        ttk.Button(game, text="New World", command=handlers["new_world"]).grid(row=0, column=1, sticky="ew", padx=3, pady=3)
        self.reveal_world = tk.BooleanVar(value=False)
        ttk.Checkbutton(game, text="Reveal World", variable=self.reveal_world, command=handlers["refresh"]).grid(row=0, column=2, sticky="w", padx=3)
        for i in range(3):
            game.grid_columnconfigure(i, weight=1)

    def reveal_enabled(self) -> bool:
        return self.reveal_world.get()
