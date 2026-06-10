from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk

from wumpus_world.agents.logic_agent import LogicAgent, RiskyLogicAgent
from wumpus_world.agents.manual_agent import ManualAgent
from wumpus_world.agents.random_agent import RandomAgent
from wumpus_world.core.actions import Action
from wumpus_world.core.controller import GameController
from wumpus_world.core.models import Direction, Percept, Position, WorldConfig
from wumpus_world.core.world import WumpusWorld
from wumpus_world.gui.app import WumpusApp
from wumpus_world.gui.board_view import BoardView


class WumpusPlayApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Wumpus World")
        self.geometry("960x860")
        self.minsize(720, 720)
        self.configure(background="#05070b")
        self._configure_style()
        self.controller: GameController | None = None
        self.board: BoardView | None = None
        self.agent_name = "Manual"
        self.running = False
        self.paused = False
        self.reveal_map = False
        self.status = tk.StringVar(value="")
        self.pause_overlay: tk.Frame | None = None
        self._install_key_bindings()
        self._show_start_screen()

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TButton", font=("Segoe UI", 12), padding=(14, 10), background="#243244", foreground="#f8fafc")
        style.map("TButton", background=[("active", "#34516a")])
        style.configure("Accent.TButton", font=("Segoe UI", 12, "bold"), padding=(16, 12), background="#b7791f", foreground="#fff7ed")
        style.map("Accent.TButton", background=[("active", "#d69e2e")])

    def _clear(self) -> None:
        for child in self.winfo_children():
            child.destroy()
        self.pause_overlay = None

    def _show_start_screen(self) -> None:
        self._clear()
        shell = tk.Frame(self, background="#05070b")
        shell.pack(fill="both", expand=True)
        shell.grid_columnconfigure(0, weight=1)
        shell.grid_rowconfigure(0, weight=1)

        panel = tk.Frame(shell, background="#111827", padx=42, pady=34)
        panel.grid(row=0, column=0)
        tk.Label(
            panel,
            text="Wumpus World",
            background="#111827",
            foreground="#fbbf24",
            font=("Segoe UI", 34, "bold"),
        ).pack(anchor="center")
        tk.Label(
            panel,
            text="Choose who enters the cave.",
            background="#111827",
            foreground="#cbd5e1",
            font=("Segoe UI", 13),
        ).pack(anchor="center", pady=(4, 22))

        choices = [
            ("Manual", "Manual"),
            ("Logic safe", "LogicAgent"),
            ("Logic risky", "RiskyLogicAgent"),
            ("Random", "RandomAgent"),
        ]
        for label, name in choices:
            ttk.Button(panel, text=label, style="Accent.TButton", command=lambda n=name: self._start_game(n)).pack(fill="x", pady=5)
        ttk.Button(panel, text="Debug GUI", command=self._open_debug_gui).pack(fill="x", pady=(16, 0))

    def _install_key_bindings(self) -> None:
        self.bind_all("<KeyPress>", self._on_key)

    def _agent_for_name(self, name: str):
        if name == "RandomAgent":
            return RandomAgent()
        if name == "RiskyLogicAgent":
            return RiskyLogicAgent()
        if name == "Manual":
            return ManualAgent()
        return LogicAgent()

    def _start_game(self, agent_name: str) -> None:
        self._clear()
        self.agent_name = agent_name
        self.running = False
        self.paused = False
        self.reveal_map = False
        self.controller = GameController(WumpusWorld(WorldConfig(seed=random.randint(1, 1_000_000))), self._agent_for_name(agent_name))

        root = tk.Frame(self, background="#05070b")
        root.pack(fill="both", expand=True)
        root.grid_rowconfigure(0, weight=1)
        root.grid_columnconfigure(0, weight=1)

        self.board = BoardView(root, show_labels=False)
        self.board.grid(row=0, column=0, sticky="nsew")
        tk.Label(
            root,
            textvariable=self.status,
            background="#05070b",
            foreground="#fef3c7",
            font=("Segoe UI", 12, "bold"),
            pady=8,
        ).grid(row=1, column=0, sticky="ew")

        self.after_idle(self.focus_force)
        self.refresh()
        if agent_name != "Manual":
            self.running = True
            self._bot_tick()

    def _on_key(self, event: tk.Event) -> None:
        key = event.keysym.lower()
        if key == "escape":
            self._toggle_pause()
            return "break"
        if self.controller is None:
            return None
        if self.paused:
            return "break"
        if key == "r":
            self.reset_same_world()
            return "break"
        if key == "n":
            self.new_world()
            return "break"
        if self.agent_name == "Manual":
            self._manual_key(key)
        else:
            self._bot_key(key)
        return "break"

    def _manual_key(self, key: str) -> None:
        moves = {
            "w": Direction.NORTH,
            "up": Direction.NORTH,
            "a": Direction.WEST,
            "left": Direction.WEST,
            "s": Direction.SOUTH,
            "down": Direction.SOUTH,
            "d": Direction.EAST,
            "right": Direction.EAST,
        }
        commands = {
            "g": Action.GRAB,
            "space": Action.SHOOT,
            "f": Action.SHOOT,
            "e": Action.CLIMB,
            "c": Action.CLIMB,
        }
        direction = moves.get(key)
        if direction is not None:
            self._manual_move(direction)
            return
        action = commands.get(key)
        if action is not None:
            self._manual_action(action)

    def _manual_move(self, direction: Direction) -> None:
        if self.controller is None:
            return
        world = self.controller.live_world()
        if world.is_done():
            self.refresh()
            return
        for action in self._turn_actions(world.agent.direction, direction):
            if world.is_done():
                break
            self.controller.step_manual_action(action)
        if not world.is_done():
            self.controller.step_manual_action(Action.FORWARD)
        self.refresh()

    def _turn_actions(self, current: Direction, target: Direction) -> list[Action]:
        if current == target:
            return []
        if current.turn_right() == target:
            return [Action.TURN_RIGHT]
        if current.turn_left() == target:
            return [Action.TURN_LEFT]
        return [Action.TURN_RIGHT, Action.TURN_RIGHT]

    def _bot_key(self, key: str) -> None:
        if key == "space":
            self.running = not self.running
            if self.running:
                self._bot_tick()
            self.refresh()
            return
        if key in {"w", "d", "up", "right"}:
            self.running = False
            self._bot_forward()
        elif key in {"a", "s", "left", "down"}:
            self.running = False
            self._bot_backward()

    def _manual_action(self, action: Action) -> None:
        if self.controller is None:
            return
        if not self.controller.live_world().is_done():
            self.controller.step_manual_action(action)
        self.refresh()

    def _bot_forward(self) -> None:
        if self.controller is None:
            return
        if self.controller.is_viewing_live():
            if not self.controller.live_world().is_done():
                self.controller.step_agent()
        else:
            self.controller.next_move_visual()
        self.refresh()

    def _bot_backward(self) -> None:
        if self.controller is None:
            return
        self.controller.previous_move_visual()
        self.refresh()

    def _bot_tick(self) -> None:
        if self.controller is None or self.agent_name == "Manual" or self.paused or not self.running:
            return
        if self.controller.live_world().is_done():
            self.running = False
            self.refresh()
            return
        self.controller.step_agent()
        self.refresh()
        self.after(500, self._bot_tick)

    def _toggle_pause(self) -> None:
        if self.controller is None:
            return
        if self.paused:
            self._resume()
        else:
            self.paused = True
            self.running = False
            self._show_pause_overlay()
            self.refresh()

    def _show_pause_overlay(self) -> None:
        if self.pause_overlay is not None:
            self.pause_overlay.destroy()
        overlay = tk.Frame(self, background="#05070b")
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.pause_overlay = overlay
        panel = tk.Frame(overlay, background="#0b1017", padx=38, pady=30)
        panel.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(
            panel,
            text="Paused",
            background="#0b1017",
            foreground="#fbbf24",
            font=("Segoe UI", 28, "bold"),
        ).pack(pady=(0, 16))
        hint = "Esc resumes. R replays this cave. N starts a new cave."
        if self.agent_name != "Manual":
            hint = "Map view pauses the bot. Press Resume to continue exploring."
        tk.Label(
            panel,
            text=hint,
            background="#0b1017",
            foreground="#cbd5e1",
            font=("Segoe UI", 10),
        ).pack(pady=(0, 14))
        resume_label = "Resume Bot" if self.agent_name != "Manual" else "Resume"
        ttk.Button(panel, text=resume_label, style="Accent.TButton", command=self._resume).pack(fill="x", pady=5)
        ttk.Button(panel, text="Replay Current Cave", command=self.reset_same_world).pack(fill="x", pady=5)
        ttk.Button(panel, text="New Cave", command=self.new_world).pack(fill="x", pady=5)
        if self.agent_name != "Manual":
            label = "Hide Map" if self.reveal_map else "Show Map"
            ttk.Button(panel, text=label, command=self._toggle_map_reveal).pack(fill="x", pady=(16, 5))
            menu_top_padding = 5
        else:
            menu_top_padding = 16
        ttk.Button(panel, text="Main Menu", command=self._show_start_screen).pack(fill="x", pady=(menu_top_padding, 5))
        ttk.Button(panel, text="Debug GUI", command=self._open_debug_gui).pack(fill="x", pady=5)
        overlay.lift()

    def _toggle_map_reveal(self) -> None:
        if self.agent_name == "Manual":
            return
        self.reveal_map = not self.reveal_map
        self._show_pause_overlay()
        self.refresh()

    def _resume(self) -> None:
        self.paused = False
        if self.pause_overlay is not None:
            self.pause_overlay.destroy()
            self.pause_overlay = None
        if self.agent_name != "Manual":
            self.running = True
            self._bot_tick()
        self.refresh()

    def reset_same_world(self) -> None:
        if self.controller is None:
            return
        self.running = False
        self.controller.reset_same_world()
        self.reveal_map = False
        self.paused = False
        if self.pause_overlay is not None:
            self.pause_overlay.destroy()
            self.pause_overlay = None
        self.refresh()
        if self.agent_name != "Manual":
            self.running = True
            self._bot_tick()

    def new_world(self) -> None:
        if self.controller is None:
            return
        self.running = False
        self.controller.new_world(WorldConfig(seed=random.randint(1, 1_000_000)))
        self.reveal_map = False
        self.paused = False
        if self.pause_overlay is not None:
            self.pause_overlay.destroy()
            self.pause_overlay = None
        self.refresh()
        if self.agent_name != "Manual":
            self.running = True
            self._bot_tick()

    def refresh(self) -> None:
        if self.controller is None or self.board is None:
            return
        record = self.controller.current_display_record()
        if self.controller.is_viewing_live():
            snapshot = record.world_snapshot_after if record else self.controller.live_world().snapshot()
            percept = record.percept_after if record else self.controller.live_world().perceive()
        else:
            snapshot = record.world_snapshot_after if record else self.controller.live_world().snapshot()
            percept = record.percept_after if record else self.controller.live_world().perceive()

        self.board.update_board(
            snapshot,
            percept,
            reveal=self.agent_name != "Manual" and self.reveal_map,
            known_percepts=self._known_percepts(),
        )
        self.status.set(self._status_text(snapshot, percept))

    def _known_percepts(self) -> dict[Position, Percept]:
        if self.controller is None:
            return {}
        known = {}
        for record in self.controller.timeline:
            known[record.world_snapshot_before.agent_position] = record.percept_before
            known[record.world_snapshot_after.agent_position] = record.percept_after
        return known

    def _status_text(self, snapshot, percept) -> str:
        if self.paused:
            return "Paused | Map revealed" if self.reveal_map else "Paused"
        if snapshot.done and snapshot.alive and snapshot.has_gold and snapshot.agent_position == Position(1, 1):
            return "You escaped with the gold."
        if snapshot.done and snapshot.alive:
            return "You escaped empty handed."
        if snapshot.done:
            return "Game over."
        mode = "Manual" if self.agent_name == "Manual" else f"{self.agent_name} bot"
        hints = "WASD/Arrows move, G grab, Space shoot, E/C climb, Esc pause"
        if self.agent_name != "Manual":
            hints = "Bot: W/D/Right/Up forward, A/S/Left/Down backward, Space run/pause, Esc pause"
            if self.reveal_map:
                hints += " | map revealed"
        return f"{mode} | Score {snapshot.score} | {percept} | {hints}"

    def _open_debug_gui(self) -> None:
        self.unbind_all("<KeyPress>")
        self.destroy()
        app = WumpusApp()
        app.mainloop()


def main() -> None:
    app = WumpusPlayApp()
    app.mainloop()
