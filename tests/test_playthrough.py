import pytest

from tests.bot import Bot

# Seed 42, recorded from the bot: wizard, village, collect everything,
# forge, then ask the guards one question and take the other door.
SEED = 42
COMMANDS = []
for step in [
    "north x4",
    "east x5",
    "talk",
    "north",
    "west x10",
    "talk",
    "east",
    "take all",
    "east",
    "take all",
    "south",
    "west x2",
    "take all",
    "south x4",
    "take all",
    "west x2",
    "take all",
    "south",
    "east x3",
    "take all",
    "east x4",
    "take all",
    "east x3",
    "take all",
    "north x2",
    "take all",
    "north x4",
    "take all",
    "north",
    "east x3",
    "take all",
    "south x2",
    "east",
    "take all",
    "south",
    "take all",
    "south",
    "west x9",
    "take all",
    "north x6",
    "west x3",
    "take all",
    "west x3",
    "take all",
    "north x2",
    "east x9",
    "take all",
    "south x5",
    "west x6",
    "talk",
    "south",
    "east x10",
    "talk",
    "equip hero's sword",
    "north x8",
    "west x5",
    "ask 1 left",
    "open right",
    "north",
    "use Thread of Ariadne",
    "attack x2",
]:
    name, _, n = step.partition(" x")
    COMMANDS += [name] * int(n or 1)


def test_literal_playthrough_reaches_the_win():
    from safe_haven import Game
    g = Game(SEED)
    out = ""
    for c in COMMANDS:
        out = g.handle(c)
    assert g.won and g.over
    assert "YOU WIN" in out
    assert g.monster.name == "the Minotaur"


@pytest.mark.parametrize("method", ["question", "riddle", "jewel"])
@pytest.mark.parametrize("seed", range(12))
def test_bot_wins_every_route_on_many_seeds(seed, method):
    b = Bot(seed).play(method)
    assert b.game.won, (seed, method, b.game.monster.name, b.game.player.hp)


def test_riddle_route_on_seed_42():
    b = Bot(42).play("riddle")
    assert b.game.won
