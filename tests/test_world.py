from safe_haven import Game
from safe_haven.monsters import MONSTER_NAMES
from safe_haven.world import GATE, HAVEN, SIZE, START, VILLAGE, WIZARD


def test_map_is_16x16():
    g = Game(1)
    assert SIZE == 16
    assert len(g.world.grid) == 16 and all(len(r) == 16 for r in g.world.grid)


def test_special_places_exist():
    w = Game(1).world
    for pos, name in ((VILLAGE, "village"), (WIZARD, "Wizard"), (GATE, "Gate"), (HAVEN, "Haven")):
        assert name.lower() in w.tile(*pos).name.lower()


def test_same_seed_same_game():
    a, b = Game(7), Game(7)
    assert a.monster.name == b.monster.name
    assert (a.puzzle.truthful_side, a.puzzle.safe_door) == (b.puzzle.truthful_side, b.puzzle.safe_door)
    layout = lambda g: [[(t.name, [i.name for i in t.items]) for t in row] for row in g.world.grid]
    assert layout(a) == layout(b)


def test_different_seeds_differ():
    layouts = {str([[[i.name for i in t.items] for t in r] for r in Game(s).world.grid]) for s in range(5)}
    assert len(layouts) > 1


def test_monster_pool_is_random_across_seeds():
    seen = {Game(s).monster.name for s in range(60)}
    assert len(MONSTER_NAMES) >= 5
    assert len(seen) >= 5


def test_at_least_five_weapons_placed():
    g = Game(3)
    weapons = [i for row in g.world.grid for t in row for i in t.items if i.kind == "weapon"]
    assert len(weapons) >= 5


def test_fog_of_war_and_map_command():
    g = Game(1)
    m = g.handle("map")
    assert "@" in m
    assert "V" not in m.split("\n")[1 + VILLAGE[1] + 1][4:]  # village not yet seen
    g.handle("north")
    assert "." in g.handle("map") or "f" in g.handle("map") or "~" in g.handle("map")


def test_movement_and_bounds():
    g = Game(1)
    assert "south" in g.handle("s").lower() or g.player.pos == (START[0], START[1] + 1)
    g2 = Game(1)
    for _ in range(3):
        g2.handle("south")
    assert g2.player.y == 15
    assert "end the world" in g2.handle("south")


def test_cannot_enter_haven_without_passing_gate():
    g = Game(1)
    g.player.x, g.player.y = GATE
    assert "shut" in g.handle("north")
    assert g.player.pos == GATE


def test_unknown_command_is_friendly():
    out = Game(1).handle("dance wildly")
    assert "don't know" in out and "help" in out


def test_take_equip_inventory():
    g = Game(1)
    tile = g.tile
    from safe_haven.items import WEAPONS
    tile.items.append(WEAPONS[0])
    assert "take the dagger" in g.handle("take dagger").lower()
    assert "wield" in g.handle("equip dagger")
    assert "(equipped)" in g.handle("inventory")
    assert g.player.damage_range == WEAPONS[0].dmg


def test_bell_is_on_the_hills_like_lykos_says():
    for seed in range(200):
        g = Game(seed)
        spot = next(t for row in g.world.grid for t in row
                    if any(i.kind == "bell" for i in t.items))
        assert spot.terrain == "hills", seed
