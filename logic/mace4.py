
import os
import subprocess

import re
from game.model import Board, Card
from logic.formalization import get_base_axioms, board_to_facts, build_mace4_input, ID_TO_RANK, ID_TO_SUIT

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

def _extract_table(output: str, func_name: str) -> list[int] | None:
    """Extract the 16-element flat table for rank(_,_) or suit(_,_) from Mace4 output."""
    pattern = rf"function\({func_name}\(_,_\),\s*\[([^\]]+)\]\)"
    match = re.search(pattern, output)
    if not match:
        return None
    numbers = re.findall(r"\d+", match.group(1))
    if len(numbers) != 16:
        return None
    return [int(n) for n in numbers]


def parse_model_to_board(output: str) -> Board | None:
    """Convert a Mace4 interpretation output string into a solved Board."""
    rank_table = _extract_table(output, "rank")
    suit_table = _extract_table(output, "suit")

    if rank_table is None or suit_table is None:
        return None

    solved = Board()
    for r in range(solved.SIZE):
        for c in range(solved.SIZE):
            idx = r * solved.SIZE + c
            card = Card(ID_TO_RANK[rank_table[idx]], ID_TO_SUIT[suit_table[idx]])
            solved.place_card(r, c, card)

    return solved


def get_hint(board: Board) -> tuple[tuple[int, int, Card] | None, str]:
    """
    Use Mace4 to find a valid completion of the current board and suggest
    a card for the first empty cell.

    Returns:
        ((row, col, card), message) -> Valid hint found.
        (None, message)             -> Board is full, invalid, or Mace4 failed.
    """
    # Check if there are any empty cells left
    empty_cells = [
        (r, c)
        for r in range(board.SIZE)
        for c in range(board.SIZE)
        if board.get_card(r, c) is None
    ]
    if not empty_cells:
        return None, "The board is already full!"

    output, msg = find_model(board)
    if output is None:
        return None, f"Cannot give a hint: {msg}"

    solved_board = parse_model_to_board(output)
    if solved_board is None:
        return None, "Could not parse the model returned by Mace4."

    # Pick the first empty cell and return the card Mace4 assigned to it
    r, c = empty_cells[0]
    suggested_card = solved_board.get_card(r, c)
    return (
        (r, c, suggested_card),
        f"Hint: Try placing {suggested_card} at row {r + 1}, col {c + 1}."
    )