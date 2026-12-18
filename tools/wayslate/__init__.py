"""The Wayslate command-line tools."""
import sys

from .common import kit_root, tools_dir


def _ensure_runtime_paths() -> None:
    """Expose Wayslate's bundled runtime tools/modules without polluting site-packages."""
    for candidate in (kit_root(), tools_dir()):
        if candidate.is_dir():
            text = str(candidate)
            if text not in sys.path:
                sys.path.append(text)


_ensure_runtime_paths()
