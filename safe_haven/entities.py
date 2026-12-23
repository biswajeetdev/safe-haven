"""Plain data objects: items, the player and the monster."""
from __future__ import annotations

from dataclasses import dataclass, field

FIST_DAMAGE = (2, 4)


def norm(text: str) -> str:
    """Normalise player input / item names for matching."""
    return text.lower().replace("'", "").replace("\u2019", "").strip()


@dataclass(frozen=True)
class Item:
    name: str
    kind: str  # weapon, heal, quest, gold, weakness, jewel, bell
    value: int = 0  # healing amount or gold amount
    dmg: tuple[int, int] = (0, 0)
    desc: str = ""


def find_items(items: list[Item], query: str) -> list[Item]:
    """Exact name match wins; otherwise every item whose name contains the query."""
    q = norm(query)
    exact = [i for i in items if norm(i.name) == q]
    if exact:
        return exact
    return [i for i in items if q and q in norm(i.name)]


@dataclass
class Player:
    x: int
    y: int
    hp: int = 60
    max_hp: int = 60
    gold: int = 0
    inventory: list[Item] = field(default_factory=list)
    weapon: Item | None = None

    @property
    def pos(self) -> tuple[int, int]:
        return (self.x, self.y)

    @property
    def damage_range(self) -> tuple[int, int]:
        return self.weapon.dmg if self.weapon else FIST_DAMAGE

    def heal(self, amount: int) -> int:
        before = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - before


@dataclass
class Monster:
    name: str
    hp: int
    max_hp: int
    attack: int
    desc: str
    weakness_item: str
    weakness_text: str
    quest_items: tuple[str, str, str]

    @property
    def title(self) -> str:
        return self.name[0].upper() + self.name[1:]

    @property
    def alive(self) -> bool:
        return self.hp > 0
