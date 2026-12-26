"""
tictactoe_gui_autodraw.py - Tic-Tac-Toe (Human vs AI), GUI only, single file.

Special feature: EARLY DRAW DETECTION
    As soon as the position reaches a stage where NOBODY can win any more
    (whatever moves are played), the game ends automatically as a draw.
    The remaining empty cells do not have to be filled.

Run:  python tictactoe_gui_autodraw.py
"""

import tkinter as tk

# ----------------------------------------------------------------------
# 1. GAME RULES / STATE
# ----------------------------------------------------------------------
X, O, EMPTY = "X", "O", " "

# board indexes:   0 1 2
#                  3 4 5
#                  6 7 8
WIN_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
    (0, 4, 8), (2, 4, 6),              # diagonals
)


def opponent(p):
    return O if p == X else X


def winner(board):
    """Return (mark, line) of the winner, or (None, None)."""
    for line in WIN_LINES:
        a, b, c = line
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a], line
    return None, None


def empty_cells(board):
    return [i for i, c in enumerate(board) if c == EMPTY]


def current_player(board):
    """X always starts, so equal counts means it is X's turn."""
    return X if board.count(X) == board.count(O) else O


def someone_can_still_win(board, to_move):
    """
    EARLY-DRAW CHECK.
    Return True if there exists AT LEAST ONE way to continue the game
    (any moves at all, good or bad) in which somebody wins.
    If no continuation leads to a win, the game is already a draw.

    This is a simple depth-first search over all future moves. It stops as
    soon as it finds one win, so it is very fast in practice.
    Why not just check "every line has both X and O"?  Because turn order
    matters: e.g. one empty cell left that only O could use, but it is X's
    turn - the line looks open but O can never get it. Searching the real
    future moves handles such cases correctly.
    """
    w, _ = winner(board)
    if w is not None:
        return True
    for i in empty_cells(board):
        board[i] = to_move                      # try the move
        found = someone_can_still_win(board, opponent(to_move))
        board[i] = EMPTY                        # undo the move
        if found:
            return True
    return False                                # no future win anywhere


# ----------------------------------------------------------------------
# 2. AI : MINIMAX WITH ALPHA-BETA PRUNING
# ----------------------------------------------------------------------
def minimax(board, to_move, ai, depth, alpha, beta):
    w, _ = winner(board)
    if w == ai:
        return 10 - depth          # win sooner = better
    if w is not None:
        return depth - 10          # lose later = less bad
    moves = empty_cells(board)
    if not moves:
        return 0                   # draw

    maximizing = (to_move == ai)
    best = -100 if maximizing else 100
    for i in moves:
        board[i] = to_move
        score = minimax(board, opponent(to_move), ai, depth + 1, alpha, beta)
        board[i] = EMPTY
        if maximizing:
            best = max(best, score)
            alpha = max(alpha, best)
        else:
            best = min(best, score)
            beta = min(beta, best)
        if beta <= alpha:          # alpha-beta cut-off
            break
    return best


def best_move(board, ai):
    best_score, chosen = -100, None
    alpha, beta = -100, 100
    for i in empty_cells(board):
        board[i] = ai
        score = minimax(board, opponent(ai), ai, 1, alpha, beta)
        board[i] = EMPTY
        if score > best_score:
            best_score, chosen = score, i
        alpha = max(alpha, best_score)
    return chosen


# ----------------------------------------------------------------------
# 3. GUI
# ----------------------------------------------------------------------
BG = "#1e1e2e"
CELL_BG = "#2a2a3d"
X_COLOR = "#4fc3f7"
O_COLOR = "#ff7a7a"
WIN_BG = "#2e7d32"
DRAW_BG = "#5d5d6e"


