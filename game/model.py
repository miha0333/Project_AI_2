
from dataclasses import dataclass

# The four ranks and suits used in the puzzle
RANKS = ("A", "K", "Q", "J")
SUITS = ("S", "H", "D", "C")


@dataclass(frozen=True)

class Card:
    rank: str
    suit: str

    def __str__(self):
        symbols = {
            "S": "♠",
            "H": "♥",
            "D": "♦",
            "C": "♣"
        }
        return f"{self.rank}{symbols[self.suit]}"


# All 16 distinct cards
ALL_CARDS = [
    Card(rank, suit)
    for rank in RANKS
    for suit in SUITS
]


class Board:
    SIZE = 4

    def __init__(self):
        self.cells = [
            [None for _ in range(self.SIZE)]
            for _ in range(self.SIZE)
        ]

    def place_card(self, row, col, card):
        if not (0 <= row < self.SIZE and 0 <= col < self.SIZE):
            return False

        if card not in ALL_CARDS:
            return False

        # A card cannot be placed in two different cells
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                if self.cells[r][c] == card and (r, c) != (row, col):
                    return False

        self.cells[row][col] = card
        return True

    def remove_card(self, row, col):
        if 0 <= row < self.SIZE and 0 <= col < self.SIZE:
            self.cells[row][col] = None

    def get_card(self, row, col):
        return self.cells[row][col]

    def reset(self):
        self.__init__()
