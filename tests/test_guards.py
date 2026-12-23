import random

import pytest

from safe_haven import Game
from safe_haven.guards import GOLD_LIMIT, QUESTIONS, GuardPuzzle, other
from safe_haven.world import GATE


def puzzle(truthful, safe):
    p = GuardPuzzle(random.Random(0))
    p.truthful_side, p.safe_door = truthful, safe
    return p


ALL = [(t, s) for t in ("left", "right") for s in ("left", "right")]


@pytest.mark.parametrize("truthful,safe", ALL)
@pytest.mark.parametrize("asked", ["left", "right"])
def test_question_one_names_the_doom_door_so_opposite_is_safe(truthful, safe, asked):
    p = puzzle(truthful, safe)
    _, named = p.ask(1, asked)
    assert named == other(safe)
    assert p.open_door(other(named)) is True
    assert p.open_door(named) is False


@pytest.mark.parametrize("truthful,safe", ALL)
def test_question_two_is_unreliable_depending_on_guard(truthful, safe):
    p = puzzle(truthful, safe)
    t_named = p.ask(2, truthful)[1]
    l_named = p.ask(2, other(truthful))[1]
    assert t_named == safe and l_named == other(safe)


@pytest.mark.parametrize("truthful,safe", ALL)
def test_question_three_gives_no_information(truthful, safe):
    p = puzzle(truthful, safe)
    assert p.ask(3, "left")[0] == p.ask(3, "right")[0]


def test_assignment_is_random_across_seeds():
    combos = {(Game(s).puzzle.truthful_side, Game(s).puzzle.safe_door) for s in range(40)}
    assert len(combos) == 4


def at_gate(seed=1, gold=0):
    g = Game(seed)
    g.player.x, g.player.y = GATE
    g.player.gold = gold
    return g


def test_game_level_question_then_wrong_door_is_death():
    g = at_gate()
    g.handle("ask 2 left")
    wrong = other(g.puzzle.safe_door)
    out = g.handle(f"open {wrong}")
    assert g.over and not g.won and "GAME OVER" in out


def test_only_one_question():
    g = at_gate()
    g.handle("ask 1 left")
    assert "ONE question" in g.handle("ask 1 right")


@pytest.mark.parametrize("amount", [1, 10, GOLD_LIMIT - 1])
def test_gold_bribe_too_low_is_jail(amount):
    g = at_gate(gold=200)
    out = g.handle(f"bribe {amount}")
    assert "JAIL" in out and not g.over and not g.gate_passed
    assert g.player.gold == 0 and g.jail_turns == 3


@pytest.mark.parametrize("amount", [GOLD_LIMIT, 80, 500])
def test_gold_bribe_too_high_is_death(amount):
    g = at_gate(gold=1000)
    g.handle(f"bribe {amount}")
    assert g.over and not g.won and not g.gate_passed


def test_gold_bribe_never_succeeds():
    for amount in range(1, 300):
        assert GuardPuzzle.bribe_gold(amount) in ("jail", "death")
        g = at_gate(gold=300)
        g.handle(f"bribe {amount}")
        assert not g.gate_passed


def test_cannot_bribe_more_than_you_have():
    g = at_gate(gold=5)
    assert "only have 5" in g.handle("bribe 40")
    assert not g.over


def test_jail_is_recoverable():
    g = at_gate(gold=30)
    g.handle("bribe 30")
    assert g.jail_turns == 3
    g.handle("north")
    g.handle("north")
    out = g.handle("north")
    assert "free" in out and g.jail_turns == 0 and not g.over
    assert "[" in g.handle("look")


def test_jewel_bribe_passes():
    g = at_gate()
    from safe_haven.items import JEWEL
    g.player.inventory.append(JEWEL)
    out = g.handle("bribe jewel")
    assert g.gate_passed and not g.over and "Safe Haven" in out
    assert JEWEL not in g.player.inventory
    g.handle("north")
    assert g.combat is not None


def test_jewel_bribe_without_jewel_fails():
    g = at_gate()
    assert "no jewel" in g.handle("bribe jewel")
    assert not g.gate_passed


def solve_riddles(g):
    from safe_haven.guards import RIDDLES
    out = g.handle("riddle")
    while "Riddle" in out:
        q = out.split(": ", 1)[1]
        out = g.handle("answer " + next(a[0] for rq, a in RIDDLES if rq == q))
    return out


def test_riddles_pass():
    g = at_gate()
    out = solve_riddles(g)
    assert g.gate_passed and "Correct" in out


def test_riddle_wrong_costs_hp_and_resets():
    g = at_gate()
    g.handle("riddle")
    hp = g.player.hp
    out = g.handle("answer banana")
    assert "Wrong" in out and g.player.hp == hp - 10 and not g.gate_passed
    assert "No riddle" in g.handle("answer map")


def test_riddle_death_on_low_hp():
    g = at_gate()
    g.player.hp = 5
    g.handle("riddle")
    g.handle("answer banana")
    assert g.over


def test_menu_lists_all_questions():
    out = at_gate().handle("guards")
    for q in QUESTIONS.values():
        assert q in out


def test_guard_commands_need_the_gate():
    g = Game(1)
    assert "no guards" in g.handle("bribe 10")


def test_bare_answer_costs_nothing_and_keeps_the_contest():
    g = at_gate()
    g.handle("riddle")
    hp, idx = g.player.hp, g.puzzle.riddle_index
    out = g.handle("answer")
    assert "Answer what" in out
    assert g.player.hp == hp and g.puzzle.riddle_index == idx


@pytest.mark.parametrize("riddle_no, said", [
    (0, "maps"), (0, "It's a map!"), (0, "a chart"),
    (1, "humans"), (1, "people"), (1, "mankind"),
    (2, "echoes"), (2, "the echo"),
    (3, "footsteps"), (3, "footprints"), (3, "steps"),
    (4, "flames"), (4, "it is fire"),
])
def test_riddles_accept_plurals_synonyms_and_lead_ins(riddle_no, said):
    from safe_haven.guards import RIDDLES
    p = GuardPuzzle(random.Random(0))
    p.riddles, p.riddle_index = [RIDDLES[riddle_no]] * 3, 0
    assert p.answer(said) == "next"


def test_riddles_still_reject_wrong_answers():
    from safe_haven.guards import RIDDLES
    for wrong in ("banana", "mapping", "fish", "water"):
        p = GuardPuzzle(random.Random(0))
        p.riddles, p.riddle_index = [RIDDLES[0]] * 3, 0
        assert p.answer(wrong) == "wrong"
