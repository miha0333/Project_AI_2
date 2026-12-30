from game.model import Board
from game.generator import solve_board
from logic.uniqueness import check_uniqueness

# Generate a complete valid board
empty_board = Board()
solution, message = solve_board(empty_board)

if solution is None:
    print("Could not generate solution:", message)
else:
    # Check uniqueness of the complete board
    result, message = check_uniqueness(solution)

    print("Result:", result)
    print("Message:", message)