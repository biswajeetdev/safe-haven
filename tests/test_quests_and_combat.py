from safe_haven import Game
from safe_haven.items import JEWEL
from safe_haven.world import VILLAGE, WIZARD


def test_wizard_reveals_monster_and_weakness_and_quest():
    g = Game(5)
    g.player.x, g.player.y = WIZARD
    out = g.handle("talk")
    assert g.monster.name in out and g.monster.weakness_item in out
    for item in g.monster.quest_items:
        assert item in out
    assert g.wizard_met


def test_wizard_forges_weakness_item_from_three_items():
    from safe_haven.items import quest_items
    g = Game(5)
    g.player.x, g.player.y = WIZARD
    g.handle("talk")
    g.player.inventory.extend(quest_items(g.monster))
    g.handle("talk")
    names = [i.name for i in g.player.inventory]
    assert g.monster.weakness_item in names
    assert not any(n in names for n in g.monster.quest_items)


def test_side_quest_gives_the_jewel():
    g = Game(5)
    g.player.x, g.player.y = VILLAGE
    assert "bell" in g.handle("talk")
    assert not any(i.kind == "jewel" for i in g.player.inventory)
    bell = next(i for row in g.world.grid for t in row for i in t.items if i.kind == "bell")
    g.player.inventory.append(bell)
    gold = g.player.gold
    out = g.handle("talk")
    assert any(i.name == JEWEL.name for i in g.player.inventory)
    assert g.player.gold == gold + 25 and "jewel" in out
    assert not any(i.kind == "bell" for i in g.player.inventory)


def test_combat_attack_and_fists():
    g = Game(5)
    g.combat_started = True
    from safe_haven.combat import Combat
    g.combat = Combat(g.player, g.monster, g.rng)
    hp = g.monster.hp
    g.handle("attack")
    assert g.monster.hp < hp
    assert "can't walk away" in g.handle("north")


def test_heal_item_restores_hp():
    from safe_haven.items import HEALS
    g = Game(5)
    g.player.hp = 20
    g.player.inventory.append(HEALS[0])
    g.handle("use honey cake")
    assert g.player.hp == 35


def test_weakness_item_only_in_combat():
    from safe_haven.items import weakness_item
    g = Game(5)
    g.player.inventory.append(weakness_item(g.monster))
    assert "Save it" in g.handle("use " + g.monster.weakness_item)


def test_player_can_lose_in_combat():
    from safe_haven.combat import Combat
    g = Game(5)
    g.player.hp = 1
    g.combat = Combat(g.player, g.monster, g.rng)
    for _ in range(5):
        if g.over:
            break
        g.handle("attack")
    assert g.over and not g.won


def test_flee_returns_to_gate():
    from safe_haven.combat import Combat
    from safe_haven.world import GATE
    g = Game(5)
    g.player.hp = 1000
    g.player.x, g.player.y = (8, 1)
    g.combat = Combat(g.player, g.monster, g.rng)
    for _ in range(40):
        g.handle("flee")
        if g.combat is None:
            break
    assert g.combat is None and g.player.pos == GATE


def test_quit():
    g = Game(1)
    g.handle("quit")
    assert g.over


def test_heal_at_full_hp_keeps_the_item():
    from safe_haven.items import HEALS
    g = Game(5)
    g.player.inventory.append(HEALS[0])
    out = g.handle("use honey cake")
    assert "full health" in out and HEALS[0] in g.player.inventory


def test_reequipping_same_weapon_in_combat_gives_no_free_hit():
    from safe_haven.combat import Combat
    from safe_haven.items import WEAPONS
    g = Game(5)
    g.player.inventory.append(WEAPONS[0])
    g.handle("equip dagger")
    g.combat = Combat(g.player, g.monster, g.rng)
    hp = g.player.hp
    out = g.handle("equip dagger")
    assert "already holding" in out and g.player.hp == hp


def test_lykos_rewards_on_first_talk_if_you_already_have_the_bell():
    from safe_haven.items import SIDE_QUEST_ITEM
    g = Game(5)
    g.player.x, g.player.y = VILLAGE
    g.player.inventory.append(SIDE_QUEST_ITEM)
    out = g.handle("talk")
    assert any(i.name == JEWEL.name for i in g.player.inventory)
    assert g.lykos_state == "done" and "jewel" in out


def test_wizard_forges_on_first_talk_if_you_already_have_all_three():
    from safe_haven.items import quest_items
    g = Game(5)
    g.player.x, g.player.y = WIZARD
    g.player.inventory.extend(quest_items(g.monster))
    out = g.handle("talk")
    assert g.forged and g.monster.weakness_item in [i.name for i in g.player.inventory]
    assert "Bring me three things" in out  # the briefing still plays


def test_typo_in_jail_does_not_use_a_turn():
    g = Game(5)
    g.jail_turns = 3
    out = g.handle("fluffle")
    assert "don't know" in out and g.jail_turns == 3
    g.handle("wait")
    assert g.jail_turns == 2
