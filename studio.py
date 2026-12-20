"""Run the standalone director skill from a checkout, keeping relative paths intact."""
from pathlib import Path
import runpy
import sys


if __name__ == "__main__":
    tools = Path(__file__).resolve().parent / "skills" / "direct-music-video" / "scripts"
    sys.path.insert(0,str(tools))
    runpy.run_path(str(tools / "mv.py"), run_name="__main__")
