"""
Behavior Model - Detects the current "state" of the game
idle / loading / playing / menu / fighting / paused
"""
import time
from collections import deque


class BehaviorModel:
    """Infers the game's current behavioral state"""

    STATES = ["idle", "loading", "playing", "menu", "fighting", "paused", "unknown"]

    def __init__(self, quantum_state):
        self.state = quantum_state
        self.current = "unknown"
        self.history = deque(maxlen=100)
        self.last_change = time.time()

    def infer(self):
        """Infer current state from signals"""
        now = time.time()
        recent = [e for e in self.state.functions_recent if now - self.state.start_time - e["ts"] < 5.0]
        click_rate = len([c for c in self.state.clicks
                          if now - self.state.start_time - c["ts"] < 5.0])
        api_rate = len([a for a in self.state.api_sequences
                        if now - self.state.start_time - a["ts"] < 5.0])

        new_state = "unknown"

        # Heuristics
        if not recent and click_rate == 0 and api_rate < 5:
            new_state = "idle"

        elif api_rate > 200:
            new_state = "loading"

        elif api_rate > 50 and click_rate < 5:
            new_state = "menu"

        elif click_rate > 5 and len(recent) > 20:
            new_state = "playing"

        elif click_rate > 10 and len(recent) > 50:
            new_state = "fighting"

        elif click_rate == 0 and api_rate > 10:
            new_state = "paused"

        else:
            new_state = "playing"

        if new_state != self.current:
            self.history.append({
                "ts": now - self.state.start_time,
                "from": self.current,
                "to": new_state,
            })
            self.last_change = now
            self.current = new_state

        return self.current

    def time_in_state(self):
        return time.time() - self.last_change

    def transitions(self):
        return list(self.history)

    def report(self):
        return {
            "current_state": self.current,
            "time_in_state": round(self.time_in_state(), 2),
            "transitions_count": len(self.history),
            "recent_transitions": list(self.history)[-10:],
        }
