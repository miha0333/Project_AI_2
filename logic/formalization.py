from game.model import Board, RANKS, SUITS

# Map each rank and suit to integer IDs (0, 1, 2, 3)
RANK_TO_ID = {rank: idx for idx, rank in enumerate(RANKS)}
SUIT_TO_ID = {suit: idx for idx, suit in enumerate(SUITS)}

# Get the rank and suit from ID
ID_TO_RANK = {idx: rank for idx, rank in enumerate(RANKS)}
ID_TO_SUIT = {idx: suit for idx, suit in enumerate(SUITS)}

"""Return the First-Order Logic rules for the 4x4 Cards in a Square puzzle."""
def get_base_axioms() -> str:
    return """
% Distinct domain elements 0, 1, 2, 3
0 != 1.
0 != 2.
0 != 3.
1 != 2.
1 != 3.
2 != 3.

% Every element is one of 0, 1, 2, 3
all x (x = 0 | x = 1 | x = 2 | x = 3).

% No two different cells in the same row can share the same rank or suit
all r all c1 all c2 (c1 != c2 -> rank(r, c1) != rank(r, c2)).
all r all c1 all c2 (c1 != c2 -> suit(r, c1) != suit(r, c2)).

% No two different cells in the same column can share the same rank or suit
all c all r1 all r2 (r1 != r2 -> rank(r1, c) != rank(r2, c)).
all c all r1 all r2 (r1 != r2 -> suit(r1, c) != suit(r2, c)).

% All 16 cards (rank, suit pairs) must be unique across the whole board
all r1 all c1 all r2 all c2 (
    (rank(r1, c1) = rank(r2, c2) & suit(r1, c1) = suit(r2, c2))
    -> (r1 = r2 & c1 = c2)
).
% Main diagonal (r == c): no two different cells share the same rank or suit
all i all j (i != j -> rank(i, i) != rank(j, j)).
all i all j (i != j -> suit(i, i) != suit(j, j)).

% Anti-diagonal (r + c == 3): no two different cells share the same rank or suit
anti(0) = 3.
anti(1) = 2.
anti(2) = 1.
anti(3) = 0.

all i all j (
    i != j ->
    (
        rank(i, anti(i)) != rank(j, anti(j)) &
        suit(i, anti(i)) != suit(j, anti(j))
    )
).
""".strip()


def board_to_facts(board: Board) -> str:
    """Convert currently placed cards on the board into FOL assumptions."""
    lines = ["% Currently placed cards"]
    for r in range(board.SIZE):
        for c in range(board.SIZE):
            card = board.get_card(r, c)
            if card is not None:
                rank_id = RANK_TO_ID[card.rank]
                suit_id = SUIT_TO_ID[card.suit]
                lines.append(f"rank({r}, {c}) = {rank_id}.")
                lines.append(f"suit({r}, {c}) = {suit_id}.")
    return "\n".join(lines)


def build_prover9_input(board: Board) -> str:
    """Build the full .in file content for Prover9 consistency checking."""
    axioms = get_base_axioms()
    facts = board_to_facts(board)

    return f"""set(ignore_option_dependencies).
assign(max_seconds, 5).

formulas(assumptions).
{axioms}

{facts}
end_of_list.

formulas(goals).
% Ask Prover9 to prove a contradiction (False)
$F.
end_of_list.
"""

def build_mace4_input(board: Board) -> str:
    """Build the full .in file content for Mace4 model finding."""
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