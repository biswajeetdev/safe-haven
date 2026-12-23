"""Item definitions and random placement."""
from __future__ import annotations

from .entities import Item
from .monsters import Monster

WEAPONS = [
    Item("dagger", "weapon", dmg=(4, 7), desc="Short and quick."),
    Item("spear", "weapon", dmg=(6, 9), desc="Ash shaft, bronze head. Good reach."),
    Item("bronze sword", "weapon", dmg=(8, 12), desc="Heavy, dull-green, reliable."),
    Item("hunting bow", "weapon", dmg=(7, 11), desc="A hunter's bow with a quiver of arrows."),
    Item("hero's sword", "weapon", dmg=(12, 17), desc="An old blade that has not rusted in three hundred years."),
]

HEALS = [
    Item("honey cake", "heal", value=15, desc="Sticky and sweet."),
    Item("wheel of goat cheese", "heal", value=20, desc="Sharp, salty, filling."),
    Item("herb poultice", "heal", value=25, desc="Crushed herbs bound in linen."),
]

SIDE_QUEST_ITEM = Item("silver goat-bell", "bell", desc="A small bell, engraved with a goat.")
JEWEL = Item("sea-green jewel", "jewel", desc="A jewel the colour of deep water. Guards have been known to like these.")
WIZARD_SALVE = Item("healing salve", "heal", value=30, desc="The wizard's own recipe.")


def gold_purse(amount: int) -> Item:
    return Item("purse of gold", "gold", value=amount, desc=f"{amount} coins.")


def quest_items(monster: Monster) -> list[Item]:
    return [Item(n, "quest", desc=f"Needed to make the {monster.weakness_item}.")
            for n in monster.quest_items]


def weakness_item(monster: Monster) -> Item:
    return Item(monster.weakness_item, "weakness",
                desc=f"The beast's undoing. Use it in combat against {monster.name}.")


def scatter(world, rng, monster: Monster) -> None:
    """Drop every loose item on its own random tile."""
    loose = list(WEAPONS) + quest_items(monster) + list(HEALS) + [SIDE_QUEST_ITEM]
    loose += [gold_purse(rng.randint(10, 25)) for _ in range(5)]
    spots = rng.sample(world.free_tiles(), len(loose))
    for item, (x, y) in zip(loose, spots):
        world.tile(x, y).items.append(item)
