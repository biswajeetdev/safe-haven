"""The pool of monsters. One is chosen at random for every new game."""
from __future__ import annotations

from .entities import Monster

# (name, hp, attack, description, weakness item, weakness text, three quest items)
_POOL = [
    (
        "the Minotaur", 62, 10,
        "A bull-headed giant, born in the dark of the labyrinth, who has dragged "
        "its maze into the halls of Safe Haven.",
        "Thread of Ariadne",
        "It is lost without its maze. A thread spun in the old pattern ties it to a "
        "single path, and a beast on a path can be struck.",
        ("spindle of red wool", "bronze needle", "flask of lamp-oil"),
    ),
    (
        "Medusa", 50, 11,
        "A woman of stone-grey eyes and a crown of living snakes. Whoever meets her "
        "gaze is statue by the next breath.",
        "Mirror Shield",
        "Her gaze is her only real weapon. Show it back to her in polished bronze "
        "and it turns on its owner.",
        ("polished bronze disc", "jar of silver polish", "leather shield-grip"),
    ),
    (
        "the Lernaean Hydra", 70, 9,
        "A many-headed serpent that breathes poison. Cut one neck and two grow back.",
        "Cauterizing Brand",
        "The necks only regrow if they are left to bleed. Sear each stump with "
        "fire and they stay shut.",
        ("pitch-soaked torch", "flint stone", "bundle of dry reeds"),
    ),
    (
        "the Cyclops", 66, 12,
        "A one-eyed giant who tears pillars out of the ground and throws them "
        "like javelins.",
        "Draught of Dreams",
        "He is a drinker, and he is not wise about what he drinks. A heavy "
        "sleeping draught, sweetened, will drop him where he stands.",
        ("poppy resin", "jug of black wine", "jar of thyme syrup"),
    ),
    (
        "the Chimera", 60, 10,
        "Lion in front, goat in the middle, serpent behind, and fire in all three "
        "throats.",
        "Leaden Bolt",
        "Its own fire is its end. A lump of lead on a shaft, driven into the "
        "throat, melts and chokes it.",
        ("lump of lead", "ash-wood shaft", "eagle feather"),
    ),
    (
        "the Sphinx", 56, 11,
        "A winged lion with a woman's face, who has set herself in the great "
        "hall and devours those who fail her questions.",
        "Seal of Silence",
        "She lives on the questions she asks. A seal of wax and wool over her "
        "mouth leaves her nothing to say and no strength to fight.",
        ("block of beeswax", "hank of black wool", "bronze signet ring"),
    ),
]

MONSTER_NAMES = tuple(p[0] for p in _POOL)


def make_monster(rng) -> Monster:
    name, hp, atk, desc, weak, weak_text, items = rng.choice(_POOL)
    return Monster(name, hp, hp, atk, desc, weak, weak_text, items)
