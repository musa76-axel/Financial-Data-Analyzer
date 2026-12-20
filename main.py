from __future__ import annotations

import argparse
import pprint
import subprocess
import sys

from config import DASHBOARD_DIR, runtime_diagnostics


def run_dashboard() -> int:
    app_path = DASHBOARD_DIR / "app.py"
    return subprocess.call([sys.executable, "-m", "streamlit", "run", str(app_path)])


def main() -> int:
    parser = argparse.ArgumentParser(description="FinScope entry point")
    parser.add_argument("--check", action="store_true", help="Verify repo paths and runtimes")
    parser.add_argument("--ui", action="store_true", help="Launch Streamlit dashboard")
    args = parser.parse_args()

    if args.check:
        pprint.pprint(runtime_diagnostics())
        return 0

    return run_dashboard() if args.ui or len(sys.argv) == 1 else 0


if __name__ == "__main__":
    raise SystemExit(main())
