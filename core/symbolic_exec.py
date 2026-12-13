"""
Symbolic Execution - Angr-style (lightweight fallback)
"""
try:
    import angr
    import claripy
    HAS_ANGR = True
except ImportError:
    HAS_ANGR = False


class SymbolicExec:
    def __init__(self):
        self.project = None
        self.state = None

    def available(self):
        return HAS_ANGR

    def load_binary(self, path):
        if not HAS_ANGR:
            return {"error": "angr not installed"}
        try:
            self.project = angr.Project(path, auto_load_libs=False)
            return {"status": "loaded", "arch": str(self.project.arch)}
        except Exception as e:
            return {"error": str(e)}

    def find_reachability(self, target_addr, avoid_addrs=None, timeout=60):
        """Find if a target address is reachable"""
        if not self.project:
            return {"error": "no binary loaded"}
        try:
            state = self.project.factory.entry_state()
            simgr = self.project.factory.simulation_manager(state)
            simgr.explore(find=target_addr, avoid=avoid_addrs or [], timeout=timeout)
            if simgr.found:
                return {
                    "reachable": True,
                    "inputs": [str(s.posix.dumps(0)) for s in simgr.found[:5]],
                }
            return {"reachable": False}
        except Exception as e:
            return {"error": str(e)}

    def solve_input(self, target_addr, timeout=60):
        """Find input that reaches target"""
        if not self.project:
            return {"error": "no binary loaded"}
        try:
            state = self.project.factory.entry_state()
            simgr = self.project.factory.simulation_manager(state)
            simgr.explore(find=target_addr, timeout=timeout)
            if simgr.found:
                found = simgr.found[0]
                return {
                    "solved": True,
                    "input": repr(found.posix.dumps(0)),
                }
            return {"solved": False}
        except Exception as e:
            return {"error": str(e)}

    def symbolic_trace(self, addr, num_instructions=100):
        """Trace execution symbolically"""
        if not self.project:
            return {"error": "no binary"}
        try:
            state = self.project.factory.blank_state(addr=addr)
            simgr = self.project.factory.simulation_manager(state)
            simgr.step(num_inst=num_instructions)
            return {
                "states": len(simgr.active),
                "instructions": num_instructions,
            }
        except Exception as e:
            return {"error": str(e)}
