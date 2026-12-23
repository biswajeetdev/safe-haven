"""Turn-based combat against the final monster."""
from __future__ import annotations

import math

from .entities import Monster, Player

FLEE_CHANCE = 0.65


class Combat:
    def __init__(self, player: Player, monster: Monster, rng):
        self.player = player
        self.monster = monster
        self.rng = rng
        self.outcome: str | None = None  # None, "won", "lost", "fled"

    def _monster_turn(self) -> str:
        m = self.monster
        dmg = self.rng.randint(m.attack - 2, m.attack + 2)
        self.player.hp -= dmg
        text = f"{m.title} strikes you for {dmg}. (HP {max(self.player.hp, 0)}/{self.player.max_hp})"
        if self.player.hp <= 0:
            self.outcome = "lost"
            text += "\nYou fall. The hall goes dark."
        return text

    def _check_win(self, lines: list[str]) -> bool:
        if self.monster.hp <= 0:
            self.outcome = "won"
            lines.append(f"{self.monster.title} crashes down and does not rise again.")
            return True
        return False

    def attack(self) -> str:
        lo, hi = self.player.damage_range
        dmg = self.rng.randint(lo, hi)
        self.monster.hp -= dmg
        weapon = self.player.weapon.name if self.player.weapon else "bare fists"
        lines = [f"You hit with your {weapon} for {dmg}. ({self.monster.name} HP {max(self.monster.hp, 0)}/{self.monster.max_hp})"]
        if not self._check_win(lines):
            lines.append(self._monster_turn())
        return "\n".join(lines)

    def use_weakness(self) -> str:
        dmg = math.ceil(self.monster.max_hp * 0.6)
        self.monster.hp -= dmg
        lines = [f"You use the {self.monster.weakness_item}. It lands true for {dmg}! "
                 f"({self.monster.name} HP {max(self.monster.hp, 0)}/{self.monster.max_hp})"]
        if not self._check_win(lines):
            lines.append(self._monster_turn())
        return "\n".join(lines)

    def after_free_action(self) -> str:
        """The monster still acts after you heal or change weapon."""
        return self._monster_turn()

    def flee(self) -> str:
        if self.rng.random() < FLEE_CHANCE:
            self.outcome = "fled"
            return "You break away and run for the gate."
        return "You try to run, but it cuts you off!\n" + self._monster_turn()
