import os
import subprocess
from game.model import Board
from logic.formalization import build_prover9_input

PROVER9_WSL_PATH = "/home/mi/Prover9/LADR-2009-11A/bin/prover9"
INPUT_FILE = os.path.join("logic", "check.in")


def check_consistency(board: Board) -> tuple[bool | None, str]:
    """
    Use Prover9 (running inside WSL) to check if the current board
    leads to a logical contradiction.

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

    # 2. Run Prover9 via WSL, piping the .in content directly to stdin
    try:
        result = subprocess.run(
            ["wsl", PROVER9_WSL_PATH],
            input=in_content,
            capture_output=True,
            text=True,
            timeout=10
        )
    except FileNotFoundError:
        return (
            None,
            "WSL not found. Make sure Ubuntu/WSL is installed and accessible."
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
            True,
            "Board looks consistent so far (no contradiction proved)."
        )

    return (
        None,
        f"Could not determine result from Prover9 output.\n{result.stderr}"
    )