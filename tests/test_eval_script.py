from pathlib import Path
import subprocess
import sys


def test_eval_script_runs_successfully():
    result = subprocess.run(
        [sys.executable, "scripts/run_eval.py"],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "evaluation_complete" in result.stdout
