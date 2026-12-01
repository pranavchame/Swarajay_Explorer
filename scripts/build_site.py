"""Keep the existing Cloudflare Pages build command available."""
from pathlib import Path
import runpy


runpy.run_path(str(Path(__file__).resolve().parents[1] / 'maintenance' / 'build.py'))
