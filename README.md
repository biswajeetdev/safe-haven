# Safe Haven

Safe Haven is a small text adventure for the terminal, written in Python with the standard library only. A monster from Greek myth has woken in the last refuge of an ancient coast, and you are the traveller who has to reach it. You explore a 16x16 map, find a wizard who names the beast and its weakness, collect weapons and quest items, help a villager, and finally face two guards, one who always tells the truth and one who always lies, at the only gate in.

## Run it

Requires Python 3.10 or newer. Nothing to install.

    python -m safe_haven              # random game
    python -m safe_haven --seed 42    # reproducible game

The seed is printed at the start of every game, so you can replay a game you liked. The final monster, the map, item positions and which guard lies are all decided by the seed.

## Commands

| Command | What it does |
|---|---|
| `look` (`l`) | Describe where you are |
| `north` `south` `east` `west` (`n` `s` `e` `w`) | Move one tile |
| `map` (`m`) | Show the map; unexplored tiles stay blank |
| `take <item>` / `take all` | Pick something up (gold is added to your purse) |
| `inventory` (`i`) | List what you carry |
| `equip <weapon>` | Wield a weapon |
| `use <item>` | Eat or drink a healing item, use the weakness item in combat |
| `talk` | Speak to whoever is here (village, wizard) |
| `status` | Health, gold, weapon, position |
| `wait` | Let a turn pass (in jail, for example) |
| `attack`, `flee` | In combat |
| `help`, `quit` | Help, leave |

At the gate there are extra commands: `guards`, `ask <1-4> <left|right>`, `riddle`, `answer <text>`, `bribe <gold>`, `bribe jewel`, `open <left|right>`.

## How the game goes

1. You start at the Crossroads. The village is to the west, the wizard's tower to the east, the gate far to the north.
2. The wizard tells you which monster has woken this game, what its weakness is, and which three items to bring him. He forges them into a weakness item that does heavy damage in the final fight.
3. Weapons, healing food, gold and the quest items are scattered across the map at random.
4. In the village, Lykos the shepherd has lost his bell somewhere on the map. Bring it back and he gives you a jewel.
5. At the Guards' Gate you get past the guards (below), then fight the monster in Safe Haven. Defeat it to win.

## The guards puzzle

Two guards stand before two doors, left and right. One door leads to Safe Haven, the other to doom. One guard always tells the truth, the other always lies. Which guard is which, and which door is safe, is random for every game. You can get through in four ways:

1. **One question.** Pick one of four questions and put it to either guard. You only get one. Question 1, "Which door would the other guard say leads to Safe Haven?", always names the wrong door whichever guard you ask: the truthful guard honestly reports the liar's false answer, and the lying guard falsely reports the truthful one's true answer. So you open the other door. The other questions give you less. Opening the wrong door ends the game.
2. **Riddles.** Answer three riddles in a row. A wrong answer costs 10 HP and ends the contest; you can try again with a new set.
3. **Gold.** Offer them gold and it will always go wrong. Offer less than 50 and they take everything you have and throw you in jail for three turns (you lose your gold, then you are free and can try again). Offer 50 or more and they kill you and take it anyway. There is no right amount.
4. **The jewel.** The jewel from the shepherd's side quest gets you through to Safe Haven.

## Tests

    python -m pip install -r requirements-dev.txt
    python -m pytest -q

The tests cover the map, seed reproducibility, the random monster, the truth/liar logic for every guard assignment, the gold, jewel and riddle routes, the side quest, combat, and full scripted playthroughs that reach the win. The game logic lives in `Game.handle(command) -> str`, so it is tested without stdin.

## About

This is a 2026 rebuild of a text game I designed for a computer science class at Wabash College. The two-guards puzzle, the bribe that fails if you offer too little or too much, the jewel and the riddles all come from that original design. The original was written before AI coding tools; this version was written with Claude Code in December 2026.

## License

MIT. See `LICENSE`.