class App:
    def __init__(self, root):
        self.root = root
        root.title("Tic-Tac-Toe AI  |  Auto Draw")
        root.configure(bg=BG)
        root.resizable(False, False)

        self.score = {"You": 0, "AI": 0, "Draw": 0}
        self.human, self.ai = X, O
        self.board = [EMPTY] * 9
        self.locked = False

        tk.Label(root, text="Tic-Tac-Toe vs AI", font=("Segoe UI", 18, "bold"),
                 bg=BG, fg="white").grid(row=0, column=0, columnspan=3, pady=(10, 0))

        self.status = tk.Label(root, font=("Segoe UI", 13), bg=BG, fg="white")
        self.status.grid(row=1, column=0, columnspan=3, pady=6)

        self.cells = []
        for i in range(9):
            btn = tk.Button(root, text="", width=4, height=2, relief="flat",
                            font=("Segoe UI", 30, "bold"), bg=CELL_BG,
                            activebackground="#3a3a55", cursor="hand2",
                            command=lambda i=i: self.human_click(i))
            btn.grid(row=2 + i // 3, column=i % 3, padx=4, pady=4)
            self.cells.append(btn)

        self.score_lbl = tk.Label(root, font=("Segoe UI", 11), bg=BG, fg="#cccccc")
        self.score_lbl.grid(row=5, column=0, columnspan=3, pady=(6, 0))

        bar = tk.Frame(root, bg=BG)
        bar.grid(row=6, column=0, columnspan=3, pady=10)
        tk.Button(bar, text="New game - I play X (first)", relief="flat",
                  command=lambda: self.new_game(X)).pack(side="left", padx=5)
        tk.Button(bar, text="New game - I play O (second)", relief="flat",
                  command=lambda: self.new_game(O)).pack(side="left", padx=5)

        self.new_game(X)

    # ---------------- game flow ----------------
    def new_game(self, human_mark):
        self.human, self.ai = human_mark, opponent(human_mark)
        self.board = [EMPTY] * 9
        self.locked = False
        for b in self.cells:
            b.config(text="", bg=CELL_BG, state="normal")
        self.update_score()
        if self.ai == X:                       # AI starts
            self.locked = True
            self.status.config(text="AI is thinking...")
            self.root.after(400, self.ai_turn)
        else:
            self.status.config(text=f"You are {self.human}. Your turn.")

    def human_click(self, i):
        if self.locked or self.board[i] != EMPTY:
            return                             # occupied / not your turn
        self.place(i, self.human)
        if not self.check_end():
            self.locked = True
            self.status.config(text="AI is thinking...")
            self.root.after(400, self.ai_turn)

    def ai_turn(self):
        self.place(best_move(self.board, self.ai), self.ai)
        if not self.check_end():
            self.locked = False
            self.status.config(text="Your turn.")

    def place(self, i, mark):
        self.board[i] = mark
        color = X_COLOR if mark == X else O_COLOR
        self.cells[i].config(text=mark, state="disabled", disabledforeground=color)

    def check_end(self):
        """Return True (and finish the game) on a win, full draw or early draw."""
        w, line = winner(self.board)
        if w is not None:
            for i in line:
                self.cells[i].config(bg=WIN_BG)    # highlight winning line
            if w == self.human:
                self.finish("You win!", "You")
            else:
                self.finish("AI wins!", "AI")
            return True

        if EMPTY not in self.board:
            self.finish("Draw! (board full)", "Draw")
            return True

        if not someone_can_still_win(self.board, current_player(self.board)):
            left = self.board.count(EMPTY)
            for i in empty_cells(self.board):
                self.cells[i].config(bg=DRAW_BG, state="disabled")
            self.finish(f"Draw! Nobody can win now ({left} cell(s) left unplayed)", "Draw")
            return True
        return False

    def finish(self, msg, key):
        self.locked = True
        self.score[key] += 1
        self.status.config(text=msg)
        for b in self.cells:
            b.config(state="disabled")
        self.update_score()

    def update_score(self):
        s = self.score
        self.score_lbl.config(text=f"You: {s['You']}    AI: {s['AI']}    Draws: {s['Draw']}")


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
