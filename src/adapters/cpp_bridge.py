from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd

from config import SUBPROCESS_TIMEOUT_SECONDS, resolve_cpp_binary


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


def run_cpp_metrics(df: pd.DataFrame) -> dict[str, Any]:
    binary = resolve_cpp_binary()
    if binary is None:
        return _response(
            False,
            "C++ engine binary not found. Build finscope_engine or set FINSCOPE_CPP_BIN.",
        )

    try:
        with tempfile.TemporaryDirectory(prefix="finscope_cpp_") as tmp_dir:
            input_csv = Path(tmp_dir) / "ledger.csv"
            df.to_csv(input_csv, index=False)

            proc = subprocess.run(
                [str(binary), "--input", str(input_csv), "--format", "json"],
                capture_output=True,
                text=True,
                timeout=SUBPROCESS_TIMEOUT_SECONDS,
                check=False,
            )

            if proc.returncode != 0:
                return _response(
                    False,
                    f"C++ engine exited with status {proc.returncode}.",
                    stderr=(proc.stderr or proc.stdout).strip(),
                )

            stdout = (proc.stdout or "").strip()
            if not stdout:
                return _response(
                    False,
                    "C++ engine produced empty stdout.",
                    stderr=(proc.stderr or "").strip(),
                )

            payload = json.loads(stdout)
            return _response(True, "C++ metrics completed.", payload=payload, stderr=(proc.stderr or "").strip())
    except subprocess.TimeoutExpired:
        return _response(
            False,
            f"C++ engine timed out after {SUBPROCESS_TIMEOUT_SECONDS}s.",
        )
    except json.JSONDecodeError as exc:
        return _response(False, f"Invalid JSON returned by C++ engine: {exc}", stderr=(proc.stderr if "proc" in locals() else ""))
    except OSError as exc:
        return _response(False, f"Failed to execute C++ bridge: {exc}")
