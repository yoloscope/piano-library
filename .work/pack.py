"""Compatibility entry point. Build current players without overwriting the v1 archive."""
from pathlib import Path
import runpy
import sys

if __name__ == '__main__':
    library = Path(__file__).resolve().parents[1] / 'library'
    sys.path.insert(0, str(library))
    runpy.run_path(str(library / 'build.py'), run_name='__main__')
