"""
Code Injector - Auto-injects Frida scripts for analysis
"""
import time
from pathlib import Path


class CodeInjector:
    """Injects analysis hooks automatically"""

    def __init__(self, frida_engine, console=None):
        self.frida = frida_engine
        self.console = console
        self.injected = []
        self.events = []

    def _log(self, msg):
        if self.console:
            self.console.print(msg)
        else:
            print(msg)

    def inject_all(self, module_name, target_pid):
        """
        Inject everything:
        - Source extractor (all functions)
        - API tracer
        - Crypto hook
        - Network hook
        - Click logger
        - Anti-debug bypass
        """
        if not self.frida.session:
            self._log("[INJECT] Frida not attached")
            return {"error": "not attached"}

        results = {}

        # 1. Anti-debug bypass FIRST (so other hooks work)
        try:
            self.frida.load_hook("anti_debug_bypass.js", {})
            results["anti_debug"] = "OK"
            self._log("[INJECT] Anti-debug bypass ✓")
        except Exception as e:
            results["anti_debug"] = str(e)

        # 2. API tracer
        try:
            self.frida.load_hook("api_tracer.js", {})
            results["api_tracer"] = "OK"
            self._log("[INJECT] API tracer ✓")
        except Exception as e:
            results["api_tracer"] = str(e)

        # 3. Crypto
        try:
            self.frida.load_hook("crypto_hook.js", {})
            results["crypto"] = "OK"
            self._log("[INJECT] Crypto hook ✓")
        except Exception as e:
            results["crypto"] = str(e)

        # 4. Network
        try:
            self.frida.load_hook("network_hook.js", {})
            results["network"] = "OK"
            self._log("[INJECT] Network hook ✓")
        except Exception as e:
            results["network"] = str(e)

        # 5. Clicks
        try:
            self.frida.load_hook("click_logger.js", {})
            results["click_logger"] = "OK"
            self._log("[INJECT] Click logger ✓")
        except Exception as e:
            results["click_logger"] = str(e)

        # 6. Source extractor (heavy - last)
        try:
            self.frida.load_hook("source_extractor.js",
                                 {"MODULE": module_name, "ADDRESS": ""})
            results["source_extractor"] = "OK"
            self._log("[INJECT] Source extractor ✓")
        except Exception as e:
            results["source_extractor"] = str(e)

        self.injected.append({
            "ts": time.time(),
            "module": module_name,
            "results": results,
        })

        return results

    def inject_custom(self, script_code, name="custom"):
        """Inject a custom script"""
        if not self.frida.session:
            return {"error": "not attached"}
        try:
            script = self.frida.session.create_script(script_code)
            script.on("message", lambda m, d: self.events.append(m))
            script.load()
            self.frida.scripts.append(script)
            self._log(f"[INJECT] Custom '{name}' ✓")
            return {"status": "OK"}
        except Exception as e:
            return {"error": str(e)}

    def inject_memory_reader(self, addr, size=64):
        """Inject a memory reader that dumps hex"""
        code = f'''
        rpc.exports = {{
            read: function() {{
                try {{
                    const data = ptr("{hex(addr)}").readByteArray({size});
                    return Array.from(new Uint8Array(data)).map(b =>
                        b.toString(16).padStart(2, "0")).join(" ");
                }} catch (e) {{
                    return "error: " + e.message;
                }}
            }}
        }};
        '''
        return self.inject_custom(code, f"read_{addr:x}")

    def report(self):
        return {
            "total_injections": len(self.injected),
            "details": self.injected,
            "events": len(self.events),
        }
