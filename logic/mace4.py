
import os
import subprocess

from game.model import Board
from logic.formalization import get_base_axioms, board_to_facts

try:
    from logic.local_config import MACE4_PATH, USE_WSL
except ImportError:
    MACE4_PATH = "mace4"
    USE_WSL = False


INPUT_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "mace4_check.in"
)


def _get_command() -> list[str]:
    """Build the command used to execute Mace4."""
    if USE_WSL:
        return ["wsl", MACE4_PATH]

    return [MACE4_PATH]


def build_mace4_input(board: Board) -> str:
    """Generate the Mace4 input using the puzzle rules and placed cards."""

    axioms = get_base_axioms()
    facts = board_to_facts(board)

    return f"""assign(domain_size, 4).
assign(max_models, 1).
assign(max_seconds, 10).

formulas(assumptions).
{axioms}

{facts}
end_of_list.
"""


def check_consistency(board: Board) -> tuple[bool | None, str]:
    """
    Check whether the current board can be completed.

    Returns:
        True  - Mace4 found a valid model.
        False - Mace4 established that no valid model exists.
        None  - Execution error, timeout or inconclusive result.
    """

    # 1. Generate the logical input
    content = build_mace4_input(board)

    # 2. Save the input file
    with open(INPUT_FILE, "w", encoding="utf-8") as file:
        file.write(content)

    # 3. Execute Mace4
    try:
        result = subprocess.run(
            _get_command(),
            input=content,
            capture_output=True,
            text=True,
            timeout=15
        )

    except FileNotFoundError:
        return (
            None,
            "Mace4 or WSL was not found. Check local_config.py."
        )

    except subprocess.TimeoutExpired:
        return (
            None,
            "Mace4 timed out."
        )

    except OSError as error:
        return (
            None,
            f"Could not run Mace4: {error}"
        )

    # 4. Read Mace4 output
    output = result.stdout + "\n" + result.stderr
    output_lower = output.lower()

    # 5. A model was found
    if "interpretation(" in output_lower:
        return (
            True,
            "Mace4 found a valid completion for this board."
        )

    # 6. Mace4 detected an immediate contradiction
    if "unsatisfiability detected on input" in output_lower:
        return (
            False,
            "Invalid board! Mace4 detected a contradiction."
        )

    # 7. Check whether the search was interrupted
    if (
        "max_seconds" in output_lower
        and "exit (max_seconds)" in output_lower
    ) or "exit (max_seconds)" in output_lower:
        return (
            None,
            "Mace4 reached its time limit."
        )

    if (
        "fatal error" in output_lower
        or "input error" in output_lower
    ):
        return (
            None,
            "Mace4 reported an execution or input error."
        )

    # 8. Search exhausted without finding a model
    if (
        "exit (exhausted)" in output_lower
        and "current_models=0" in output_lower
    ):
        return (
            False,
            "No valid completion exists for this board."
        )

    # 9. Unexpected output
    return (
        None,
        f"Could not determine Mace4 result:\n{output[-1200:]}"
    )

def find_model(board: Board) -> tuple[str | None, str]:
    """Return the raw Mace4 model for a board, if one exists."""
    content = build_mace4_input(board)

    try:
        result = subprocess.run(
            _get_command(),
            input=content,
            capture_output=True,
            text=True,
            timeout=15
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return None, f"Could not run Mace4: {error}"

    output = result.stdout + "\n" + result.stderr

    if "interpretation(" in output.lower():
        return output, "Mace4 found a solution."

    if "unsatisfiability detected on input" in output.lower():
        return None, "The board contains a contradiction."

    if "exit (exhausted)" in output.lower():
        return None, "No valid completion was found."

    return None, "Mace4 did not return a usable model."
