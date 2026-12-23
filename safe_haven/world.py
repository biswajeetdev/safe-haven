"""The 16x16 map: terrain, special places, fog of war."""
from __future__ import annotations

from dataclasses import dataclass, field

from .entities import Item

SIZE = 16
START = (8, 14)
VILLAGE = (3, 9)
WIZARD = (13, 10)
GATE = (8, 2)
HAVEN = (8, 1)

# terrain -> (map symbol, display name, description variants)
TERRAIN = {
    "plains": (".", "Open plains", [
        "Wind moves through knee-high grass. Far off, a hawk circles.",
        "Dry grass, a few olive trees, and the smell of warm earth.",
    ]),
    "forest": ("f", "Pine forest", [
        "Dark pines close overhead. Needles hush every footstep.",
        "A thick wood of oak and pine. Something small rustles out of sight.",
    ]),
    "hills": ("h", "Stony hills", [
        "Loose white stone and thin goat paths climb and fall around you.",
        "A scrubby hillside. From the crest you can see the sea, silver and far.",
    ]),
    "river": ("~", "River ford", [
        "A shallow ford, cold and clear. Stepping stones lead across.",
        "The river runs quick here, brown from the hills. You wade through.",
    ]),
    "ruins": ("r", "Old ruins", [
        "Broken columns lean out of the weeds. Faded paint still clings to one wall.",
        "The floor of a forgotten temple, cracked and green with moss.",
    ]),
    "marsh": ("m", "Reedy marsh", [
        "Black water and tall reeds. Frogs go quiet as you pass.",
        "Soft ground that sucks at your sandals. Gnats everywhere.",
    ]),
    "mountain": ("^", "Sheer mountains", [
        "Cliffs rise straight up. There is no way through.",
    ]),
}

SPECIALS = {
    START: ("S", "The Crossroads",
            "A worn stone marker stands where four roads meet. You came ashore "
            "south of here and this is where your journey starts."),
    VILLAGE: ("V", "The village of Aithra",
              "Whitewashed houses huddle around a well. Shutters are closed against "
              "the monster's roar, but a few faces watch you from doorways."),
    WIZARD: ("W", "The Wizard's tower",
             "A lean stone tower, taller than any tree, leaning slightly toward "
             "the sea. Blue light burns in the top window."),
    GATE: ("G", "The Guards' Gate",
           "A sheer cliff face with a pair of bronze doors set into it. This is "
           "the only way into Safe Haven."),
    HAVEN: ("H", "Safe Haven",
            "The great hall of Safe Haven, once the last refuge of the land."),
}


@dataclass
class Tile:
    x: int
    y: int
    terrain: str
    name: str
    desc: str
    symbol: str
    items: list[Item] = field(default_factory=list)
    special: bool = False
    visited: bool = False
    seen: bool = False

    @property
    def passable(self) -> bool:
        return self.terrain != "mountain"


class World:
    def __init__(self, rng):
        self.grid: list[list[Tile]] = []
        weights = ["plains"] * 40 + ["forest"] * 22 + ["hills"] * 16 + ["marsh"] * 8 + ["ruins"] * 6
        for y in range(SIZE):
            row = []
            for x in range(SIZE):
                kind = "mountain" if y < 2 else rng.choice(weights)
                row.append(self._make(rng, x, y, kind))
            self.grid.append(row)
        # a river meanders from north to south; every river tile is a ford
        rx = rng.randint(4, 11)
        for y in range(2, SIZE):
            self.grid[y][rx] = self._make(rng, rx, y, "river")
            rx = max(1, min(SIZE - 2, rx + rng.choice((-1, 0, 0, 1))))
        for (x, y), (sym, name, desc) in SPECIALS.items():
            self.grid[y][x] = Tile(x, y, "plains", name, desc, sym, special=True)

    @staticmethod
    def _make(rng, x: int, y: int, kind: str) -> Tile:
        sym, name, descs = TERRAIN[kind]
        return Tile(x, y, kind, name, rng.choice(descs), sym)

    def tile(self, x: int, y: int) -> Tile:
        return self.grid[y][x]

    @staticmethod
    def in_bounds(x: int, y: int) -> bool:
        return 0 <= x < SIZE and 0 <= y < SIZE

    def free_tiles(self) -> list[tuple[int, int]]:
        """Tiles that may hold loose items: passable and not a special place."""
        return [(x, y) for y in range(SIZE) for x in range(SIZE)
                if self.grid[y][x].passable and not self.grid[y][x].special]

    def reveal(self, x: int, y: int) -> None:
        t = self.tile(x, y)
        t.visited = t.seen = True
        for dx, dy in ((0, -1), (0, 1), (1, 0), (-1, 0)):
            nx, ny = x + dx, y + dy
            if self.in_bounds(nx, ny):
                self.tile(nx, ny).seen = True

    def render(self, pos: tuple[int, int]) -> str:
        cols = "".join(f"{x:x} " for x in range(SIZE)).rstrip()
        lines = ["    " + cols]
        for y in range(SIZE):
            cells = []
            for x in range(SIZE):
                t = self.grid[y][x]
                if (x, y) == pos:
                    cells.append("@")
                elif t.seen:
                    cells.append(t.symbol)
                else:
                    cells.append(" ")
            lines.append(f"{y:2d}  " + " ".join(cells).rstrip())
        lines.append("")
        lines.append("@ you  S crossroads  V village  W wizard  G gate  H Safe Haven")
        lines.append(". plains  f forest  h hills  ~ ford  r ruins  m marsh  ^ mountains")
        lines.append("(blank = unexplored; north is up)")
        return "\n".join(lines)
