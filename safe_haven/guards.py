"""The two guards: pure logic for the core puzzle (no I/O)."""
from __future__ import annotations

import re

DOORS = ("left", "right")
GOLD_LIMIT = 50  # below: jail. At or above: death. There is no winning amount.

QUESTIONS = {
    1: "Which door would the other guard say leads to Safe Haven?",
    2: "Which door leads to Safe Haven?",
    3: "Are you the guard who always tells the truth?",
    4: "Does the left door lead to Safe Haven?",
}

# (riddle, accepted answers). Answers are compared after clean(), which drops
# punctuation, a leading "it is"/"a"/"the" and plural endings.
RIDDLES = [
    ("I have cities but no houses, mountains but no trees, and water but no fish. What am I?",
     ("map", "chart", "atlas", "globe")),
    ("What walks on four legs at dawn, two at noon, and three at dusk?",
     ("man", "human", "person", "people", "mankind", "humanity", "human being")),
    ("I speak without a mouth and answer without ears. I am born in the rock and carried by the wind. What am I?",
     ("echo",)),
    ("The more of me you take, the more you leave behind. What am I?",
     ("footstep", "step", "footprint", "track")),
    ("I am not alive, yet I grow. I have no lungs, yet I need air. Water kills me. What am I?",
     ("fire", "flame", "blaze")),
]


def other(door: str) -> str:
    return "right" if door == "left" else "left"


LEAD_INS = r"^(i think|maybe|perhaps|it is|its|it must be|you are|youre|that is|thats|is it)\s+"


def singular(word: str) -> str:
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith("oes"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def clean(answer: str) -> str:
    text = re.sub(r"[^a-z\- ]", "", answer.lower()).strip()
    text = re.sub(LEAD_INS, "", text)
    text = re.sub(r"^(a|an|the)\s+", "", text)
    return " ".join(singular(w) for w in text.split())


class GuardPuzzle:
    def __init__(self, rng):
        self.rng = rng
        self.truthful_side = rng.choice(DOORS)  # which GUARD tells the truth
        self.safe_door = rng.choice(DOORS)      # which DOOR leads to Safe Haven
        self.question_asked = False
        self.riddles: list[tuple[str, tuple[str, ...]]] = []
        self.riddle_index = -1  # -1: not in a riddle contest

    # --- the truth / liar logic -------------------------------------------
    def is_truthful(self, guard: str) -> bool:
        return guard == self.truthful_side

    def _name_safe_door(self, guard: str) -> str:
        """The door `guard` names when asked directly which door is safe."""
        return self.safe_door if self.is_truthful(guard) else other(self.safe_door)

    def ask(self, question: int, guard: str) -> tuple[str, str | None]:
        """Ask `guard` one of the menu questions.

        Returns (spoken answer, door named or None).
        """
        if question == 1:
            # Report what the other guard would say. The truth-teller reports
            # the liar's lie honestly; the liar lies about the truth-teller's
            # truth. Either way the named door is the WRONG one.
            what_other_says = self._name_safe_door(other(guard))
            door = what_other_says if self.is_truthful(guard) else other(what_other_says)
            return f'"The other guard would say the {door} door leads to Safe Haven."', door
        if question == 2:
            door = self._name_safe_door(guard)
            return f'"The {door} door leads to Safe Haven."', door
        if question == 3:
            return '"Of course. I have never told a lie in my life."', None
        if question == 4:
            truth = self.safe_door == "left"
            yes = truth if self.is_truthful(guard) else not truth
            return ('"Yes."' if yes else '"No."'), None
        raise ValueError("unknown question")

    def open_door(self, door: str) -> bool:
        """True if the door leads to Safe Haven, False if it leads to doom."""
        return door == self.safe_door

    # --- bribes -----------------------------------------------------------
    @staticmethod
    def bribe_gold(amount: int) -> str:
        """Gold never works. Returns 'jail' (too little) or 'death' (too much)."""
        return "jail" if amount < GOLD_LIMIT else "death"

    # --- riddles ----------------------------------------------------------
    def start_riddles(self) -> tuple[str, ...] | str:
        self.riddles = self.rng.sample(RIDDLES, 3)
        self.riddle_index = 0
        return self.current_riddle()

    def current_riddle(self) -> str:
        return self.riddles[self.riddle_index][0]

    @property
    def riddle_active(self) -> bool:
        return self.riddle_index >= 0

    def answer(self, text: str) -> str:
        """Returns 'next', 'passed' or 'wrong'."""
        accepted = {clean(a) for a in self.riddles[self.riddle_index][1]}
        if clean(text) in accepted:
            self.riddle_index += 1
            if self.riddle_index >= len(self.riddles):
                self.riddle_index = -1
                return "passed"
            return "next"
        self.riddle_index = -1
        return "wrong"
