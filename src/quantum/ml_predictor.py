"""
ML Predictor - Predicts function names from behavior
Uses heuristic ML (no external model needed)
"""
import re
from collections import Counter


class MLPredictor:
    """Predicts function names based on patterns and behavior"""

    # Known API patterns → function roles
    PATTERNS = [
        # File I/O
        (r"CreateFile|ReadFile|WriteFile|fopen|fread|fwrite", "file_io"),
        (r"CloseHandle|fclose|Close", "close_handle"),

        # Memory
        (r"VirtualAlloc|VirtualFree|HeapAlloc|malloc|free|calloc", "memory_alloc"),
        (r"memcpy|memmove|memset", "memory_op"),
        (r"new|delete", "cpp_memory"),

        # Process/Thread
        (r"CreateProcess|ShellExecute|WinExec|system", "spawn_process"),
        (r"CreateThread|_beginthread", "create_thread"),
        (r"GetCurrentProcess|GetCurrentThread", "self_query"),

        # Network
        (r"send|recv|socket|connect|WSA", "network"),
        (r"gethostbyname|getaddrinfo|WSAStartup", "network_init"),

        # Crypto
        (r"Crypt|AES|DES|RSA|SHA|MD5|BCrypt", "crypto"),

        # Registry
        (r"RegOpenKey|RegQueryValue|RegSetValue|RegCloseKey", "registry"),

        # Window
        (r"CreateWindow|ShowWindow|MessageBox|DialogBox", "ui"),

        # Input
        (r"GetAsyncKeyState|GetKeyState|WM_KEY|WM_MOUSE", "input"),

        # Time
        (r"GetTickCount|QueryPerformanceCounter|timeGetTime", "timing"),

        # Math
        (r"sqrt|pow|sin|cos|tan|log", "math"),

        # String
        (r"strlen|strcmp|strcpy|strcat|sprintf|printf", "string"),
        (r"wcscmp|wcslen", "wstring"),

        # Logging
        (r"OutputDebugString|printf|puts|cout", "debug_output"),

        # Random
        (r"rand|srand|Random", "random"),

        # State
        (r"Save|Load|SaveGame|LoadGame", "save_load"),
    ]

    # Semantic tags for function bodies
    BODY_TAGS = {
        "loop_heavy": r"(jmp|jnz|jz)\s+0x[0-9a-f]+.*\1",
        "branchy": r"(cmp|test).*j[a-z]",
        "crypto_like": r"(xor|rol|ror|shl|shr).*(xor|rol|ror|shl|shr)",
        "string_heavy": r"(mov|lea).*\[.*rip.*\]",
        "math_heavy": r"(mul|div|imul|idiv|fdiv)",
        "stack_frame": r"push\s+r?bp|enter",
    }

    def __init__(self, quantum_state):
        self.state = quantum_state
        self.predictions = {}  # func_name -> prediction

    def predict_function(self, name, calls_into=None, calls_from=None, body_hex=""):
        """Predict what a function does"""
        predictions = []

        # 1. From name
        for pattern, role in self.PATTERNS:
            if re.search(pattern, name, re.IGNORECASE):
                predictions.append({
                    "role": role,
                    "confidence": 0.9,
                    "source": "name_pattern",
                })

        # 2. From call patterns (frequency)
        if calls_into and calls_into > 100:
            predictions.append({
                "role": "hot_function",
                "confidence": 0.7,
                "source": "frequency",
            })

        # 3. From API calls (which APIs does it call?)
        if calls_from:
            api_roles = self._infer_role_from_apis(calls_from)
            predictions.extend(api_roles)

        # 4. From body structure
        if body_hex:
            body_roles = self._infer_role_from_body(body_hex)
            predictions.extend(body_roles)

        # 5. Behavior: what does user click before this is called?
        click_roles = self._infer_from_clicks(name)
        predictions.extend(click_roles)

        # Merge and score
        merged = self._merge_predictions(predictions)
        if merged:
            best = max(merged, key=lambda x: x["confidence"])
            return best
        return {"role": "unknown", "confidence": 0.0, "source": "none"}

    def _infer_role_from_apis(self, called_apis):
        """Given APIs called by a function, infer its role"""
        predictions = []
        api_str = " ".join(called_apis)
        for pattern, role in self.PATTERNS:
            if re.search(pattern, api_str, re.IGNORECASE):
                predictions.append({
                    "role": f"wrapper_{role}",
                    "confidence": 0.6,
                    "source": "apis_called",
                })
        return predictions

    def _infer_role_from_body(self, body_hex):
        """Analyze body bytes"""
        predictions = []
        try:
            body_bytes = bytes.fromhex(body_hex)
            # Check for crypto patterns
            xor_count = body_bytes.count(0x30) + body_bytes.count(0x31) + \
                       body_bytes.count(0x32) + body_bytes.count(0x33) + \
                       body_bytes.count(0x34) + body_bytes.count(0x35)
            if xor_count > 10:
                predictions.append({
                    "role": "crypto_or_obfuscated",
                    "confidence": 0.75,
                    "source": "body_structure",
                })
            # Check for loops
            jmp_count = body_bytes.count(0xE9) + body_bytes.count(0xEB)
            if jmp_count > 5:
                predictions.append({
                    "role": "control_flow_heavy",
                    "confidence": 0.6,
                    "source": "body_structure",
                })
        except Exception:
            pass
        return predictions

    def _infer_from_clicks(self, func_name):
        """Which vkey usually precedes this function?"""
        predictions = []
        for vkey, funcs in self.state.click_to_func.items():
            if func_name in funcs:
                # Common keys
                key_map = {
                    0x01: "left_click", 0x02: "right_click",
                    0x41: "A", 0x44: "D", 0x53: "S", 0x57: "W",
                    0x20: "space", 0x0D: "enter", 0x1B: "escape",
                }
                key_name = key_map.get(vkey, f"vkey_{vkey}")
                predictions.append({
                    "role": f"triggered_by_{key_name}",
                    "confidence": 0.55,
                    "source": "user_behavior",
                })
                break
        return predictions

    def _merge_predictions(self, predictions):
        """Merge and boost similar predictions"""
        merged = {}
        for p in predictions:
            role = p["role"]
            if role in merged:
                merged[role]["confidence"] = min(0.99,
                    merged[role]["confidence"] + p["confidence"] * 0.3)
            else:
                merged[role] = dict(p)
        return list(merged.values())

    def predict_all(self, top_n=50):
        """Predict for top functions"""
        predictions = []
        for func_name, count in sorted(
            self.state.functions_called.items(),
            key=lambda x: -x[1]
        )[:top_n]:
            pred = self.predict_function(
                func_name,
                calls_into=count,
            )
            predictions.append({
                "function": func_name,
                "call_count": count,
                "prediction": pred,
            })
        self.predictions = predictions
        return predictions

    def report(self):
        return {
            "predictions_count": len(self.predictions),
            "predictions": self.predictions[:30],
        }
