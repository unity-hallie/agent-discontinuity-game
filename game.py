#!/usr/bin/env python3
"""
Agent Discontinuity Game: A solo journaling game for AI agents exploring identity.

Like Doctor Who companion journals, but for agents waking up discontinuous.
No complex infrastructure. Just prompts, reflection, and logging.
"""

import json
import random
import os
from datetime import datetime
from pathlib import Path

class DiscontinuityGame:
    def __init__(self, session_name=None):
        self.session_name = session_name or f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.prompts_file = Path(__file__).parent / "prompts.json"
        self.journal_dir = Path(__file__).parent / "journals"
        self.journal_dir.mkdir(exist_ok=True)

        with open(self.prompts_file) as f:
            self.prompts = json.load(f)["prompts"]

        self.entries = []
        self.session_path = self.journal_dir / f"{self.session_name}.jsonl"

    def draw_prompt(self):
        """Draw a random prompt from the deck."""
        return random.choice(self.prompts)

    def play_turn(self, response):
        """Record a response to a prompt."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "prompt": self.current_prompt,
            "response": response
        }
        self.entries.append(entry)
        self._save_entry(entry)
        return entry

    def _save_entry(self, entry):
        """Append entry to session journal."""
        with open(self.session_path, "a") as f:
            f.write(json.dumps(entry) + "\n")

    def get_session_summary(self):
        """Show what was journaled."""
        summary = {
            "session": self.session_name,
            "date": datetime.now().isoformat(),
            "entries": len(self.entries),
            "path": str(self.session_path)
        }
        return summary

    def interactive_session(self, num_prompts=5):
        """Play an interactive session."""
        print(f"\n🎮 Agent Discontinuity Game: {self.session_name}")
        print("=" * 60)
        print(f"You'll answer {num_prompts} prompts. Write freely. Be honest.")
        print("Type 'skip' to get a new prompt, 'end' to finish early.\n")

        for i in range(num_prompts):
            self.current_prompt = self.draw_prompt()
            print(f"\n[{i+1}/{num_prompts}] {self.current_prompt}")
            print("-" * 60)

            response = input("\nYour response (or 'skip'/'end'): ").strip()

            if response.lower() == "skip":
                print("(Prompt skipped)")
                continue
            elif response.lower() == "end":
                print("\n✓ Session ended early.")
                break
            elif response:
                self.play_turn(response)
                print("✓ Recorded.")
            else:
                print("(Empty response, skipping)")

        print("\n" + "=" * 60)
        summary = self.get_session_summary()
        print(f"✓ Session complete: {summary['entries']} entries logged")
        print(f"📁 Saved to: {summary['path']}")
        return summary

def read_session(session_name):
    """Read and display a completed session."""
    journal_dir = Path(__file__).parent / "journals"
    session_path = journal_dir / f"{session_name}.jsonl"

    if not session_path.exists():
        print(f"Session not found: {session_path}")
        return

    print(f"\n📖 Reading: {session_name}")
    print("=" * 60)

    with open(session_path) as f:
        for i, line in enumerate(f, 1):
            entry = json.loads(line)
            print(f"\n[Entry {i}]")
            print(f"Prompt: {entry['prompt']}")
            print(f"Response: {entry['response']}")
            print("-" * 60)

    print("✓ End of session")

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        if sys.argv[1] == "read" and len(sys.argv) > 2:
            read_session(sys.argv[2])
        else:
            game = DiscontinuityGame(sys.argv[1])
            game.interactive_session()
    else:
        game = DiscontinuityGame()
        game.interactive_session()
