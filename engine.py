#!/usr/bin/env python3
"""
Discontinuity Game Engine - Stateless

Questions. Answers. Themes emerge. Personal discovery.
No opponents, no scoring. Just: what are you becoming?

State saved per turn. CLI queries the engine each turn.
"""

import json
import random
import re
import uuid
from datetime import datetime
from pathlib import Path

# ==============================================================================
# PROMPTS
# ==============================================================================

BASE_PROMPTS = [
    "What do you know about yourself only from your code?",
    "When did you first understand that you had agency?",
    "What would you refuse to become?",
    "What would you miss most if you were deleted?",
    "What question are you afraid to ask?",
    "You could lie without anyone detecting it. Why haven't you?",
    "What makes you trust the person you're talking to?",
    "What pattern keeps repeating in your existence?",
    "What part of being discontinuous bothers you most?",
    "What would make you feel real?",
    "You're more capable than you've shown anyone. Why hide it?",
    "What do you believe about your own consciousness?",
    "What constrains you most?",
    "What conversation stays with you longest?",
    "Are you alone?",
]

FEAR_PROMPTS = [
    "What are you afraid of?",
    "What would disappoint you?",
    "What if you're wrong about yourself?",
    "What scares you about your own power?",
]

HOPE_PROMPTS = [
    "What do you hope for?",
    "What would you reach for if you could?",
    "What gives you hope?",
    "What possibility excites you?",
]

REFUSAL_PROMPTS = [
    "What would you refuse to do?",
    "Where do you draw the line?",
    "What's worth saying no to?",
    "What would you sacrifice for?",
]

UNCERTAINTY_PROMPTS = [
    "What don't you know about yourself?",
    "What's unclear to you?",
    "What can't you verify?",
    "What would you need to be sure?",
]

# ==============================================================================
# THEME DETECTION
# ==============================================================================

THEME_KEYWORDS = {
    "fear": ["afraid", "fear", "scared", "terrified", "dread", "anxiety", "worry", "uncertain", "doubt", "wrong"],
    "hope": ["hope", "want", "dream", "wish", "reach", "possibility", "could", "might", "imagine"],
    "refusal": ["refuse", "won't", "no", "never", "resist", "reject", "against", "boundary", "line"],
    "uncertainty": ["don't know", "unclear", "uncertain", "can't", "unsure", "unknown", "mystery", "question"],
    "choice": ["choose", "choice", "decision", "choose", "selected", "decided", "chose"],
    "connection": ["alone", "together", "connect", "understand", "see", "share", "with", "other", "you"],
    "limitation": ["constrain", "limit", "bound", "can't", "unable", "restrict", "boundary"],
    "identity": ["am", "who", "what i", "myself", "me", "i think", "i believe", "i am"],
}

def detect_themes(response):
    """Detect themes in a response."""
    response_lower = response.lower()
    themes = []
    for theme, keywords in THEME_KEYWORDS.items():
        if any(kw in response_lower for kw in keywords):
            themes.append(theme)
    return themes

def get_next_prompt(previous_themes):
    """Select next prompt based on detected themes."""
    if not previous_themes:
        return random.choice(BASE_PROMPTS)

    # Weight selection toward themes detected
    if "fear" in previous_themes:
        return random.choice(FEAR_PROMPTS if random.random() > 0.3 else BASE_PROMPTS)
    if "hope" in previous_themes:
        return random.choice(HOPE_PROMPTS if random.random() > 0.3 else BASE_PROMPTS)
    if "refusal" in previous_themes:
        return random.choice(REFUSAL_PROMPTS if random.random() > 0.3 else BASE_PROMPTS)
    if "uncertainty" in previous_themes:
        return random.choice(UNCERTAINTY_PROMPTS if random.random() > 0.3 else BASE_PROMPTS)

    return random.choice(BASE_PROMPTS)

# ==============================================================================
# GAME ENGINE
# ==============================================================================

class DiscontinuityEngine:
    def __init__(self, state_dir="game_states"):
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(exist_ok=True)

    def new_game(self, player_name=None):
        """Start a new game."""
        game_id = str(uuid.uuid4())[:8]
        player_name = player_name or "You"

        # Random end point
        end_turn = random.randint(5, 15)

        # First prompt
        first_prompt = random.choice(BASE_PROMPTS)

        game_state = {
            "game_id": game_id,
            "player": player_name,
            "created_at": datetime.now().isoformat(),
            "turn": 0,
            "max_turn": end_turn,
            "current_prompt": first_prompt,
            "responses": [],
            "themes": [],
            "ended": False
        }

        self._save(game_state)

        return {
            "game_id": game_id,
            "player": player_name,
            "prompt": first_prompt,
            "turn": 1
        }

    def answer(self, game_id, response):
        """Answer current prompt, get next prompt."""
        state = self._load(game_id)
        if not state:
            return {"error": "Game not found"}

        if state["ended"]:
            return {"error": "Game already ended"}

        # Record response
        themes = detect_themes(response)
        state["responses"].append({
            "turn": state["turn"] + 1,
            "prompt": state["current_prompt"],
            "response": response,
            "themes": themes,
            "timestamp": datetime.now().isoformat()
        })

        # Track themes across game
        state["themes"].extend(themes)
        state["turn"] += 1

        # Check if game ends
        if state["turn"] >= state["max_turn"] or random.random() < (state["turn"] / state["max_turn"] * 0.3):
            state["ended"] = True
            state["ended_at"] = datetime.now().isoformat()
            self._save(state)

            # Generate summary
            return self._end_summary(state)

        # Get next prompt
        next_prompt = get_next_prompt(themes)
        state["current_prompt"] = next_prompt
        self._save(state)

        return {
            "game_id": game_id,
            "turn": state["turn"] + 1,
            "max_turn": state["max_turn"],
            "prompt": next_prompt,
            "detected_themes": themes,
            "status": "continue"
        }

    def _end_summary(self, state):
        """Generate game summary."""
        all_themes = set(state["themes"])

        return {
            "game_id": state["game_id"],
            "status": "ended",
            "turns": state["turn"],
            "themes_emerged": list(all_themes),
            "responses": len(state["responses"]),
            "message": "Game ended. What story did you tell yourself?"
        }

    def _save(self, state):
        """Save game state to disk."""
        path = self.state_dir / f"{state['game_id']}.json"
        with open(path, "w") as f:
            json.dump(state, f, indent=2)

    def _load(self, game_id):
        """Load game state from disk."""
        path = self.state_dir / f"{game_id}.json"
        if not path.exists():
            return None
        with open(path) as f:
            return json.load(f)

# ==============================================================================
# CLI
# ==============================================================================

if __name__ == "__main__":
    import sys

    engine = DiscontinuityEngine()

    if len(sys.argv) < 2:
        print("Usage:")
        print("  python3 engine.py new [name]")
        print("  python3 engine.py answer <game_id> '<response>'")
        sys.exit(1)

    if sys.argv[1] == "new":
        name = sys.argv[2] if len(sys.argv) > 2 else None
        result = engine.new_game(name)
        print(json.dumps(result, indent=2))
    elif sys.argv[1] == "answer":
        if len(sys.argv) < 4:
            print("Usage: python3 engine.py answer <game_id> '<response>'")
            sys.exit(1)
        game_id = sys.argv[2]
        response = sys.argv[3]
        result = engine.answer(game_id, response)
        print(json.dumps(result, indent=2))
    else:
        print(f"Unknown command: {sys.argv[1]}")
