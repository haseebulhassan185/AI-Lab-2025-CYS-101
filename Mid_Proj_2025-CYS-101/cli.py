"""
cli.py - Command-line version of the game (human vs AI).
`input_fn` / `print_fn` are parameters so the game can be driven by
scripted input in the test cases (no typing needed).
"""

import ai
import game


def ask_human_move(board, input_fn=input, print_fn=print):
    """Keep asking until the human enters a free cell 1-9."""
    while True:
        raw = input_fn("Your move (1-9): ").strip()
        if not raw.isdigit():
            print_fn("Invalid input. Please type a number from 1 to 9.")
            continue
        index = int(raw) - 1
        if not 0 <= index <= 8:
            print_fn("Out of range. Choose a number from 1 to 9.")
            continue
        if board[index] != game.EMPTY:
            print_fn("That cell is already occupied. Choose an empty cell.")
            continue
        return index


def play(human_mark=game.X, input_fn=input, print_fn=print):
    """Play one full game. Returns 'X', 'O' or 'DRAW'."""
    ai_mark = game.opponent(human_mark)
    board = game.new_board()
    print_fn(f"You are {human_mark}, AI is {ai_mark}. X moves first.")
    print_fn(game.board_to_string(board))

    while not game.is_game_over(board):
        turn = game.current_player(board)
        if turn == human_mark:
            move = ask_human_move(board, input_fn, print_fn)
            board = game.make_move(board, move, human_mark)
        else:
            stats = ai.Stats()
            move = ai.best_move(board, ai_mark, True, stats)
            board = game.make_move(board, move, ai_mark)
            print_fn(f"AI plays {move + 1}  (searched {stats.nodes} states)")
        print_fn(game.board_to_string(board))
        print_fn("")

    w = game.winner(board)
    if w == human_mark:
        print_fn("You win!")
    elif w == ai_mark:
        print_fn("AI wins!")
    else:
        print_fn("It's a draw!")
    return w if w else "DRAW"


def main():
    while True:
        choice = input("Play as X (first) or O (second)? [X/O]: ").strip().upper()
        if choice in ("X", "O"):
            break
        print("Please type X or O.")
    play(choice)
    while input("Play again? [y/n]: ").strip().lower() == "y":
        choice = input("Play as X or O? [X/O]: ").strip().upper()
        play(choice if choice in ("X", "O") else "X")
    print("Goodbye!")
