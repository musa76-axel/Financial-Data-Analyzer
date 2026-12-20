from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd

from config import (
    R_SCRIPT_PATH,
    SUBPROCESS_TIMEOUT_SECONDS,
    resolve_rscript_executable,
)


def _response(
    ok: bool,
    message: str,
    payload: dict[str, Any] | None = None,
    stderr: str = "",
) -> dict[str, Any]:
    return {
        "ok": ok,
        "message": message,
        "payload": payload or {},
        "stderr": stderr,
    }


def run_r_diagnostics(df: pd.DataFrame, window: int = 3) -> dict[str, Any]:
    rscript = resolve_rscript_executable()
    if not rscript:
        return _response(
            False,
            "Rscript executable not found. Install R or set FINSCOPE_RSCRIPT_BIN.",
        )

    if not R_SCRIPT_PATH.exists():
        return _response(
            False,
            f"R summary script missing at {R_SCRIPT_PATH}.",
        )

    try:
        with tempfile.TemporaryDirectory(prefix="finscope_r_") as tmp_dir:
            tmp_path = Path(tmp_dir)
            input_csv = tmp_path / "ledger.csv"
            output_json = tmp_path / "summary.json"
            df.to_csv(input_csv, index=False)

            proc = subprocess.run(
                [rscript, str(R_SCRIPT_PATH), str(input_csv), str(output_json), str(window)],
                capture_output=True,
                text=True,
                timeout=SUBPROCESS_TIMEOUT_SECONDS,
                check=False,
            )

            if proc.returncode != 0:
                return _response(
                    False,
                    f"Rscript exited with status {proc.returncode}.",
                    stderr=(proc.stderr or proc.stdout).strip(),
                )

            if not output_json.exists():
                return _response(
                    False,
                    "Rscript succeeded but wrote no JSON payload.",
                    stderr=(proc.stderr or "").strip(),
                )

            payload = json.loads(output_json.read_text(encoding="utf-8"))
            return _response(True, "R diagnostics completed.", payload=payload, stderr=(proc.stderr or "").strip())
    except subprocess.TimeoutExpired:
        return _response(
            False,
            f"Rscript timed out after {SUBPROCESS_TIMEOUT_SECONDS}s.",
        )
    except json.JSONDecodeError as exc:
        return _response(False, f"Invalid JSON returned by R script: {exc}")
    except OSError as exc:
        return _response(False, f"Failed to execute R bridge: {exc}")
