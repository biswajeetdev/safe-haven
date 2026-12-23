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
    # Lykos says he lost the bell "up on the hills", so move it to the empty
    # hills tile nearest its random spot. No extra rng draws: every other item
    # and the guards stay where the seed put them.
    bell_i = loose.index(SIDE_QUEST_ITEM)
    bx, by = spots[bell_i]
    taken = set(spots)
    hills = [(x, y) for (x, y) in world.free_tiles()
             if world.tile(x, y).terrain == "hills" and (x, y) not in taken]
    if world.tile(bx, by).terrain != "hills" and hills:
        spots[bell_i] = min(hills, key=lambda s: (abs(s[0] - bx) + abs(s[1] - by), s))
    for item, (x, y) in zip(loose, spots):
        world.tile(x, y).items.append(item)
