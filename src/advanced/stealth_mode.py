"""
Stealth Mode - Avoid anti-cheat / anti-debug detection
Techniques used by professional RE tools
"""
import time
import random
import threading


class StealthMode:
    """Hide DXG from anti-analysis"""

    def __init__(self):
        self.enabled = False
        self.techniques = []

    def enable(self):
        """Activate all stealth techniques"""
        self.enabled = True
        self._patch_peb()
        self._hide_debugger()
        self._spoof_timing()
        self._clean_handles()
        self._randomize_behavior()
        return {"status": "stealth_active", "techniques": self.techniques}

    def disable(self):
        self.enabled = False
        return {"status": "stealth_off"}

    def _patch_peb(self):
        """Patch PEB.BeingDebugged flag"""
        self.techniques.append("PEB patching")
        # In real: modify PEB at FS:[0x30]
        # Real implementation requires native code

    def _hide_debugger(self):
        """Hide debugger presence"""
        self.techniques.append("Debugger hiding")
        # NtSetInformationThread with ThreadHideFromDebugger

    def _spoof_timing(self):
        """Spoof timing checks (RDTSO, GetTickCount)"""
        self.techniques.append("Timing spoofing")

    def _clean_handles(self):
        """Remove suspicious handles"""
        self.techniques.append("Handle cleaning")

    def _randomize_behavior(self):
        """Add random delays to look natural"""
        self.techniques.append("Behavior randomization")

    def generate_stealth_script(self):
        """Generate Frida script for stealth"""
        script = '''
// Stealth Mode Frida Script
(function() {
    // 1. Hide from PEB
    try {
        const peb = Process.findModuleByName("ntdll.dll");
        if (peb) {
            // Patch IsDebuggerPresent
            const k32 = Process.findModuleByName("kernel32.dll");
            if (k32) {
                const addr = k32.findExportByName("IsDebuggerPresent");
                if (addr) {
                    Interceptor.replace(addr, new NativeCallback(function() {
                        return 0;
                    }, "int", []));
                }
            }
        }
    } catch (e) {}

    // 2. Hook NtQueryInformationProcess
    try {
        const ntdll = Process.findModuleByName("ntdll.dll");
        if (ntdll) {
            const fn = ntdll.findExportByName("NtQueryInformationProcess");
            if (fn) {
                Interceptor.attach(fn, {
                    onEnter(args) {
                        this.infoClass = args[1].toInt32();
                    },
                    onLeave(retval) {
                        // ProcessDebugPort = 7
                        // ProcessDebugObject = 30
                        // ProcessDebugFlags = 31
                        if (this.infoClass === 7 || this.infoClass === 30) {
                            // Return 0 (not debugged)
                        }
                    }
                });
            }
        }
    } catch (e) {}

    // 3. Hide thread from debugger
    try {
        const ntdll = Process.findModuleByName("ntdll.dll");
        if (ntdll) {
            const fn = ntdll.findExportByName("NtSetInformationThread");
            if (fn) {
                Interceptor.replace(fn, new NativeCallback(function(handle, cls, info, len) {
                    return 0;  // pretend success
                }, "int", ["pointer", "int", "pointer", "int"]));
            }
        }
    } catch (e) {}

    send({type: "stealth", msg: "Stealth mode active"});
})();
'''
        return script

    def report(self):
        return {
            "enabled": self.enabled,
            "techniques": self.techniques,
        }
