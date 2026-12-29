
import tkinter as tk
from game.model import ALL_CARDS


class CardSelector(tk.Frame):
    def __init__(self, parent, on_card_select):
        super().__init__(parent, bg="#18392B")

        self.on_card_select = on_card_select
        self.buttons = {}

        for index, card in enumerate(ALL_CARDS):
            color = (
                "#C0392B"
                if card.suit in ("H", "D")
                else "#202A25"
            )

            button = tk.Button(
                self,
                text=str(card),
                font=("Arial", 16, "bold"),
                width=5,
                height=2,
                bg="#FFF9ED",
                fg=color,
                relief="flat",
                cursor="hand2",
                command=lambda c=card:
                    self.on_card_select(c)
            )

            button.grid(
                row=index // 4,
                column=index % 4,
                padx=4,
                pady=4
            )

            self.buttons[card] = button

    def update_cards(self, board, selected_card=None):
        used_cards = {
            card
            for row in board.cells
            for card in row
            if card is not None
        }

        for card, button in self.buttons.items():
            if card in used_cards:
                button.config(
                    state="disabled",
                    bg="#A0AAA1"
                )
            else:
                button.config(
                    state="normal",
                    bg=(
                        "#E8C989"
                        if card == selected_card
                        else "#FFF9ED"
                    )
                )
