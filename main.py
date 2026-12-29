
from game.model import Board, Card, ALL_CARDS

board = Board()

ace_spades = Card("A", "S")

print("Available cards:", len(ALL_CARDS))
print("Place Ace of Spades:", board.place_card(0, 0, ace_spades))
print("Card at (0,0):", board.get_card(0, 0))

print("Place duplicate:", board.place_card(1, 1, ace_spades))

board.remove_card(0, 0)
print("After removing:", board.get_card(0, 0))
