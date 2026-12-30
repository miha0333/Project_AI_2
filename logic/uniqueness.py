import os
import subprocess

from game.model import Board
from game.generator import solve_board
from logic.mace4 import build_mace4_input, _get_command

RANK_TO_ID = {"A": 0, "K": 1, "Q": 2, "J": 3}
SUIT_TO_ID = {"S": 0, "H": 1, "D": 2, "C": 3}

INPUT_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "uniqueness_check.in"
)


def build_uniqueness_input(board: Board, solution: Board) -> str:
    """
    Build a Mace4 input that excludes the first complete solution.
    """
    differences = []

    for row in range(Board.SIZE):
        for col in range(Board.SIZE):
            card = solution.cells[row][col]

            rank_id = RANK_TO_ID[card.rank]
            suit_id = SUIT_TO_ID[card.suit]

            differences.append(f"rank({row},{col}) != {rank_id}")
            differences.append(f"suit({row},{col}) != {suit_id}")

    exclusion = " | \n".join(differences) + "."

    content = build_mace4_input(board)

    return content.replace(
        "end_of_list.",
        f"\n% Exclude the first complete solution\n{exclusion}\nend_of_list.",
        1
    )


def check_uniqueness(board: Board) -> tuple[bool | None, str]:
    """
    Returns:
        True  - Exactly one solution exists.
        False - Multiple solutions exist.
        None  - No solution, error or inconclusive result.
    """

    #find the first solution
    solution, message = solve_board(board)

    if solution is None:
        return None, f"Cannot check uniqueness: {message}"

    #exclude that solution
    content = build_uniqueness_input(board, solution)

    with open(INPUT_FILE, "w", encoding="utf-8") as file:
        file.write(content)

    # search for another solution
    try:
        result = subprocess.run(
            _get_command(),
            input=content,
            capture_output=True,
            text=True,
            timeout=15
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return None, f"Mace4 execution error: {error}"

    output = (result.stdout + "\n" + result.stderr).lower()

    # another solution exists
    if "interpretation(" in output:
        return False, "Multiple solutions found."

    # search completed without finding another solution.
    if (
        "exit (exhausted)" in output
        and "current_models=0" in output
    ):
        return True, "The puzzle has a unique solution."

    if "unsatisfiability detected on input" in output:
        return True, "The puzzle has a unique solution."

    if "exit (max_seconds)" in output:
        return None, "Uniqueness check timed out."

    return None, "Could not determine whether the solution is unique."