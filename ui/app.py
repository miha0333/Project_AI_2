import tkinter as tk

from game.model import Board
from ui.board import BoardView
from ui.card_selector import CardSelector
from logic.mace4 import check_consistency as mace4_check
from logic.proover9 import check_consistency as prover9_check
from game.generator import generate_puzzle, solve_board
from logic.uniqueness import check_uniqueness
from logic.mace4 import get_hint as mace4_get_hint


class CardsApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Cards in a Square")
        self.state("zoomed")
        self.configure(bg="#18392B")

        self.board = Board()
        self.selected_card = None

        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        # Title at the top
        title = tk.Label(
            self,
            text="♠ Cards in a Square",
            font=("Arial", 24, "bold"),
            bg="#18392B",
            fg="#F6E8C8"
        )
        title.pack(pady=(15, 10))

        # Main container to hold Left (Board) and Right (Controls) side-by-side
        main_frame = tk.Frame(self, bg="#18392B")
        main_frame.pack(expand=True, fill="both", padx=30, pady=10)

        # Configure grid columns to center both halves nicely
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # --- LEFT SIDE: 4x4 Board ---
        left_frame = tk.Frame(main_frame, bg="#18392B")
        left_frame.grid(row=0, column=0, padx=20, sticky="n")

        self.board_view = BoardView(
            left_frame,
            on_cell_click=self.handle_cell_click
        )
        self.board_view.pack(pady=10)

        # --- RIGHT SIDE: Available Cards, Buttons, Status ---
        right_frame = tk.Frame(main_frame, bg="#18392B")
        right_frame.grid(row=0, column=1, padx=20, sticky="n")

        cards_label = tk.Label(
            right_frame,
            text="Available Cards",
            font=("Arial", 15, "bold"),
            bg="#18392B",
            fg="white"
        )
        cards_label.pack(pady=(5, 8))

        self.card_selector = CardSelector(
            right_frame,
            on_card_select=self.select_card
        )
        self.card_selector.pack(pady=5)

        # --- Difficulty buttons ---
        diff_frame = tk.Frame(right_frame, bg="#18392B")
        diff_frame.pack(pady=(12, 4))

        diff_buttons = [
            ("Easy", "#7EC88B"),
            ("Medium", "#F2C96B"),
            ("Hard", "#E57A77"),
        ]

        for col, (level, color) in enumerate(diff_buttons):
            btn = tk.Button(
                diff_frame,
                text=level,
                command=lambda l=level: self.generate_puzzle(l.lower()),
                font=("Arial", 11, "bold"),
                width=9,
                bg=color,
                fg="#18392B",
                relief="flat",
                cursor="hand2"
            )
            btn.grid(row=0, column=col, padx=4, pady=4)

        # --- Action buttons ---
        actions_row1 = tk.Frame(right_frame, bg="#18392B")
        actions_row1.pack(pady=(6, 2))

        for col, (text, command) in enumerate([
            ("Check", self.check_board),
            ("Hint", self.get_hint),
            ("Solve", self.solve_puzzle),
        ]):
            tk.Button(
                actions_row1,
                text=text,
                command=command,
                font=("Arial", 11, "bold"),
                width=9,
                bg="#E8C989",
                fg="#18392B",
                relief="flat",
                cursor="hand2"
            ).grid(row=0, column=col, padx=4, pady=4)

        actions_row2 = tk.Frame(right_frame, bg="#18392B")
        actions_row2.pack(pady=(2, 14))

        for col, (text, command) in enumerate([
            ("Reset", self.reset_board),
            ("Unique", self.check_uniqueness),
        ]):
            tk.Button(
                actions_row2,
                text=text,
                command=command,
                font=("Arial", 11, "bold"),
                width=9,
                bg="#E8C989",
                fg="#18392B",
                relief="flat",
                cursor="hand2"
            ).grid(row=0, column=col, padx=4, pady=4)

        # Status message
        self.status_label = tk.Label(
            right_frame,
            text="Select a card to start!",
            font=("Arial", 11),
            bg="#18392B",
            fg="#F6E8C8",
            wraplength=300
        )
        self.status_label.pack(pady=10)

    def select_card(self, card):
        self.selected_card = card
        self.status_label.config(
            text=f"Selected {card}. Choose a cell."
        )
        self.refresh()

    def handle_cell_click(self, row, col):
        current_card = self.board.get_card(row, col)

        # No card selected: remove the card from the cell
        if self.selected_card is None:
            if current_card is not None:
                self.board.remove_card(row, col)
                self.status_label.config(
                    text=f"Removed {current_card}."
                )
            else:
                self.status_label.config(
                    text="Select a card first."
                )

            self.refresh()
            return

        # Place or replace a card
        success = self.board.place_card(
            row,
            col,
            self.selected_card
        )

        if success:
            self.status_label.config(
                text=f"Placed {self.selected_card}."
            )
            self.selected_card = None
        else:
            self.status_label.config(
                text="Invalid placement: card already used."
            )

        self.refresh()

    def refresh(self):
        self.board_view.update_board(self.board)
        self.card_selector.update_cards(
            self.board,
            self.selected_card
        )

    def reset_board(self):
        self.board.reset()
        self.selected_card = None
        self.refresh()
        self.status_label.config(
            text="Board reset!"
        )

    def check_board(self):
        self.status_label.config(
            text="Checking with Mace4 and Prover9...",
            fg="#F6E8C8"
        )
        self.update_idletasks()

        mace_result, mace_message = mace4_check(self.board)
        prover_result, prover_message = prover9_check(self.board)

        if mace_result is True:
            message = "Valid board! Mace4 found a completion."
            color = "#A8E6A3"

        elif mace_result is False:
            message = "Invalid board! No valid completion exists."
            color = "#FF8A80"

        else:
            message = mace_message
            color = "#FFD54F"

        if prover_result is False:
            message += "\nProver9 proved a contradiction."

        elif prover_result is None:
            message += "\nProver9 did not prove a contradiction."

        self.status_label.config(
            text=message,
            fg=color
        )

    def get_hint(self):
        self.status_label.config(text="Asking Mace4 for a hint...", fg="#F6E8C8")
        self.update_idletasks()

        hint, message = mace4_get_hint(self.board)

        if hint is not None:
            r, c, card = hint
            # Optionally auto-select the hinted card for convenience
            self.selected_card = card
            self.refresh()
            self.status_label.config(text=message, fg="#A8E6A3")
        else:
            self.status_label.config(text=message, fg="#FF8A80")

    def solve_puzzle(self):
        self.status_label.config(
            text="Solving puzzle with Mace4...",
            fg="#F6E8C8"
        )
        self.update_idletasks()

        solution, message = solve_board(self.board)

        if solution is None:
            self.status_label.config(
                text=message,
                fg="#FF8A80"
            )
            return

        self.board = solution
        self.selected_card = None
        self.refresh()

        self.status_label.config(
            text="Puzzle solved successfully using Mace4!",
            fg="#A8E6A3"
        )

    def check_uniqueness(self):
        self.status_label.config(
            text="Checking solution uniqueness with Mace4...",
            fg="#F6E8C8"
        )
        self.update_idletasks()

        result, message = check_uniqueness(self.board)

        if result is True:
            self.status_label.config(
                text=message,
                fg="#A8E6A3"
            )

        elif result is False:
            self.status_label.config(
                text=message,
                fg="#FFD166"
            )

        else:
            self.status_label.config(
                text=message,
                fg="#FF8A80"
            )

    def generate_puzzle(self, difficulty="medium"):
        self.status_label.config(
            text=f"Generating {difficulty.capitalize()} puzzle with Mace4...",
            fg="#F6E8C8"
        )
        self.update_idletasks()

        puzzle, message = generate_puzzle(difficulty)

        if puzzle is None:
            self.status_label.config(
                text=message,
                fg="#FF8A80"
            )
            return

        self.board = puzzle
        self.selected_card = None
        self.refresh()

        self.status_label.config(
            text=message,
            fg="#A8E6A3"
        )