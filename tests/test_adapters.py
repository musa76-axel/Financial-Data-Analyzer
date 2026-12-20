from __future__ import annotations

import json
import pandas as pd

from src.adapters import cpp_bridge, r_bridge


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "period": ["2026-01", "2026-02"],
            "revenue": [100_000, 120_000],
            "expenses": [70_000, 80_000],
        }
    )


def test_r_bridge_missing_binary(monkeypatch) -> None:
    monkeypatch.setattr(r_bridge, "resolve_rscript_executable", lambda: None)
    result = r_bridge.run_r_diagnostics(_sample_df(), window=2)
    assert result["ok"] is False
    assert "Rscript" in result["message"]


def test_cpp_bridge_missing_binary(monkeypatch) -> None:
    monkeypatch.setattr(cpp_bridge, "resolve_cpp_binary", lambda: None)
    result = cpp_bridge.run_cpp_metrics(_sample_df())
    assert result["ok"] is False
    assert "C++ engine" in result["message"]


def test_r_bridge_success_and_cleanup(monkeypatch, tmp_path) -> None:
    script = tmp_path / "stats_summary.R"
    script.write_text("# stub", encoding="utf-8")
    monkeypatch.setattr(r_bridge, "R_SCRIPT_PATH", script)
    monkeypatch.setattr(r_bridge, "resolve_rscript_executable", lambda: "Rscript")

    def fake_run(cmd, capture_output, text, timeout, check):
        out_path = tmp_path / "ignored.json"
        # cmd layout: [rscript, script_path, input_csv, output_json, window]
        from pathlib import Path
        out_path = Path(cmd[3])
        out_path.write_text(json.dumps({"mean_revenue": 110000.0}), encoding="utf-8")

        class Proc:
            returncode = 0
            stdout = ""
            stderr = ""

        return Proc()

    monkeypatch.setattr(r_bridge.subprocess, "run", fake_run)
    result = r_bridge.run_r_diagnostics(_sample_df(), window=2)
    assert result["ok"] is True
    assert result["payload"]["mean_revenue"] == 110000.0


def test_cpp_bridge_invalid_json(monkeypatch, tmp_path) -> None:
    binary = tmp_path / "finscope_engine.exe"
    binary.write_text("", encoding="utf-8")
    monkeypatch.setattr(cpp_bridge, "resolve_cpp_binary", lambda: binary)

    def fake_run(cmd, capture_output, text, timeout, check):
        class Proc:
            returncode = 0
            stdout = "not-json"
            stderr = "warn: bad token"

        return Proc()

    monkeypatch.setattr(cpp_bridge.subprocess, "run", fake_run)
    result = cpp_bridge.run_cpp_metrics(_sample_df())
    assert result["ok"] is False
    assert "Invalid JSON" in result["message"]
