"""The input loop. All game logic lives in Game."""
from __future__ import annotations

import argparse

from .game import Game


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="safe_haven", description="Safe Haven: a text adventure.")
    parser.add_argument("--seed", type=int, default=None, help="seed for a reproducible game")
    args = parser.parse_args(argv)
    game = Game(args.seed)
    print(game.intro())
    while not game.over:
        try:
            line = input("\n> ")
        except (EOFError, KeyboardInterrupt):
            print("\nFarewell.")
            break
        print(game.handle(line))


if __name__ == "__main__":
    main()
