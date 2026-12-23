"""Game state and command handling. No input()/print() here: Game.handle(str) -> str."""
from __future__ import annotations

import random

from . import dialogue, story
from .combat import Combat
from .entities import Monster, Player, find_items, norm
from .gate import GATE_SCENE, GateMixin
from .guards import GuardPuzzle
from .items import scatter
from .monsters import make_monster
from .world import GATE, HAVEN, START, VILLAGE, WIZARD, World

DIRS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
ALIASES = {
    "n": "north", "s": "south", "e": "east", "w": "west",
    "l": "look", "i": "inventory", "inv": "inventory", "m": "map",
    "get": "take", "grab": "take", "wield": "equip", "fight": "attack",
    "exit": "quit", "stats": "status", "hp": "status", "speak": "talk",
    "go": "go", "walk": "go",
}
# allowed while in jail without costing a turn
JAIL_FREE = {"look", "inventory", "map", "help", "quit", "status"}


class Game(GateMixin):
    def __init__(self, seed: int | None = None):
        if seed is None:
            seed = random.SystemRandom().randrange(1_000_000)
        self.seed = seed
        self.rng = random.Random(seed)
        self.world = World(self.rng)
        self.monster: Monster = make_monster(self.rng)
        scatter(self.world, self.rng, self.monster)
        self.puzzle = GuardPuzzle(self.rng)
        self.player = Player(*START)
        self.world.reveal(*START)
        self.combat: Combat | None = None
        self.over = False
        self.won = False
        self.gate_passed = False
        self.jail_turns = 0
        self.wizard_met = False
        self.forged = False
        self.elder_paid = False
        self.lykos_state = "new"
        self.turns = 0

    # --- helpers ----------------------------------------------------------
    @property
    def tile(self):
        return self.world.tile(*self.player.pos)

    @property
    def at_gate(self) -> bool:
        return self.player.pos == GATE

    def _die(self, text: str) -> str:
        self.over = True
        return text + "\n\n*** GAME OVER ***"

    def intro(self) -> str:
        return f"{story.INTRO}\n\n(seed {self.seed})\n\n{self.cmd_look([])}"

    # --- dispatcher -------------------------------------------------------
    def handle(self, line: str) -> str:
        if self.over:
            return "The tale is over. Start a new game to play again."
        words = line.strip().lower().split()
        if not words:
            return "Say something. Type 'help' for commands."
        verb, args = ALIASES.get(words[0], words[0]), words[1:]
        if verb == "go":
            if not args or ALIASES.get(args[0], args[0]) not in DIRS:
                return "Go where? north, south, east or west."
            verb, args = ALIASES.get(args[0], args[0]), []
        if self.jail_turns and verb not in JAIL_FREE:
            if verb not in DIRS and not self._known(verb):
                return f"I don't know how to '{words[0]}'. Type 'help' for commands."
            return self._jail_tick()
        if verb in DIRS:
            return self._move(verb)
        handler = getattr(self, f"cmd_{verb}", None)
        if handler is None or verb.startswith("_"):
            return f"I don't know how to '{words[0]}'. Type 'help' for commands."
        self.turns += 1
        return handler(args)

    def _known(self, verb: str) -> bool:
        return not verb.startswith("_") and hasattr(self, f"cmd_{verb}")

    def _jail_tick(self) -> str:
        self.jail_turns -= 1
        if self.jail_turns == 0:
            return ("The watch-house door creaks open. \"Out. And keep your hands off the gate.\" "
                    "You are free, with empty pockets.")
        return f"You sit in the cell. {self.jail_turns} turn(s) until they let you out."

    # --- simple commands --------------------------------------------------
    def cmd_help(self, args) -> str:
        return story.HELP

    def cmd_wait(self, args) -> str:
        return "You wait. Nothing happens."

    def cmd_quit(self, args) -> str:
        self.over = True
        return "You turn back from the road. Farewell."

    def cmd_map(self, args) -> str:
        return self.world.render(self.player.pos)

    def cmd_status(self, args) -> str:
        p = self.player
        w = p.weapon.name if p.weapon else "bare fists"
        return f"HP {p.hp}/{p.max_hp}   Gold {p.gold}   Weapon: {w}   Position: ({p.x},{p.y})"

    def cmd_look(self, args) -> str:
        t = self.tile
        lines = [f"[{t.name}]", t.desc]
        if t.items:
            lines.append("You see: " + ", ".join(i.name for i in t.items))
        if self.player.pos == VILLAGE:
            lines.append("Here: Elder Theron and Lykos the shepherd. (talk)")
        if self.player.pos == WIZARD:
            lines.append("The wizard Kallias is here. (talk)")
        if self.at_gate and not self.gate_passed:
            lines.append(GATE_SCENE + "\n(Type 'guards' for your options.)")
        if self.at_gate and self.gate_passed:
            lines.append("The doors stand open. Safe Haven lies north.")
        if self.combat:
            lines.append(f"{self.monster.title} is before you ({self.monster.hp}/{self.monster.max_hp} HP).")
        if self.jail_turns:
            lines.append(f"(You are in jail: {self.jail_turns} turn(s) left.)")
        return "\n".join(lines)

    def cmd_inventory(self, args) -> str:
        p = self.player
        lines = [f"Gold: {p.gold}"]
        if not p.inventory:
            lines.append("You carry nothing else.")
        for i in p.inventory:
            mark = " (equipped)" if i is p.weapon else ""
            extra = f" [dmg {i.dmg[0]}-{i.dmg[1]}]" if i.kind == "weapon" else ""
            extra += f" [heals {i.value}]" if i.kind == "heal" else ""
            lines.append(f"  {i.name}{extra}{mark}")
        return "\n".join(lines)

    # --- movement ---------------------------------------------------------
    def _move(self, direction: str) -> str:
        if self.combat:
            return "You can't walk away from this. Fight, use something, or 'flee'."
        self.turns += 1
        dx, dy = DIRS[direction]
        p = self.player
        nx, ny = p.x + dx, p.y + dy
        if not World.in_bounds(nx, ny):
            return "The sea and the cliffs end the world that way."
        if (nx, ny) == HAVEN and not self.gate_passed:
            return "Two guards cross their spears. The doors are shut."
        if not self.world.tile(nx, ny).passable:
            return "Sheer cliffs. There is no way through."
        p.x, p.y = nx, ny
        self.puzzle.riddle_index = -1
        self.world.reveal(nx, ny)
        if (nx, ny) == HAVEN:
            self.combat = Combat(p, self.monster, self.rng)
            return (self.cmd_look([]) + "\n\n" + self.monster.desc + "\n"
                    f"{self.monster.title} turns toward you. Fight!\n"
                    "(attack, use <item>, flee)")
        return self.cmd_look([])

    # --- items ------------------------------------------------------------
    def cmd_take(self, args) -> str:
        if self.combat:
            return "No time to loot, the beast is on you."
        if not args:
            return "Take what?"
        t, query = self.tile, " ".join(args)
        if norm(query) == "all":
            targets = list(t.items)
            if not targets:
                return "There is nothing here to take."
        else:
            found = find_items(t.items, query)
            if not found:
                return f"There is no '{query}' here."
            if len({norm(i.name) for i in found}) > 1:
                return "Which one? " + ", ".join(sorted({i.name for i in found}))
            targets = found[:1]
        out = []
        for it in targets:
            t.items.remove(it)
            if it.kind == "gold":
                self.player.gold += it.value
                out.append(f"You take {it.value} gold.")
            else:
                self.player.inventory.append(it)
                out.append(f"You take the {it.name}.")
        return "\n".join(out)

    def _pick(self, query: str, kinds: tuple[str, ...] | None = None):
        """Return (item, error). Looks in the inventory."""
        found = find_items(self.player.inventory, query)
        if kinds:
            found = [i for i in found if i.kind in kinds]
        if not found:
            return None, f"You don't have '{query}'."
        if len({norm(i.name) for i in found}) > 1:
            return None, "Which one? " + ", ".join(sorted({i.name for i in found}))
        return found[0], None

    def _monster_replies(self) -> str:
        """After a free action in combat the monster still strikes."""
        text = "\n" + self.combat.after_free_action()
        return text + self._combat_end()

    def cmd_equip(self, args) -> str:
        if not args:
            return "Equip what?"
        item, err = self._pick(" ".join(args), ("weapon",))
        if err:
            return err
        if item is self.player.weapon:
            return f"You are already holding the {item.name}."
        self.player.weapon = item
        text = f"You wield the {item.name} (damage {item.dmg[0]}-{item.dmg[1]})."
        return text + (self._monster_replies() if self.combat else "")

    def cmd_use(self, args) -> str:
        if not args:
            return "Use what?"
        item, err = self._pick(" ".join(args))
        if err:
            return err
        p = self.player
        if item.kind == "weapon":
            return self.cmd_equip(args)
        if item.kind == "heal":
            if p.hp >= p.max_hp:
                return f"You are already at full health. Keep the {item.name} for later."
            p.inventory.remove(item)
            gained = p.heal(item.value)
            text = f"You use the {item.name} and recover {gained} HP. (HP {p.hp}/{p.max_hp})"
            return text + (self._monster_replies() if self.combat else "")
        if item.kind == "weakness":
            if not self.combat:
                return "Save it for the beast."
            p.inventory.remove(item)
            return self.combat.use_weakness() + self._combat_end()
        if item.kind == "quest":
            return "Take it to the wizard. He can make something of it."
        if item.kind == "jewel":
            return "Offer it to the guards at the gate: 'bribe jewel'."
        if item.kind == "bell":
            return "It belongs to Lykos in the village."
        return "Nothing happens."

    # --- talk -------------------------------------------------------------
    def cmd_talk(self, args) -> str:
        if self.combat:
            return "The beast is not in a mood to talk."
        if self.player.pos == VILLAGE:
            return dialogue.village(self)
        if self.player.pos == WIZARD:
            return dialogue.wizard(self)
        if self.at_gate:
            return "The guards say nothing useful. Try 'guards'."
        return "There is no one here to talk to."

    # --- combat -----------------------------------------------------------
    def _combat_end(self) -> str:
        c = self.combat
        if c is None or c.outcome is None:
            return ""
        if c.outcome == "won":
            self.won = self.over = True
            self.combat = None
            return "\n\n" + story.WIN
        if c.outcome == "lost":
            self.combat = None
            return self._die("")
        # fled
        self.combat = None
        self.player.x, self.player.y = GATE
        return "\n" + self.cmd_look([])

    def cmd_attack(self, args) -> str:
        if not self.combat:
            return "There is nothing to fight here."
        return self.combat.attack() + self._combat_end()

    def cmd_flee(self, args) -> str:
        if not self.combat:
            return "There is nothing to flee from."
        return self.combat.flee() + self._combat_end()

