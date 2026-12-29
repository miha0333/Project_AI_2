
from game.model import Board
from game.generator import solve_board, generate_puzzle
from logic.mace4 import check_consistency

solution, message = solve_board(Board())

print("SOLVER:", message)

if solution is not None:
    for row in solution.cells:
        print(" ".join(str(card) for card in row))

    result, check_message = check_consistency(solution)
    print("SOLUTION CHECK:", result, check_message)

puzzle, message = generate_puzzle(6)

print("\nGENERATOR:", message)

if puzzle is not None:
    for row in puzzle.cells:
        print(" ".join(str(card) if card else "--" for card in row))

    result, check_message = check_consistency(puzzle)
    print("PUZZLE CHECK:", result, check_message)
