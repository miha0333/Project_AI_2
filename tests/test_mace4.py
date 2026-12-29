from game.model import Board, Card
from logic.mace4 import check_consistency

board = Board()

board.place_card(0, 0, Card("A", "S"))
board.place_card(0, 1, Card("A", "H"))

result, message = check_consistency(board)

print("Result:", result)
print("Message:", message)