
import tkinter as tk

from game.model import Board
from ui.board import BoardView
from ui.card_selector import CardSelector
from logic.proover9 import check_consistency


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

        # Action buttons (2x2 grid so they stay compact)
        actions = tk.Frame(right_frame, bg="#18392B")
        actions.pack(pady=18)

        actions_list = [
            ("Generate", self.generate_puzzle, "disabled"),
            ("Check", self.check_board, "normal"),
            ("Hint", self.get_hint, "disabled"),
            ("Reset", self.reset_board, "normal")
        ]

        for index, (text, command, state) in enumerate(actions_list):
            row = index // 2
            col = index % 2
            button = tk.Button(
                actions,
                text=text,
                command=command,
                state=state,
                font=("Arial", 11, "bold"),
                width=12,
                bg="#E8C989",
                fg="#18392B",
                disabledforeground="#7C817B",
                relief="flat",
                cursor="hand2"
            )
            button.grid(
                row=row,
                column=col,
                padx=6,
                pady=5
            )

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

    # These methods will be implemented
    # when we integrate Prover9 and Mace4.

    def generate_puzzle(self):
        pass

    def check_board(self):
        self.status_label.config(text="Checking with Prover9...", fg="#F6E8C8")
        self.update_idletasks()  # force the label to update before subprocess runs

        is_valid, message = check_consistency(self.board)

        if is_valid is True:
            self.status_label.config(text=message, fg="#A8E6A3")  # light green
        elif is_valid is False:
            self.status_label.config(text=message, fg="#FF8A80")  # light red
        else:
            self.status_label.config(text=message, fg="#FFD54F")  # yellow warning

    def get_hint(self):
        pass
