"""
gui.py - Tkinter GUI version (bonus marks). Uses the same game.py and ai.py.
"""

import tkinter as tk
from tkinter import messagebox

import ai
import game


class TicTacToeGUI:
    def __init__(self, root):
        self.root = root
        root.title("Tic-Tac-Toe AI (Minimax + Alpha-Beta)")
        root.resizable(False, False)

        self.human = game.X
        self.ai_mark = game.O
        self.board = game.new_board()
        self.locked = False          # True while AI is "thinking" or game over

        self.status = tk.Label(root, font=("Arial", 14), pady=8)
        self.status.grid(row=0, column=0, columnspan=3)

        self.buttons = []
        for i in range(9):
            b = tk.Button(root, text="", width=5, height=2,
                          font=("Arial", 28, "bold"),
                          command=lambda i=i: self.on_click(i))
            b.grid(row=1 + i // 3, column=i % 3, padx=2, pady=2)
            self.buttons.append(b)

        bar = tk.Frame(root, pady=8)
        bar.grid(row=4, column=0, columnspan=3)
        tk.Button(bar, text="New game (I am X)",
                  command=lambda: self.new_game(game.X)).pack(side="left", padx=4)
        tk.Button(bar, text="New game (I am O)",
                  command=lambda: self.new_game(game.O)).pack(side="left", padx=4)

        self.new_game(game.X)

    def new_game(self, human_mark):
        self.human = human_mark
        self.ai_mark = game.opponent(human_mark)
        self.board = game.new_board()
        self.locked = False
        for b in self.buttons:
            b.config(text="", state="normal", disabledforeground="black")
        self.status.config(text=f"You are {self.human}. Your turn." if human_mark == game.X
                           else "AI is thinking...")
        if self.ai_mark == game.X:           # AI moves first
            self.locked = True
            self.root.after(300, self.ai_turn)

    def on_click(self, i):
        if self.locked or self.board[i] != game.EMPTY:
            return                           # occupied cells are rejected
        self.place(i, self.human)
        if not self.check_end():
            self.locked = True
            self.status.config(text="AI is thinking...")
            self.root.after(300, self.ai_turn)

    def ai_turn(self):
        move = ai.best_move(self.board, self.ai_mark)
        self.place(move, self.ai_mark)
        if not self.check_end():
            self.locked = False
            self.status.config(text="Your turn.")

    def place(self, i, mark):
        self.board = game.make_move(self.board, i, mark)
        self.buttons[i].config(text=mark, state="disabled",
                               disabledforeground="blue" if mark == game.X else "red")

    def check_end(self):
        if not game.is_game_over(self.board):
            return False
        self.locked = True
        w = game.winner(self.board)
        if w == self.human:
            msg = "You win!"
        elif w == self.ai_mark:
            msg = "AI wins!"
        else:
            msg = "It's a draw!"
        self.status.config(text=msg)
        messagebox.showinfo("Game over", msg)
        return True


def main():
    root = tk.Tk()
    TicTacToeGUI(root)
    root.mainloop()
