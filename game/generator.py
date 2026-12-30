
import random
import re

from game.model import Board, Card
from logic.formalization import ID_TO_RANK, ID_TO_SUIT
from logic.mace4 import find_model


DIFFICULTY_CLUES = {
    "easy": 8,     # 8 cards visible, 8 to place
    "medium": 6,   # 6 cards visible, 10 to place
    "hard": 4,     # 4 cards visible, 12 to place
}

def extract_function(output, name, arity):
    """Extract a function table from a Mace4 interpretation."""
    pattern = (
        r"function\(\s*"
        + re.escape(name)
        + r"\("
        + r"\s*,\s*".join([r"_"] * arity)
        + r"\)\s*,\s*\[([^\]]+)\]\s*\)"
    )

    match = re.search(pattern, output)

    if not match:
        raise ValueError(f"Missing function: {name}")

    return [
        int(value.strip())
        for value in match.group(1).split(",")
    ]





def solve_board(board):
    """Use Mace4 to obtain a complete valid board."""
    output, message = find_model(board)

    if output is None:
        return None, message

    try:
        ranks = extract_function(output, "rank", 2)
        suits = extract_function(output, "suit", 2)

        if len(ranks) != 16 or len(suits) != 16:
            raise ValueError("Invalid function table size.")

        solution = Board()

        for row in range(4):
            for col in range(4):
                index = row * 4 + col

                rank_id = ranks[index]
                suit_id = suits[index]

                card = Card(
                    ID_TO_RANK[rank_id],
                    ID_TO_SUIT[suit_id]
                )

                if not solution.place_card(row, col, card):
                    raise ValueError("Invalid generated card.")

        # Preserve every card supplied by the user.
        for row in range(4):
            for col in range(4):
                existing = board.get_card(row, col)
                if existing is not None:
                    if solution.get_card(row, col) != existing:
                        raise ValueError(
                            "Solution does not match the input board."
                        )

        return solution, "Solution generated with Mace4."

    except (ValueError, KeyError, IndexError) as error:
        return None, f"Could not parse Mace4 model: {error}"


def generate_puzzle(difficulty: str = "medium"):
    """Generate a puzzle by hiding cards from a Mace4 solution based on difficulty."""
    visible_cards = DIFFICULTY_CLUES.get(difficulty.lower(), 6)

    solution, message = solve_board(Board())
    if solution is None:
        return None, message

    puzzle = Board()
    positions = random.sample(
        [(r, c) for r in range(4) for c in range(4)],
        k=visible_cards
    )

    for row, col in positions:
        puzzle.place_card(row, col, solution.get_card(row, col))

    return puzzle, f"New {difficulty.capitalize()} puzzle generated ({visible_cards} clues)."