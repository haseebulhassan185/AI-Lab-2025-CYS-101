"""
ai.py - The AI: Minimax with optional Alpha-Beta pruning.

IDEA
----
Tic-Tac-Toe is a two-player, turn-based, zero-sum, perfect-information game.
Minimax explores the whole game tree down to terminal states (win/loss/draw):
  * On the AI's turn (MAX node)    -> pick the child with the HIGHEST score.
  * On the human's turn (MIN node) -> assume the human plays best for them,
                                      i.e. pick the child with the LOWEST score.

SCORES (from the AI's point of view)
  AI wins   : +10 - depth   (earlier win = bigger score)
  AI loses  : depth - 10    (later loss = less bad)
  Draw      : 0
Using depth makes the AI win FAST and lose SLOWLY instead of treating all
wins as equal.

ALPHA-BETA PRUNING
  alpha = best score MAX can already guarantee, beta = best MIN can guarantee.
  If beta <= alpha, the rest of that branch cannot change the final decision,
  so we skip it. The result is IDENTICAL to plain Minimax, only faster.
"""

import game


class Stats:
    """Counts how many game states the search visited (for the report)."""
    def __init__(self):
        self.nodes = 0


def minimax(board, to_move, ai_mark, depth, alpha, beta, use_pruning, stats):
    """
    Return the minimax score of `board` from the AI's point of view.

    board       : current state
    to_move     : whose turn it is in this state ('X' or 'O')
    ai_mark     : the mark the AI plays
    depth       : how many moves deep we are from the real position
    alpha, beta : pruning bounds
    """
    stats.nodes += 1

    # --- Base case: terminal state -> return its utility ---
    w = game.winner(board)
    if w == ai_mark:
        return 10 - depth
    if w is not None:                  # the human won
        return depth - 10
    if game.is_draw(board):
        return 0

    maximizing = (to_move == ai_mark)
    best = -float("inf") if maximizing else float("inf")

    for move in game.legal_moves(board):
        child = game.make_move(board, move, to_move)
        score = minimax(child, game.opponent(to_move), ai_mark,
                        depth + 1, alpha, beta, use_pruning, stats)
        if maximizing:
            best = max(best, score)
            alpha = max(alpha, best)
        else:
            best = min(best, score)
            beta = min(beta, best)
        if use_pruning and beta <= alpha:
            break                       # prune the remaining siblings
    return best


def best_move(board, ai_mark, use_pruning=True, stats=None):
    """
    Choose the AI's move: try every legal move, score it with minimax and
    return the index of the best one. Ties -> the first one found (the
    result is therefore deterministic and easy to test).
    """
    if stats is None:
        stats = Stats()
    moves = game.legal_moves(board)
    if not moves:
        raise ValueError("No legal moves: the game is over.")

    best_score = -float("inf")
    chosen = moves[0]
    alpha, beta = -float("inf"), float("inf")
    for move in moves:
        child = game.make_move(board, move, ai_mark)
        score = minimax(child, game.opponent(ai_mark), ai_mark,
                        1, alpha, beta, use_pruning, stats)
        if score > best_score:          # strict '>' keeps the first best move
            best_score, chosen = score, move
        alpha = max(alpha, best_score)
    return chosen
