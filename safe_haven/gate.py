"""The Guards' Gate commands (mixed into Game)."""
from __future__ import annotations

from .guards import DOORS, QUESTIONS
from .world import VILLAGE

RIDDLE_PENALTY = 10
JAIL_TURNS = 3

GATE_SCENE = (
    "Two guards in bronze stand before two doors, LEFT and RIGHT.\n"
    "One door leads to Safe Haven. The other leads to doom.\n"
    "One guard always tells the truth. The other always lies. "
    "You cannot tell which is which."
)

GATE_MENU = (
    "Ways to get through:\n"
    "  ask <number> <left|right>   put ONE question to one guard:\n"
    + "\n".join(f"      {n}. {q}" for n, q in QUESTIONS.items())
    + "\n  riddle                      take on their riddle contest (answer with: answer <text>)\n"
    "  bribe <gold>                offer gold\n"
    "  bribe jewel                 offer a jewel\n"
    "  open <left|right>           open a door"
)


class GateMixin:
    def _gate_check(self) -> str | None:
        if not self.at_gate:
            return "There are no guards here. They stand at the Guards' Gate."
        if self.gate_passed:
            return "The way is already open. Go north."
        return None

    def cmd_guards(self, args) -> str:
        return self._gate_check() or (GATE_SCENE + "\n\n" + GATE_MENU)

    def cmd_ask(self, args) -> str:
        if (err := self._gate_check()):
            return err
        if self.puzzle.question_asked:
            return "The guards will answer only ONE question. Choose a door, or try another way."
        if len(args) != 2 or not args[0].isdigit() or int(args[0]) not in QUESTIONS or args[1] not in DOORS:
            return "Use: ask <1-4> <left|right>. Type 'guards' to see the questions."
        n, side = int(args[0]), args[1]
        self.puzzle.question_asked = True
        said, _ = self.puzzle.ask(n, side)
        return (f'You ask the {side} guard: "{QUESTIONS[n]}"\n'
                f"The {side} guard says: {said}\n"
                "That was your one question. Now choose.")

    def cmd_riddle(self, args) -> str:
        if (err := self._gate_check()):
            return err
        first = self.puzzle.start_riddles()
        return ('The guards grin. "Answer three riddles in a row and you pass. '
                f'Fail one and it will cost you."\nRiddle 1 of 3: {first}')

    def cmd_answer(self, args) -> str:
        if (err := self._gate_check()):
            return err
        if not self.puzzle.riddle_active:
            return "No riddle is being asked. Say 'riddle' to begin."
        if not args:
            return f"Answer what? Say 'answer <your answer>'.\nThe riddle: {self.puzzle.current_riddle()}"
        result = self.puzzle.answer(" ".join(args))
        if result == "next":
            n = self.puzzle.riddle_index + 1
            return f"Correct.\nRiddle {n} of 3: {self.puzzle.current_riddle()}"
        if result == "passed":
            self.gate_passed = True
            return ("Correct. The guards mutter, then step apart. The true door swings open. "
                    "Safe Haven lies north.")
        self.player.hp -= RIDDLE_PENALTY
        if self.player.hp <= 0:
            return self._die("Wrong. The guard's spear-butt catches you under the ribs and you do not get up.")
        return (f"Wrong! A spear-butt in the ribs: -{RIDDLE_PENALTY} HP "
                f"(HP {self.player.hp}/{self.player.max_hp}). The contest is over. "
                "Say 'riddle' to try a new set.")

    def cmd_bribe(self, args) -> str:
        if (err := self._gate_check()):
            return err
        if not args:
            return "Bribe with what? 'bribe <amount>' or 'bribe jewel'."
        p = self.player
        if args[0] in ("jewel", "gem"):
            jewel = next((i for i in p.inventory if i.kind == "jewel"), None)
            if jewel is None:
                return "You have no jewel to offer."
            p.inventory.remove(jewel)
            self.gate_passed = True
            return ("You hold up the sea-green jewel. Both guards go quiet. One snatches it, "
                    "turns it to the light, and nods at the other. They step aside and the "
                    "true door opens. Safe Haven lies north.")
        if not args[0].isdigit() or int(args[0]) <= 0:
            return "Offer a number of gold coins, e.g. 'bribe 30', or 'bribe jewel'."
        amount = int(args[0])
        if amount > p.gold:
            return f"You only have {p.gold} gold."
        outcome = self.puzzle.bribe_gold(amount)
        if outcome == "death":
            p.gold = 0
            return self._die(
                f"You pour {amount} gold into their hands. Too much! They look at your "
                f"full purse, then at each other. They take all of it, and you do not leave the gate.")
        return self._jail(amount)

    def _jail(self, amount: int) -> str:
        p = self.player
        p.gold = 0
        self.jail_turns = JAIL_TURNS
        p.x, p.y = VILLAGE
        self.world.reveal(*p.pos)
        self.riddle_reset()
        return (f"You offer {amount} gold. \"Is that all?\" The guards laugh, take every coin you "
                f"carry (not just the {amount}), and drag you to the village watch-house.\n"
                f"YOU ARE IN JAIL for {JAIL_TURNS} turns. You lose all your gold. "
                "Any action (or 'wait') costs a turn; you may still look, check inventory, map, help, or quit.")

    def riddle_reset(self) -> None:
        self.puzzle.riddle_index = -1

    def cmd_open(self, args) -> str:
        if (err := self._gate_check()):
            return err
        if not args or args[0] not in DOORS:
            return "Open which door? 'open left' or 'open right'."
        if self.puzzle.open_door(args[0]):
            self.gate_passed = True
            return (f"You push open the {args[0]} door. Cold air and torchlight. "
                    "This is the way to Safe Haven. Go north.")
        return self._die(f"You open the {args[0]} door. There is no floor on the other side. "
                         "You fall for a long time.")
