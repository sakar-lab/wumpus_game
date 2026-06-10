from __future__ import annotations

from pathlib import Path
import tkinter as tk

from wumpus_world.core.models import Direction, Percept, Position
from wumpus_world.core.snapshots import WorldSnapshot


ARROWS = {
    Direction.NORTH: "^",
    Direction.EAST: ">",
    Direction.SOUTH: "v",
    Direction.WEST: "<",
}

FACING_IMAGES = {
    Direction.NORTH: "facing_north",
    Direction.EAST: "facing_east",
    Direction.SOUTH: "facing_south",
    Direction.WEST: "facing_west",
}


class BoardView(tk.Canvas):
    def __init__(self, master, show_labels: bool = True):
        super().__init__(
            master,
            background="#0b1017",
            borderwidth=0,
            highlightthickness=0,
            relief="flat",
        )
        self.show_labels = show_labels
        self.images = self._load_images()
        self.snapshot: WorldSnapshot | None = None
        self.percept: Percept | None = None
        self.known_percepts: dict[Position, Percept] = {}
        self.reveal = False
        self.bind("<Configure>", lambda _event: self._draw())

    def _load_images(self) -> dict[str, tk.PhotoImage]:
        asset_dir = Path(__file__).resolve().parents[1] / "assets"
        image_files = {
            "agent": "agent_sprite.png",
            "wumpus": "wumpus_sprite.png",
            "gold": "gold_sprite.png",
            "pit": "pit_sprite.png",
            "arrow": "arrow_sprite.png",
            "floor": "cave_floor.png",
            "wall": "cave_wall.png",
            "stench": "stench_sprite.png",
            "breeze": "breeze_sprite.png",
            "facing_north": "facing_north.png",
            "facing_east": "facing_east.png",
            "facing_south": "facing_south.png",
            "facing_west": "facing_west.png",
        }
        images: dict[str, tk.PhotoImage] = {}
        for name, filename in image_files.items():
            path = asset_dir / filename
            if path.exists():
                image = tk.PhotoImage(file=path)
                if name == "floor":
                    images[name] = image.subsample(2, 2)
                elif name == "wall":
                    images[name] = image.subsample(2, 2)
                else:
                    images[name] = image
        return images

    def update_board(
        self,
        snapshot: WorldSnapshot,
        percept: Percept | None,
        reveal: bool,
        known_percepts: dict[Position, Percept] | None = None,
    ) -> None:
        self.snapshot = snapshot
        self.percept = percept
        self.known_percepts = known_percepts or {}
        self.reveal = reveal
        self._draw()

    def _draw(self) -> None:
        self.delete("all")
        if self.snapshot is None:
            return

        width = max(1, self.winfo_width())
        height = max(1, self.winfo_height())
        padding = 18
        cell_size = max(72, min((width - padding * 2) // 6, (height - padding * 2) // 6))
        board_size = cell_size * 4
        wall_size = cell_size
        outer_size = cell_size * 6
        outer_left = (width - outer_size) // 2
        outer_top = (height - outer_size) // 2
        left = outer_left + wall_size
        top = outer_top + wall_size

        self.create_rectangle(0, 0, width, height, fill="#0b1017", outline="")
        self._draw_walls(outer_left, outer_top, cell_size)
        self.create_rectangle(
            left - 8,
            top - 8,
            left + board_size + 8,
            top + board_size + 8,
            fill="#111827",
            outline="#273244",
            width=2,
        )
        for row, y in enumerate(range(4, 0, -1)):
            for col, x in enumerate(range(1, 5)):
                pos = Position(x, y)
                x0 = left + col * cell_size
                y0 = top + row * cell_size
                x1 = x0 + cell_size
                y1 = y0 + cell_size
                self._draw_cell(pos, x0, y0, x1, y1, cell_size)

    def _draw_walls(self, outer_left: int, outer_top: int, cell_size: int) -> None:
        wall = self.images.get("wall")
        outer_right = outer_left + cell_size * 6
        outer_bottom = outer_top + cell_size * 6
        self.create_rectangle(outer_left, outer_top, outer_right, outer_bottom, fill="#05070b", outline="")

        for row in range(6):
            for col in range(6):
                if 1 <= row <= 4 and 1 <= col <= 4:
                    continue
                x0 = outer_left + col * cell_size
                y0 = outer_top + row * cell_size
                x1 = x0 + cell_size
                y1 = y0 + cell_size
                self.create_rectangle(x0, y0, x1, y1, fill="#172033", outline="#263244", width=1)
                if wall:
                    self.create_image((x0 + x1) // 2, (y0 + y1) // 2, image=wall)
                self.create_rectangle(x0, y0, x1, y1, outline="#334155", width=1)

        self.create_rectangle(outer_left, outer_top, outer_right, outer_bottom, outline="#475569", width=2)
        self.create_rectangle(
            outer_left + cell_size - 1,
            outer_top + cell_size - 1,
            outer_right - cell_size + 1,
            outer_bottom - cell_size + 1,
            outline="#020617",
            width=4,
        )

    def _draw_cell(self, pos: Position, x0: int, y0: int, x1: int, y1: int, cell_size: int) -> None:
        assert self.snapshot is not None

        bg = "#151f2d"
        border = "#334155"
        text = "#dbeafe"
        if pos in self.snapshot.visited_squares:
            bg = "#1e3a46"
            border = "#38bdf8"
        if pos == self.snapshot.agent_position:
            bg = "#19382f" if self.snapshot.alive else "#3b1d24"
            border = "#86efac" if self.snapshot.alive else "#fca5a5"

        self.create_rectangle(x0, y0, x1, y1, fill="#0f1724", outline="")
        floor = self.images.get("floor")
        if floor:
            self.create_image((x0 + x1) // 2, (y0 + y1) // 2, image=floor)
        self.create_rectangle(x0, y0, x1, y1, fill=bg, outline="", stipple="gray50")
        self.create_rectangle(x0, y0, x1, y1, outline=border, width=2)

        for effect_name, dx, dy in self._effects_for_cell(pos):
            effect = self.images.get(effect_name)
            if effect:
                self.create_image((x0 + x1) // 2 + dx, (y0 + y1) // 2 + dy, image=effect)

        sprites = self._sprites_for_cell(pos)
        for index, sprite_name in enumerate(sprites):
            sprite = self.images.get(sprite_name)
            if sprite:
                offset = -14 if len(sprites) > 1 and index == 0 else 4
                self.create_image((x0 + x1) // 2, (y0 + y1) // 2 + offset, image=sprite)

        if pos == self.snapshot.agent_position:
            facing = self.images.get(FACING_IMAGES[self.snapshot.agent_direction])
            if facing:
                self.create_image(x1 - 26, y0 + 26, image=facing)

        if self.show_labels:
            self.create_text(
                x0 + 10,
                y0 + 9,
                anchor="nw",
                text=f"[{pos.x},{pos.y}]",
                fill=text,
                font=("Segoe UI", 9, "bold"),
            )

        markers = self._markers_for_cell(pos)
        if markers and self.show_labels:
            self.create_text(
                x0 + cell_size // 2,
                y1 - 12,
                anchor="s",
                text="  ".join(markers),
                fill="#fef3c7",
                font=("Segoe UI", 9, "bold"),
            )

    def _sprites_for_cell(self, pos: Position) -> list[str]:
        assert self.snapshot is not None
        sprites: list[str] = []
        visible_gold = self.reveal and self.snapshot.gold_position == pos
        current_gold = pos == self.snapshot.agent_position and self.percept and self.percept.glitter
        known_gold = self.snapshot.gold_position == pos and self.known_percepts.get(pos) and self.known_percepts[pos].glitter
        if visible_gold or current_gold or known_gold:
            sprites.append("gold")
        visible_wumpus = self.reveal and pos == self.snapshot.wumpus_position
        fatal_wumpus = not self.snapshot.alive and pos == self.snapshot.agent_position and pos == self.snapshot.wumpus_position
        if visible_wumpus or fatal_wumpus:
            sprites.append("wumpus")
        visible_pit = self.reveal and pos in self.snapshot.pits
        fatal_pit = not self.snapshot.alive and pos == self.snapshot.agent_position and pos in self.snapshot.pits
        if visible_pit or fatal_pit:
            sprites.append("pit")
        if pos == self.snapshot.agent_position:
            sprites.append("agent")
        return sprites

    def _effects_for_cell(self, pos: Position) -> list[tuple[str, int, int]]:
        assert self.snapshot is not None
        percept = self._known_percept_for(pos)
        if percept is None:
            return []
        effects: list[tuple[str, int, int]] = []
        if percept.stench:
            effects.append(("stench", -28, -22))
        if percept.breeze:
            effects.append(("breeze", 30, -22))
        return effects

    def _known_percept_for(self, pos: Position) -> Percept | None:
        assert self.snapshot is not None
        if pos == self.snapshot.agent_position and self.percept is not None:
            return self.percept
        return self.known_percepts.get(pos)

    def _markers_for_cell(self, pos: Position) -> list[str]:
        assert self.snapshot is not None
        markers: list[str] = []
        if pos in self.snapshot.visited_squares:
            markers.append("visited")
        percept = self._known_percept_for(pos)
        if pos == self.snapshot.agent_position:
            markers.append(f"A{ARROWS[self.snapshot.agent_direction]}")
        if percept:
            if percept.stench:
                markers.append("stench")
            if percept.breeze:
                markers.append("breeze")
            if percept.glitter:
                markers.append("glitter")
            if pos == self.snapshot.agent_position:
                if percept.bump:
                    markers.append("bump")
                if percept.scream:
                    markers.append("scream")
        if self.reveal:
            if pos == self.snapshot.wumpus_position:
                markers.append("W" if self.snapshot.wumpus_alive else "w")
            if pos in self.snapshot.pits:
                markers.append("P")
            if self.snapshot.gold_position == pos:
                markers.append("G")
        return markers
