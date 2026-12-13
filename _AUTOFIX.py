"""
DXG AutoFix - يُصلح main_window.py تلقائياً
"""
import sys
from pathlib import Path

def autofix():
    src = Path("src/gui_pro/main_window.py")
    if not src.exists():
        print("[X] main_window.py not found")
        return False
    
    content = src.read_text(encoding="utf-8")
    
    replacements = [
        ("self.key_extractor = KeyExtractor()", "self.key_extractor = None"),
        ("self.memory_streamer = MemoryStreamer()", "self.memory_streamer = None"),
        ("self.save_editor = SaveGameEditor()", "self.save_editor = None"),
        ("self.ai_namer = AINamer()", "self.ai_namer = None"),
        ("self.session_replay = SessionReplay()", "self.session_replay = None"),
        ("self.profiler = PerformanceProfiler()", "self.profiler = None"),
        ("self.asset_extractor = AssetExtractor()", "self.asset_extractor = None"),
        ("self.string_decryptor = StringDecryptor()", "self.string_decryptor = None"),
    ]
    
    changed = 0
    for old, new in replacements:
        if old in content:
            content = content.replace(old, new)
            changed += 1
    
    if changed > 0:
        src.write_text(content, encoding="utf-8")
        print(f"[OK] Fixed {changed} classes")
        
        import py_compile
        try:
            py_compile.compile(str(src), doraise=True)
            print("[OK] Syntax OK")
        except Exception as e:
            print(f"[X] {e}")
            return False
    
    # Mirror
    mirror = Path("gui_pro/main_window.py")
    if mirror.exists():
        mirror.write_text(content, encoding="utf-8")
        print("[OK] Mirror updated")
    
    return True

if __name__ == "__main__":
    sys.exit(0 if autofix() else 1)
