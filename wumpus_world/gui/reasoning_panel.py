from __future__ import annotations

import tkinter as tk
from tkinter.scrolledtext import ScrolledText

from wumpus_world.core.snapshots import MoveRecord


def _positions(values) -> str:
    return ", ".join(str(pos) for pos in sorted(values)) if values else "(none)"


class ReasoningPanel(tk.LabelFrame):
    def __init__(self, master):
        super().__init__(master, text="Reasoning inspector", background="#111827", foreground="#fbbf24", padx=10, pady=8)
        self.configure(font=("Segoe UI", 10, "bold"))
        self.text = ScrolledText(
            self,
            width=58,
            height=30,
            wrap="word",
            font=("Consolas", 10),
            background="#070b12",
            foreground="#dbeafe",
            insertbackground="#e2e8f0",
            relief="flat",
            borderwidth=0,
            padx=12,
            pady=12,
        )
        self.text.pack(fill="both", expand=True)

    def show_record(self, record: MoveRecord | None, kb_debug: str = "") -> None:
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        if record is None:
            self.text.insert("end", "No moves yet.\n\n")
            self.text.insert("end", "Start exploring manually or step a bot to see action-by-action reasoning here.\n\n")
            if kb_debug:
                self.text.insert("end", "KB/debug:\n" + kb_debug)
            self.text.configure(state="disabled")
            return

        trace = record.decision_trace
        self.text.insert("end", "MOVE SUMMARY\n")
        self.text.insert("end", f"Step: {record.index}\n")
        self.text.insert("end", f"Percept before: {record.percept_before}\n")
        self.text.insert("end", f"Selected action: {record.action.value}\n")
        self.text.insert("end", f"Reward delta: {record.reward_delta}\n")
        self.text.insert("end", f"Total score: {record.total_score}\n")
        self.text.insert("end", f"Done: {record.done}, alive: {record.world_snapshot_after.alive}\n\n")

        if trace is None:
            self.text.insert("end", "Manual action selected by user.\nNo bot reasoning trace available.\n")
        else:
            self.text.insert("end", "AGENT INTERNAL ESTIMATE\n")
            self.text.insert("end", f"Position: {trace.estimated_position}\n")
            self.text.insert("end", f"Direction: {trace.estimated_direction.value}\n")
            self.text.insert("end", f"Visited: {_positions(trace.visited_squares)}\n")
            self.text.insert("end", f"Known safe: {_positions(trace.known_safe_squares)}\n")
            self.text.insert("end", f"Known unsafe: {_positions(trace.known_unsafe_squares)}\n")
            self.text.insert("end", f"Unknown: {_positions(trace.unknown_squares)}\n\n")

            self.text.insert("end", "KB UPDATES\n")
            for sentence in trace.kb_sentences_added:
                self.text.insert("end", sentence + "\n")
            self.text.insert("end", "\nTT_ENTAILS QUERIES\n")
            for query in trace.entailment_queries:
                suffix = f" ({query.explanation})" if query.explanation else ""
                self.text.insert("end", f"ASK KB: {query.query} ? -> {query.result}{suffix}\n")
            self.text.insert("end", "\nCANDIDATE ACTIONS\n")
            for candidate in trace.candidate_actions:
                status = "accepted" if candidate.accepted else "rejected"
                score = "" if candidate.score is None else f" score={candidate.score}"
                self.text.insert("end", f"{candidate.action.value:<10} {status}:{score} {candidate.reason}\n")
            self.text.insert("end", "\nFINAL EXPLANATION\n")
            self.text.insert("end", f"Chosen action: {trace.selected_action.value}\n")
            self.text.insert("end", f"Reason: {trace.selected_reason}\n")
            if trace.planned_route:
                self.text.insert("end", f"Planned route: {_positions(trace.planned_route)}\n")
            if trace.planned_actions:
                self.text.insert("end", "Planned actions: " + ", ".join(action.value for action in trace.planned_actions) + "\n")

        if kb_debug:
            self.text.insert("end", "\nKB/debug\n")
            self.text.insert("end", kb_debug)
        self.text.configure(state="disabled")
