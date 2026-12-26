"""
game.py - Game rules and board (state) representation.

STATE REPRESENTATION
--------------------
The board is a Python list of 9 strings. Index layout:

     0 | 1 | 2
    ---+---+---
     3 | 4 | 5
    ---+---+---
     6 | 7 | 8

Each cell holds 'X', 'O' or ' ' (empty, defined as EMPTY).
This file knows only the RULES. It knows nothing about the AI.
"""

X = "X"
O = "O"
EMPTY = " "

# All 8 ways to win: 3 rows, 3 columns, 2 diagonals (as cell indexes).
WIN_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
    (0, 4, 8), (2, 4, 6),              # diagonals
)


def new_board():
    """Return an empty board (the initial state)."""
    return [EMPTY] * 9


def opponent(player):
    """Return the other player's mark."""
    return O if player == X else X


def legal_moves(board):
    """ACTIONS(state): indexes of all empty cells. Empty list if game is over."""
    if winner(board) is not None:
        return []
    return [i for i, cell in enumerate(board) if cell == EMPTY]


def winner(board):
    """Return 'X' or 'O' if that player has three in a line, else None."""
    for a, b, c in WIN_LINES:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a]
    return None


def is_draw(board):
    """Draw = board full and nobody has won."""
    return winner(board) is None and EMPTY not in board


def is_game_over(board):
    """TERMINAL-TEST(state): True if someone won or the board is full."""
    return winner(board) is not None or EMPTY not in board


def current_player(board):
    """X always moves first, so if counts are equal it is X's turn, else O's."""
    return X if board.count(X) == board.count(O) else O


def make_move(board, index, player):
    """
    RESULT(state, action): return a NEW board with the move applied.
    The old board is not modified (important for search/backtracking).
    Raises ValueError for an illegal move.
    """
    if not isinstance(index, int) or not 0 <= index <= 8:
        raise ValueError("Cell must be a number from 0 to 8.")
    if board[index] != EMPTY:
        raise ValueError(f"Cell {index + 1} is already occupied.")
    if is_game_over(board):
        raise ValueError("The game is already over.")
    new = board[:]          # copy
    new[index] = player
    return new


def board_to_string(board):
    """Pretty text board. Empty cells show their number 1-9 to help the user."""
    cells = [board[i] if board[i] != EMPTY else str(i + 1) for i in range(9)]
    rows = [" " + " | ".join(cells[r:r + 3]) for r in (0, 3, 6)]
    return "\n---+---+---\n".join(rows)
