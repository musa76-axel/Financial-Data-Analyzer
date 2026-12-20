from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

ROOT_DIR: Path = Path(__file__).resolve().parent
DATA_DIR: Path = ROOT_DIR / "data"
REPORTS_DIR: Path = ROOT_DIR / "reports"
SRC_DIR: Path = ROOT_DIR / "src"
DASHBOARD_DIR: Path = ROOT_DIR / "dashboard"
TESTS_DIR: Path = ROOT_DIR / "tests"
BUILD_DIR: Path = ROOT_DIR / "build"

DEFAULT_CURRENCY: str = os.getenv("FINSCOPE_CURRENCY", "ZAR").upper()
SUPPORTED_CURRENCIES: tuple[str, ...] = ("ZAR", "USD", "EUR")
REQUIRED_LEDGER_COLUMNS: tuple[str, ...] = ("period", "revenue", "expenses")
DEFAULT_ROLLING_WINDOW: int = int(os.getenv("FINSCOPE_ROLLING_WINDOW", "3"))

SUBPROCESS_TIMEOUT_SECONDS: int = int(os.getenv("FINSCOPE_TIMEOUT_SECONDS", "60"))
R_SCRIPT_PATH: Path = Path(
    os.getenv("FINSCOPE_R_SCRIPT", str(SRC_DIR / "r" / "stats_summary.R"))
)


def resolve_rscript_executable() -> str | None:
    override = os.getenv("FINSCOPE_RSCRIPT_BIN")
    if override:
        return override if Path(override).exists() else None
    return shutil.which("Rscript")


def resolve_cpp_binary() -> Path | None:
    override = os.getenv("FINSCOPE_CPP_BIN")
    if override:
        candidate = Path(override)
        return candidate if candidate.exists() else None

    exe_name = "finscope_engine.exe" if sys.platform.startswith("win") else "finscope_engine"
    candidates = (
        BUILD_DIR / exe_name,
        BUILD_DIR / "Release" / exe_name,
        SRC_DIR / "cpp" / "build" / exe_name,
    )
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def runtime_diagnostics() -> dict[str, object]:
    rscript_bin = resolve_rscript_executable()
    cpp_bin = resolve_cpp_binary()
    return {
        "root_dir": str(ROOT_DIR),
        "dirs": {
            "data": DATA_DIR.exists(),
            "reports": REPORTS_DIR.exists(),
            "src": SRC_DIR.exists(),
            "dashboard": DASHBOARD_DIR.exists(),
            "tests": TESTS_DIR.exists(),
        },
        "rscript_found": rscript_bin is not None,
        "rscript_path": rscript_bin,
        "r_script_exists": R_SCRIPT_PATH.exists(),
        "cpp_binary_found": cpp_bin is not None,
        "cpp_binary_path": str(cpp_bin) if cpp_bin else None,
    }
