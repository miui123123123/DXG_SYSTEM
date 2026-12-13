"""
Event Collector - Gathers every event from all engines
"""
import time
import threading
from collections import deque


class EventCollector:
    """Collects events from Frida, Scanner, Launcher, etc."""

    def __init__(self, quantum_state, max_queue=10000):
        self.state = quantum_state
        self.queue = deque(maxlen=max_queue)
        self.running = False
        self.thread = None
        self.count = 0

    def push(self, event):
        """Push an event"""
        event["_ts"] = time.time()
        self.queue.append(event)
        self.count += 1
        self._route(event)

    def _route(self, event):
        """Route to quantum state"""
        t = event.get("type")

        if t == "call":
            self.state.mark_function_called(
                event.get("name", "?"),
                event.get("address", ""),
            )
            self.state.update_heat(event.get("name", "?"))

        elif t == "click":
            vkey = event.get("vkey")
            recent = [e["name"] for e in list(self.state.functions_recent)[-5:]]
            self.state.mark_click(vkey, recent)

        elif t == "api":
            self.state.mark_api(
                event.get("dll", "?"),
                event.get("fn", "?"),
            )

        elif t == "ret":
            pass

    def drain(self, n=100):
        """Get the N most recent events"""
        return list(self.queue)[-n:]

    def clear(self):
        self.queue.clear()

    def stats(self):
        return {
            "total_events": self.count,
            "queued": len(self.queue),
        }
