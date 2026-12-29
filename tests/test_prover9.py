from game.model import Board, Card
from logic.proover9 import check_consistency

board = Board()

# Two cards with the same rank on the main diagonal
board.place_card(1, 1, Card("A", "S"))
board.place_card(2, 2, Card("A", "H"))

result, message = check_consistency(board)

print("Result:", result)
print("Message:", message)