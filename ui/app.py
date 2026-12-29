
import tkinter as tk

from game.model import Board
from ui.board import BoardView
from ui.card_selector import CardSelector


class CardsApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Cards in a Square")
        self.geometry("760x850")
        self.minsize(400, 600)
        self.configure(bg="#18392B")

        self.board = Board()
        self.selected_card = None

        self.create_widgets()
        self.refresh()

    def create_widgets(self):
        title = tk.Label(
            self,
            text="♠ Cards in a Square",
            font=("Arial", 26, "bold"),
            bg="#18392B",
            fg="#F6E8C8"
        )
        title.pack(pady=(20, 5))


        # Board
        self.board_view = BoardView(
            self,
            on_cell_click=self.handle_cell_click
        )
        self.board_view.pack(pady=10)

        # Available cards
        cards_label = tk.Label(
            self,
            text="Available Cards",
            font=("Arial", 15, "bold"),
            bg="#18392B",
            fg="white"
        )
        cards_label.pack(pady=(15, 5))

        self.card_selector = CardSelector(
            self,
            on_card_select=self.select_card
        )
        self.card_selector.pack()

        # Action buttons
        actions = tk.Frame(self, bg="#18392B")
        actions.pack(pady=18)

        actions_list = [
            ("Generate", self.generate_puzzle, "disabled"),
            ("Check", self.check_board, "disabled"),
            ("Hint", self.get_hint, "disabled"),
            ("Reset", self.reset_board, "normal")
        ]

        for index, (text, command, state) in enumerate(actions_list):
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
                row=0,
                column=index,
                padx=5
            )

        # Status message
        self.status_label = tk.Label(
            self,
            text="Select a card to start!",
            font=("Arial", 11),
            bg="#18392B",
            fg="#F6E8C8",
            wraplength=650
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
        pass

    def get_hint(self):
        pass
