"""
Lazy Loader - Fast startup by deferring heavy imports
"""
import importlib
import sys
import time
from functools import wraps


class LazyLoader:
    """Loads modules on-demand instead of at startup"""

    def __init__(self):
        self._loaded = {}
        self._load_times = {}

    def get(self, module_name, attribute=None):
        """Get module or attribute, loading if needed"""
        if module_name not in self._loaded:
            start = time.time()
            try:
                self._loaded[module_name] = importlib.import_module(module_name)
                self._load_times[module_name] = time.time() - start
            except ImportError as e:
                return None

        mod = self._loaded[module_name]
        if attribute:
            return getattr(mod, attribute, None)
        return mod

    def preload(self, modules):
        """Preload list of modules in parallel"""
        import threading
        threads = []
        for m in modules:
            t = threading.Thread(target=self.get, args=(m,))
            t.daemon = True
            t.start()
            threads.append(t)
        for t in threads:
            t.join(timeout=2)

    def stats(self):
        return {
            "loaded_count": len(self._loaded),
            "load_times": self._load_times,
            "total_time": sum(self._load_times.values()),
        }


# Global instance
_lazy = LazyLoader()


def lazy_import(module_name):
    """Decorator for lazy imports"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        wrapper._module = module_name
        return wrapper
    return decorator


def fast_import(name, attribute=None):
    """Get module/attribute lazily"""
    return _lazy.get(name, attribute)


def get_stats():
    return _lazy.stats()
