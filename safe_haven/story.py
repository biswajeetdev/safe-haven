"""Story text and help."""

INTRO = """\
=== SAFE HAVEN ===

Long ago this coast was fed by the favour of the gods. That favour is gone.
Three nights past, the ground split beneath the old citadel of Safe Haven
and something woke that had slept since the age of heroes.
Its roar carries to every village on the shore. The harvests have failed.
The ships no longer sail. The last refuge of the land is now the lair of a beast.
You are a traveller who came ashore with a worn pack and a few days of food.
A wizard is said to live in a tower near the sea, and a village stands to the west.
The citadel lies to the far north, behind a gate watched by two guards.
Reach Safe Haven. End the monster.

Type 'help' for the list of commands."""

HELP = """\
Commands:
  look (l)                  describe where you are
  north / south / east / west   (or n / s / e / w)   move one tile
  map (m)                   show the map (unexplored tiles are blank)
  take <item> | take all    pick something up
  inventory (i)             list what you carry
  equip <weapon>            wield a weapon
  use <item>                eat, drink or use an item
  talk                      speak to whoever is here
  status                    show your health and gold
  wait                      let a turn pass (useful in jail)
  attack / flee             in combat: strike, or try to run
  quit                      leave the game

At the Guards' Gate:
  guards                    review your options
  ask <1-4> <left|right>    put one question to the left or right guard
  riddle / answer <text>    take on the guards' riddle contest
  bribe <gold> | bribe jewel
  open <left|right>         open a door"""

ELDER_FIRST = (
    'Elder Theron grips your arm. "A traveller, and on your own feet! Take this. '
    "It is ten coins, all I can spare. The guards at the gate are two, and "
    "one of them lies. Do not trust either one's word without thinking it through.\" "
    "(+10 gold)"
)
ELDER_AGAIN = 'Elder Theron nods. "The wizard knows what stirs in Safe Haven. Go to his tower."'

LYKOS_ASK = (
    'Lykos the shepherd wrings his hands. "My grandmother\'s silver goat-bell is gone. '
    "I lost it up on the hills when the roar started and the flock bolted. "
    "I cannot leave the village. If you find it, I have something that was in "
    'my family for three generations. A jewel. It is no use to a shepherd."'
)
LYKOS_WAITING = 'Lykos looks up hopefully. "Any sign of the bell? It is somewhere out there, on the map."'
LYKOS_REWARD = (
    'Lykos holds the bell to his ear and cries. "That is her voice!" He presses a '
    "sea-green jewel and a purse into your hands. \"Take it. May it open doors "
    'where gold cannot." (+ sea-green jewel, +25 gold)'
)
LYKOS_DONE = 'Lykos is feeding what is left of his flock. "Safe travels, friend."'

WIN = """\
The beast is dead.
Light comes back into the great hall of Safe Haven. Outside, for the first
time in days, the sea is quiet. The gates will open. The ships will sail.
You are the one who got through.

*** YOU WIN ***"""
