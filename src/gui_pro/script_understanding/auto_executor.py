"""
Auto Executor - Executes scripts step by step with understanding
"""
import re
import time
from pathlib import Path
from typing import Dict, List, Optional

from .parser import ScriptParser


class AutoExecutor:
    """Execute scripts with deep understanding and live feedback"""

    def __init__(self, dxg_instance=None, gui_window=None):
        self.dxg = dxg_instance
        self.gui = gui_window
        self.parser = ScriptParser()
        self.execution_log = []

    def _log(self, msg):
        """Log to GUI"""
        self.execution_log.append(msg)
        if self.gui:
            try:
                self.gui.log(f"  {msg}")
            except Exception:
                print(f"  {msg}")
        else:
            print(f"  {msg}")

    def understand_and_run(self, code, filename=""):
        """
        1. Understand the script
        2. Show what it does
        3. Execute safely
        4. Save everything
        """
        self._log("═" * 50)
        self._log("Understanding script...")
        self._log("═" * 50)

        # 1. Parse
        intent = self.parser.parse(code, filename)

        self._log(f"📄 Name: {intent.name}")
        if intent.description:
            self._log(f"📝 Description: {intent.description[:100]}")
        self._log(f"⚡ Complexity: {intent.complexity}")
        self._log(f"🎯 Confidence: {intent.confidence:.0%}")

        if intent.apis_used:
            self._log(f"🔧 APIs used ({len(intent.apis_used)}):")
            for api in intent.apis_used[:10]:
                self._log(f"    • {api}")

        if intent.actions:
            self._log(f"🎬 Actions detected ({len(intent.actions)}):")
            for action in intent.actions:
                self._log(f"    • {action['description']} ({action['intent']})")

        if intent.side_effects:
            self._log(f"⚠ Side effects:")
            for effect in intent.side_effects:
                self._log(f"    • {effect}")

        self._log("")

        # 2. Show intent summary
        self._log("═" * 50)
        self._log("Script will:")
        self._log("═" * 50)

        for action in intent.actions:
            self._log(f"  → {action['description']}")

        if not intent.actions:
            self._log("  → Unknown action (generic script)")

        self._log("")
        self._log("═" * 50)
        self._log("Executing...")
        self._log("═" * 50)

        # 3. Execute
        try:
            from ..scripting.script_engine import ScriptEngine

            engine = ScriptEngine(self.dxg)
            result = engine.run_script(code, filename)

            return {
                "intent": intent,
                "result": result,
                "success": result.get("status") == "success",
            }

        except Exception as e:
            self._log(f"[X] Execution failed: {e}")
            return {
                "intent": intent,
                "result": {"status": "error", "error": str(e)},
                "success": False,
            }
