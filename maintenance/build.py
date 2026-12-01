"""Rebuild and validate the static Cloudflare Pages release."""
from pathlib import Path
import subprocess
import sys


folder = Path(__file__).resolve().parent
for script in ('generate_pages.py', 'validate_data.py', 'check_links.py', 'check_production.py'):
    subprocess.run([sys.executable, '-B', str(folder / script)], check=True)
