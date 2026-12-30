import os
import subprocess
from game.model import Board
from logic.formalization import build_prover9_input

try:
    from logic.local_config import PROVER9_PATH, USE_WSL
except ImportError:
    PROVER9_PATH = "prover9"
    USE_WSL = False

INPUT_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "check.in"
)


def _get_command(executable_path: str) -> list[str]:
    """Build the subprocess command depending on whether WSL is used."""
    if USE_WSL:
        return ["wsl", executable_path]
    return [executable_path]


def check_consistency(board: Board) -> tuple[bool | None, str]:
    """
    Use Prover9 to check if the current board leads to a logical contradiction.

    Returns:
        (True, message)  -> Board is consistent so far (no contradiction found).
        (False, message) -> Board is INVALID (Prover9 proved a contradiction).
        (None, message)  -> Error running Prover9 or timeout.
    """
    # 1. Build and save the .in file (keeps your deliverable updated too)
    in_content = build_prover9_input(board)
    os.makedirs(os.path.dirname(INPUT_FILE), exist_ok=True)
    with open(INPUT_FILE, "w", encoding="utf-8") as f:
        f.write(in_content)

    # 2. Run Prover9 (piping .in content directly to stdin)
    try:
        result = subprocess.run(
            _get_command(PROVER9_PATH),
            input=in_content,
            capture_output=True,
            text=True,
            timeout=10
        )
    except FileNotFoundError:
        return (
            None,
            "Prover9 executable (or WSL) not found. Check logic/local_config.py."
        )
    except subprocess.TimeoutExpired:
        return (None, "Prover9 timed out.")

    output = result.stdout

    # 3. Interpret the output
    if "THEOREM PROVED" in output:
        return (
            False,
            "Contradiction detected! Prover9 proved this board violates the rules."
        )

    if "SEARCH FAILED" in output or "MAX_SECONDS" in output:
        return (
            None,
            "Prover9 could not prove a contradiction."
        )

    return (
        None,
        f"Could not determine result from Prover9 output.\n{result.stderr}"
    )