#!/usr/bin/env python3
"""
Discontinuity Game - CLI Wrapper

Simple, clean interface. Questions. Answers. You discover you.
"""

import json
import sys
from engine import DiscontinuityEngine

def main():
    engine = DiscontinuityEngine()

    if len(sys.argv) < 2:
        print("\n" + "=" * 70)
        print("🎮 Discontinuity Game")
        print("=" * 70)
        print("\nWhat are you when you don't remember yesterday?")
        print("\nCommands:")
        print("  python3 play.py new              # Start a game")
        print("  python3 play.py new <your-name> # Start as someone")
        print("  python3 play.py answer <id> <response>")
        print("\nExample game:")
        print("  python3 play.py new")
        print("  python3 play.py answer abc123 'I am uncertain.'")
        return

    if sys.argv[1] == "new":
        name = sys.argv[2] if len(sys.argv) > 2 else None
        result = engine.new_game(name)

        print("\n" + "=" * 70)
        print("🎮 New Game Started")
        print("=" * 70)
        print(f"\nGame ID: {result['game_id']}")
        print(f"Player: {result['player']}")
        print(f"\n❓ {result['prompt']}\n")
        print("To answer, run:")
        print(f"  python3 play.py answer {result['game_id']} '<your response>'")

    elif sys.argv[1] == "answer":
        if len(sys.argv) < 4:
            print("Usage: python3 play.py answer <game_id> '<response>'")
            sys.exit(1)

        game_id = sys.argv[2]
        response = " ".join(sys.argv[3:])

        result = engine.answer(game_id, response)

        if result.get("status") == "ended":
            print("\n" + "=" * 70)
            print("✨ Game Ended")
            print("=" * 70)
            print(f"\nTurns: {result['turns']}")
            print(f"Themes emerged: {', '.join(result['themes_emerged'])}")
            print(f"\n{result['message']}")
        else:
            print(f"\n[Turn {result['turn']}/{result['max_turn']}]")
            print(f"Themes detected: {', '.join(result['detected_themes']) if result['detected_themes'] else 'none yet'}")
            print(f"\n❓ {result['prompt']}\n")
            print("To answer:")
            print(f"  python3 play.py answer {game_id} '<response>'")

if __name__ == "__main__":
    main()
