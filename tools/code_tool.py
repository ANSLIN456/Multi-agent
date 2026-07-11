"""
Executes Python code in a separate subprocess so a crash or infinite loop
in generated code can't take down the main process.

This is NOT a hard security sandbox (it shares the host filesystem/network),
just isolation for reliability. Since you're running everything locally on
your own machine with a local model, that's an acceptable tradeoff for a
learning/portfolio project — but don't point this at untrusted input in a
public-facing deployment without adding a real sandbox (e.g. Docker, gVisor,
or a service like Piston).
"""

import subprocess
import sys
import tempfile
import os
from config import CODE_EXECUTION_TIMEOUT_SECONDS


def run_python_code(code: str) -> dict:
    """
    Writes `code` to a temp file and executes it with a timeout.
    Returns {"stdout": ..., "stderr": ..., "success": bool}
    """
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False, encoding="utf-8"
    ) as f:
        f.write(code)
        temp_path = f.name

    try:
        result = subprocess.run(
            [sys.executable, temp_path],
            capture_output=True,
            text=True,
            timeout=CODE_EXECUTION_TIMEOUT_SECONDS,
        )
        return {
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "success": result.returncode == 0,
        }
    except subprocess.TimeoutExpired:
        return {
            "stdout": "",
            "stderr": f"[execution timed out after {CODE_EXECUTION_TIMEOUT_SECONDS}s]",
            "success": False,
        }
    finally:
        os.unlink(temp_path)
