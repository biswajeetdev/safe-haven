"""A scripted player used by the tests. It plays through Game.handle only
(plus reading the map layout), and records every command it sends."""
from __future__ import annotations

from collections import deque

from safe_haven import Game
from safe_haven.guards import RIDDLES
from safe_haven.world import GATE, SIZE, VILLAGE, WIZARD

STEP = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}


class Bot:
    def __init__(self, seed: int):
        self.game = Game(seed)
        self.cmds: list[str] = []

    def do(self, cmd: str) -> str:
        self.cmds.append(cmd)
        return self.game.handle(cmd)

    def path(self, target):
        start = self.game.player.pos
        prev = {start: None}
        q = deque([start])
        while q:
            cur = q.popleft()
            if cur == target:
                break
            for d, (dx, dy) in STEP.items():
                n = (cur[0] + dx, cur[1] + dy)
                if (0 <= n[0] < SIZE and 0 <= n[1] < SIZE and n not in prev
                        and self.game.world.tile(*n).passable
                        and (n != (8, 1) or target == (8, 1))):
                    prev[n] = (cur, d)
                    q.append(n)
        steps = []
        cur = target
        while prev[cur]:
            cur, d = prev[cur]
            steps.append(d)
        return steps[::-1]

    def goto(self, target):
        for d in self.path(target):
            self.do(d)

    def collect(self):
        """Visit every tile holding loose items (nearest first) and take all."""
        w = self.game.world
        todo = {(x, y) for y in range(SIZE) for x in range(SIZE) if w.tile(x, y).items}
        while todo:
            nxt = min(todo, key=lambda t: len(self.path(t)))
            self.goto(nxt)
            self.do("take all")
            todo.discard(nxt)

    def prepare(self):
        """Wizard, village, collect everything, forge, pick the best weapon."""
        self.goto(WIZARD)
        self.do("talk")
        self.goto(VILLAGE)
        self.do("talk")
        self.collect()
        self.goto(VILLAGE)
        self.do("talk")           # side quest reward: the jewel
        self.goto(WIZARD)
        self.do("talk")           # forge the weakness item
        self.do("equip hero's sword")

    def pass_by_question(self, guard="left"):
        self.goto(GATE)
        out = self.do(f"ask 1 {guard}")
        said = out.split("says:")[1]
        named = "left" if "left door" in said else "right"
        self.do("open " + ("right" if named == "left" else "left"))

    def pass_by_riddles(self):
        self.goto(GATE)
        out = self.do("riddle")
        while "Riddle" in out:
            text = out.split(": ", 1)[1]
            answer = next(a[0] for q, a in RIDDLES if q == text)
            out = self.do(f"answer {answer}")

    def pass_by_jewel(self):
        self.goto(GATE)
        self.do("bribe jewel")

    def fight(self):
        g = self.game
        self.do("north")
        weak = g.monster.weakness_item
        self.do(f"use {weak}")
        for _ in range(60):
            if g.over:
                break
            if g.player.hp < 22:
                heal = next((i for i in g.player.inventory if i.kind == "heal"), None)
                if heal:
                    self.do(f"use {heal.name}")
                    continue
            self.do("attack")

    def play(self, method="question"):
        self.prepare()
        getattr(self, {"question": "pass_by_question", "riddle": "pass_by_riddles",
                       "jewel": "pass_by_jewel"}[method])()
        self.fight()
        return self
