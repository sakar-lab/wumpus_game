from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk

from wumpus_world.agents.logic_agent import LogicAgent, RiskyLogicAgent
from wumpus_world.agents.manual_agent import ManualAgent
from wumpus_world.agents.random_agent import RandomAgent
from wumpus_world.core.actions import Action
from wumpus_world.core.controller import GameController
from wumpus_world.core.models import Position, WorldConfig
from wumpus_world.core.world import WumpusWorld
from wumpus_world.gui.board_view import BoardView
from wumpus_world.gui.control_panel import ControlPanel
from wumpus_world.gui.reasoning_panel import ReasoningPanel
from wumpus_world.gui.timeline_panel import TimelinePanel


class WumpusApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Wumpus World")
        self.geometry("1280x820")
        self.minsize(1080, 720)
        self.configure(background="#0b1017")
        self._configure_style()
        self.controller: GameController | None = None
        self.running = False
        self.agent_name = "Manual"
        self.controls: ControlPanel | None = None
        self.timeline: TimelinePanel | None = None
        self.reasoning: ReasoningPanel | None = None
        self.board: BoardView | None = None
        self.info = tk.StringVar()
        self.objective_status = tk.StringVar()
        self.mode_status = tk.StringVar()
        self._show_start_screen()

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TButton", font=("Segoe UI", 10), padding=(10, 7), background="#243244", foreground="#f8fafc")
        style.map("TButton", background=[("active", "#34516a")], foreground=[("disabled", "#94a3b8")])
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 9), background="#b7791f", foreground="#fff7ed")
        style.map("Accent.TButton", background=[("active", "#d69e2e")])
        style.configure("TCombobox", font=("Segoe UI", 10), padding=5)
        style.configure("TCheckbutton", background="#172033", foreground="#e2e8f0", font=("Segoe UI", 10))

    def _clear(self) -> None:
        for child in self.winfo_children():
            child.destroy()

    def _show_start_screen(self) -> None:
        self._clear()
        shell = tk.Frame(self, background="#0b1017")
        shell.pack(fill="both", expand=True)
        shell.grid_columnconfigure(0, weight=1)
        shell.grid_rowconfigure(0, weight=1)

        panel = tk.Frame(shell, background="#111827", padx=42, pady=36)
        panel.grid(row=0, column=0, sticky="", padx=30, pady=30)

        tk.Label(
            panel,
            text="Wumpus World",
            background="#111827",
            foreground="#fbbf24",
            font=("Segoe UI", 30, "bold"),
        ).pack(anchor="w")
        tk.Label(
            panel,
            text="Choose who enters the cave.",
            background="#111827",
            foreground="#cbd5e1",
            font=("Segoe UI", 13),
        ).pack(anchor="w", pady=(4, 22))

        objective = (
            "Goal: find the gold, carry it back to [1,1], then CLIMB out to win.\n"
            "GRAB only picks up the gold. You may also CLIMB out without gold if the cave looks too risky."
        )
        tk.Label(
            panel,
            text=objective,
            background="#172033",
            foreground="#e2e8f0",
            justify="left",
            anchor="w",
            font=("Segoe UI", 11),
            padx=16,
            pady=14,
        ).pack(fill="x", pady=(0, 22))

        choices = tk.Frame(panel, background="#111827")
        choices.pack(fill="x")
        ttk.Button(
            choices,
            text="I will play manually",
            style="Accent.TButton",
            command=lambda: self._start_game("Manual"),
        ).grid(row=0, column=0, sticky="ew", padx=(0, 8), pady=4)
        ttk.Button(
            choices,
            text="LogicAgent safe",
            style="Accent.TButton",
            command=lambda: self._start_game("LogicAgent"),
        ).grid(row=0, column=1, sticky="ew", padx=8, pady=4)
        ttk.Button(
            choices,
            text="LogicAgent risky",
            command=lambda: self._start_game("RiskyLogicAgent"),
        ).grid(row=0, column=2, sticky="ew", padx=8, pady=4)
        ttk.Button(
            choices,
            text="RandomAgent bot",
            command=lambda: self._start_game("RandomAgent"),
        ).grid(row=0, column=3, sticky="ew", padx=(8, 0), pady=4)
        for index in range(4):
            choices.grid_columnconfigure(index, weight=1)

    def _agent_for_name(self, name: str):
        if name == "RandomAgent":
            return RandomAgent()
        if name == "RiskyLogicAgent":
            return RiskyLogicAgent()
        if name == "Manual":
            return ManualAgent()
        return LogicAgent()

    def _start_game(self, agent_name: str) -> None:
        self.agent_name = agent_name
        self.controller = GameController(WumpusWorld(WorldConfig(seed=random.randint(1, 1_000_000))), self._agent_for_name(agent_name))
        self.mode_status.set(f"Mode: {agent_name}")
        self._build_game_screen(agent_name)
        self.refresh()
        if agent_name != "Manual":
            self.run_bot()

    def _build_game_screen(self, agent_name: str) -> None:
        self._clear()
        root = tk.Frame(self, background="#0b1017")
        root.pack(fill="both", expand=True, padx=16, pady=14)
        root.grid_columnconfigure(0, weight=1)
        root.grid_columnconfigure(1, weight=0)
        root.grid_rowconfigure(1, weight=1)

        header = tk.Frame(root, background="#0b1017")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        header.grid_columnconfigure(0, weight=1)
        tk.Label(
            header,
            text="Wumpus World",
            background="#0b1017",
            foreground="#fbbf24",
            font=("Segoe UI", 24, "bold"),
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            header,
            textvariable=self.mode_status,
            background="#1e293b",
            foreground="#fde68a",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=6,
        ).grid(row=0, column=1, sticky="e", padx=(8, 0))
        tk.Label(
            header,
            text="Take gold back to [1,1], then CLIMB to win. Retreat without gold is allowed when risk is too high.",
            background="#0b1017",
            foreground="#cbd5e1",
            font=("Segoe UI", 11),
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        left = tk.Frame(root, background="#0b1017")
        left.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        left.grid_rowconfigure(1, weight=1)
        left.grid_columnconfigure(0, weight=1)

        status_bar = tk.Frame(left, background="#0b1017")
        status_bar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        status_bar.grid_columnconfigure(0, weight=1)
        tk.Label(
            status_bar,
            textvariable=self.objective_status,
            background="#172033",
            foreground="#f8fafc",
            anchor="w",
            font=("Segoe UI", 12, "bold"),
            padx=14,
            pady=10,
        ).grid(row=0, column=0, sticky="ew")

        board_shell = tk.LabelFrame(left, text="Cave map", background="#111827", foreground="#fbbf24", padx=10, pady=10)
        board_shell.grid(row=1, column=0, sticky="nsew")
        board_shell.grid_rowconfigure(0, weight=1)
        board_shell.grid_columnconfigure(0, weight=1)
        self.board = BoardView(board_shell)
        self.board.grid(row=0, column=0, sticky="nsew")

        bottom = tk.Frame(left, background="#0b1017")
        bottom.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        bottom.grid_columnconfigure(0, weight=2)
        bottom.grid_columnconfigure(1, weight=1)

        self.controls = ControlPanel(bottom, self._handlers(), agent_name)
        self.controls.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.timeline = TimelinePanel(bottom, self.previous_move, self.next_move, self.return_to_live)
        self.timeline.grid(row=0, column=1, sticky="nsew")

        info_frame = tk.LabelFrame(left, text="Game state", background="#111827", foreground="#fbbf24", padx=10, pady=8)
        info_frame.grid(row=3, column=0, sticky="ew", pady=(10, 0))
        tk.Label(
            info_frame,
            textvariable=self.info,
            justify="left",
            anchor="w",
            background="#111827",
            foreground="#cbd5e1",
            font=("Segoe UI", 10),
        ).pack(fill="x")

        right = tk.Frame(root, background="#0b1017", width=430)
        right.grid(row=1, column=1, sticky="ns")
        right.grid_rowconfigure(0, weight=1)
        self.reasoning = ReasoningPanel(right)
        self.reasoning.grid(row=0, column=0, sticky="nsew")

    def _handlers(self) -> dict:
        handlers = {
            "manual": self.manual_action,
            "reset": self.reset_same_world,
            "new_world": self.new_world,
            "refresh": self.refresh,
        }
        return handlers

    def manual_action(self, action: Action) -> None:
        if self.controller is None:
            return
        self.pause()
        if not self.controller.live_world().is_done():
            self.controller.step_manual_action(action)
        self.refresh()

    def bot_step(self) -> None:
        if self.controller is None:
            return
        if self.controller.agent is not None and not self.controller.live_world().is_done():
            self.controller.step_agent()
        self.refresh()

    def run_bot(self) -> None:
        self.running = True
        self._run_bot_tick()

    def _run_bot_tick(self) -> None:
        if self.controller is None:
            return
        if not self.running:
            return
        if self.controller.live_world().is_done():
            self.running = False
            self.refresh()
            return
        self.bot_step()
        self.after(500, self._run_bot_tick)

    def pause(self) -> None:
        self.running = False

    def reset_same_world(self) -> None:
        if self.controller is None:
            return
        self.pause()
        self.controller.reset_same_world()
        self.refresh()
        if self.agent_name != "Manual":
            self.run_bot()

    def new_world(self) -> None:
        if self.controller is None:
            return
        self.pause()
        self.controller.new_world(WorldConfig(seed=random.randint(1, 1_000_000)))
        self.refresh()
        if self.agent_name != "Manual":
            self.run_bot()

    def previous_move(self) -> None:
        if self.controller is None:
            return
        self.controller.previous_move_visual()
        self.refresh()

    def next_move(self) -> None:
        if self.controller is None:
            return
        self.controller.next_move_visual()
        self.refresh()

    def return_to_live(self) -> None:
        if self.controller is None:
            return
        self.controller.return_to_live()
        self.refresh()

    def refresh(self) -> None:
        if self.controller is None or self.board is None or self.controls is None or self.timeline is None or self.reasoning is None:
            return
        record = self.controller.current_display_record()
        if self.controller.is_viewing_live():
            if record is None:
                snapshot = self.controller.live_world().snapshot()
                percept = self.controller.live_world().perceive()
            else:
                snapshot = record.world_snapshot_after
                percept = record.percept_after
            self.timeline.set_status("Viewing live state")
        else:
            record = self.controller.current_display_record()
            snapshot = record.world_snapshot_after if record else self.controller.live_world().snapshot()
            percept = record.percept_after if record else self.controller.live_world().perceive()
            index = record.index if record else 0
            self.timeline.set_status(f"Viewing move {index} of {len(self.controller.timeline)}")

        self.board.update_board(snapshot, percept, self.controls.reveal_enabled())
        self._update_info(snapshot, percept, record)
        self._update_objective(snapshot)
        kb_debug = ""
        if self.controls.reveal_enabled() and self.controller.agent:
            debug = self.controller.agent.debug_state()
            kb_debug = "\n".join(f"{key}: {value}" for key, value in debug.items())
        self.reasoning.show_record(record, kb_debug)

    def _update_info(self, snapshot, percept, record) -> None:
        last_action = record.action.value if record else "(none)"
        last_reward = record.reward_delta if record else 0
        lines = [
            f"Position: {snapshot.agent_position}",
            f"Direction: {snapshot.agent_direction.value}",
            f"Percept: {percept}",
            f"Score: {snapshot.score}",
            f"Last action: {last_action}",
            f"Last reward: {last_reward}",
            f"Total steps: {len(self.controller.timeline)}",
            f"Has arrow: {snapshot.has_arrow}",
            f"Has gold: {snapshot.has_gold}",
            f"Alive: {snapshot.alive}",
            f"Done: {snapshot.done}",
        ]
        if self.controls.reveal_enabled():
            lines.append(f"Wumpus alive: {snapshot.wumpus_alive}")
        self.info.set("  |  ".join(lines))

    def _update_objective(self, snapshot) -> None:
        if snapshot.done and snapshot.alive and snapshot.has_gold and snapshot.agent_position == Position(1, 1):
            self.objective_status.set("WIN: escaped from [1,1] with the gold.")
        elif snapshot.done and snapshot.alive and not snapshot.has_gold and snapshot.agent_position == Position(1, 1):
            self.objective_status.set("Retreated safely without gold. No win reward, but the agent survived.")
        elif snapshot.done and not snapshot.alive:
            self.objective_status.set("Game over: the agent died. Review the timeline to see what happened.")
        elif snapshot.has_gold:
            self.objective_status.set("Gold secured. Return to [1,1] and use CLIMB to win.")
        else:
            self.objective_status.set("Objective: find gold, bring it back to [1,1], then CLIMB. Retreat if the risk is too high.")


def main() -> None:
    app = WumpusApp()
    app.mainloop()


debug_main = main
