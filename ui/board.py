
import tkinter as tk


class BoardView(tk.Frame):
    def __init__(self, parent, on_cell_click):
        super().__init__(parent, bg="#214D38")

        self.on_cell_click = on_cell_click
        self.buttons = []

        for row in range(4):
            button_row = []

            for col in range(4):
                button = tk.Button(
                    self,
                    text="+",
                    font=("Arial", 19, "bold"),
                    width=5,
                    height=2,
                    bg="#FFF9ED",
                    fg="#26332C",
                    relief="flat",
                    cursor="hand2",
                    command=lambda r=row, c=col:
                        self.on_cell_click(r, c)
                )

                button.grid(
                    row=row,
                    column=col,
                    padx=5,
                    pady=5
                )

                button_row.append(button)

            self.buttons.append(button_row)

    def update_board(self, board):
        for row in range(4):
            for col in range(4):
                card = board.get_card(row, col)
                button = self.buttons[row][col]

                if card is None:
                    button.config(
                        text="+",
                        fg="#A4B5A7",
                        bg="#FFF9ED"
                    )
                else:
                    color = (
                        "#C0392B"
                        if card.suit in ("H", "D")
                        else "#202A25"
                    )

                    button.config(
                        text=str(card),
                        fg=color,
                        bg="#FFF9ED"
                    )
