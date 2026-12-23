"""NPC conversations. Functions take the Game and return text."""
from __future__ import annotations

from . import story
from .items import JEWEL, WIZARD_SALVE, weakness_item


def elder(game) -> str:
    if not game.elder_paid:
        game.elder_paid = True
        game.player.gold += 10
        return story.ELDER_FIRST
    return story.ELDER_AGAIN


def lykos(game) -> str:
    p = game.player
    if game.lykos_state == "done":
        return story.LYKOS_DONE
    intro = ""
    if game.lykos_state == "new":
        game.lykos_state = "asked"
        intro = story.LYKOS_ASK
    bell = next((i for i in p.inventory if i.kind == "bell"), None)
    if bell is None:
        return intro or story.LYKOS_WAITING
    p.inventory.remove(bell)
    p.inventory.append(JEWEL)
    p.gold += 25
    game.lykos_state = "done"
    if intro:
        return intro + '\n\nYou hold out the silver bell you found. Lykos stares at it.\n' + story.LYKOS_REWARD
    return story.LYKOS_REWARD


def village(game) -> str:
    return elder(game) + "\n\n" + lykos(game)


def wizard(game) -> str:
    m = game.monster
    p = game.player
    intro = ""
    if not game.wizard_met:
        game.wizard_met = True
        p.inventory.append(WIZARD_SALVE)
        items = ", ".join(m.quest_items)
        intro = (
            f'The wizard Kallias studies you over his spectacles. "So. It is {m.name} that has woken."\n'
            f"{m.desc}\n\n"
            f'"{m.weakness_text}"\n\n'
            f'"Bring me three things: {items}. I will make the {m.weakness_item} from them. '
            f"They lie somewhere out in the land. Weapons do too. You will need one. "
            f'And take this salve."\n(+ healing salve)\n\n'
            '"One last thing. Gold means nothing to the guards, and the guards mean '
            'little to anyone who thinks before speaking."'
        )
    if game.forged:
        return f'Kallias nods. "You have the {m.weakness_item}. Use it in combat against the beast. Go."'
    held = {i.name for i in p.inventory}
    missing = [n for n in m.quest_items if n not in held]
    if not missing:
        for n in m.quest_items:
            p.inventory.remove(next(i for i in p.inventory if i.name == n))
        p.inventory.append(weakness_item(m))
        game.forged = True
        forged = (f"Kallias turns your three finds over in his hands, mutters, and the "
                  f"blue light flares. He gives you the {m.weakness_item}.\n(+ {m.weakness_item})")
        return intro + "\n\n" + forged if intro else forged
    if intro:
        return intro
    return ('Kallias taps the table. "Still missing: ' + ", ".join(missing) + '."')
