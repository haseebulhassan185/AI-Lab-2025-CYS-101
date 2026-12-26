"""
test_tictactoe.py - Test cases (run: python test_tictactoe.py -v)
Tests 1-6 are the six REQUIRED test cases from the assignment.
Extra tests prove correctness more strongly.
AutoDrawTests check the early-draw feature of tictactoe_gui_autodraw.py.
"""

import unittest

import ai
import cli
import game
import tictactoe_gui_autodraw as auto
from game import X, O, EMPTY as E


def b(s):
    """Build a board from a 9-char string, e.g. 'XX OO    ' ."""
    return list(s)


def show(title, board, extra=""):
    print(f"\n[{title}]")
    print(game.board_to_string(board))
    if extra:
        print(extra)


class RequiredTests(unittest.TestCase):

    def test_1_empty_board_at_start(self):
        board = game.new_board()
        show("TEST 1: empty board", board, "legal moves: " + str([m + 1 for m in game.legal_moves(board)]))
        self.assertEqual(board, [E] * 9)
        self.assertEqual(len(game.legal_moves(board)), 9)
        self.assertIsNone(game.winner(board))
        self.assertFalse(game.is_game_over(board))

    def test_2_occupied_cell_rejected(self):
        board = game.make_move(game.new_board(), 4, X)      # X in the centre
        show("TEST 2: occupied cell", board)
        with self.assertRaises(ValueError):
            game.make_move(board, 4, O)                     # engine rejects it
        # CLI: user first types 5 (occupied) then 1 (free) -> must ask again
        inputs = iter(["5", "1"])
        out = []
        move = cli.ask_human_move(board, lambda _: next(inputs), out.append)
        print("CLI message:", out[0])
        self.assertEqual(move, 0)
        self.assertIn("occupied", out[0])

    def test_3_three_in_a_row_wins_and_stops_game(self):
        board = b("XXX" "OO " "   ")
        show("TEST 3: X completes top row", board, f"winner = {game.winner(board)}")
        self.assertEqual(game.winner(board), X)
        self.assertTrue(game.is_game_over(board))
        self.assertEqual(game.legal_moves(board), [])       # no further moves
        with self.assertRaises(ValueError):
            game.make_move(board, 8, O)
        # every kind of line is detected
        for line in game.WIN_LINES:
            bd = [E] * 9
            for i in line:
                bd[i] = O
            self.assertEqual(game.winner(bd), O, line)

    def test_4_draw(self):
        board = b("XOX" "XOO" "OXX")
        show("TEST 4: full board, no winner", board, "draw = " + str(game.is_draw(board)))
        self.assertIsNone(game.winner(board))
        self.assertTrue(game.is_draw(board))
        self.assertTrue(game.is_game_over(board))

    def test_5_ai_takes_immediate_win(self):
        # O to move; O has cells 4,5 -> cell 6 wins. X also has a threat (1,2)
        board = b("XX " "OO " "X  ")
        move = ai.best_move(board, O)
        show("TEST 5: AI (O) should win", board, f"AI plays cell {move + 1}")
        self.assertEqual(move, 5)
        self.assertEqual(game.winner(game.make_move(board, move, O)), O)

    def test_6_ai_blocks_opponent_threat(self):
        # X threatens cells 1,2 -> 3. O has no win. AI (O) must block cell 3.
        board = b("XX " " O " "   ")
        move = ai.best_move(board, O)
        show("TEST 6: AI (O) must block", board, f"AI plays cell {move + 1}")
        self.assertEqual(move, 2)


class ExtraTests(unittest.TestCase):

    def test_ai_prefers_winning_over_blocking(self):
        board = b("OO " "XX " "   ")          # O to move: win beats block
        self.assertEqual(ai.best_move(board, O), 2)

    def test_pruning_gives_same_move_as_plain_minimax(self):
        def positions(board, player, acc):
            if game.is_game_over(board):
                return
            acc.append((board, player))
            for m in game.legal_moves(board):
                positions(game.make_move(board, m, player), game.opponent(player), acc)
        acc = []
        positions(game.new_board(), X, acc)
        for bd, p in acc[::25]:
            self.assertEqual(ai.best_move(bd, p, True), ai.best_move(bd, p, False))

    def test_pruning_searches_fewer_states(self):
        s1, s2 = ai.Stats(), ai.Stats()
        ai.best_move(game.new_board(), X, False, s1)
        ai.best_move(game.new_board(), X, True, s2)
        print(f"\n[Search effort from empty board] plain minimax: {s1.nodes} states, "
              f"alpha-beta: {s2.nodes} states")
        self.assertLess(s2.nodes, s1.nodes)

    def _ai_never_loses(self, ai_mark):
        """Try EVERY possible human move sequence; the AI must never lose."""
        games = [0]

        def explore(board):
            if game.is_game_over(board):
                games[0] += 1
                self.assertNotEqual(game.winner(board), game.opponent(ai_mark))
                return
            turn = game.current_player(board)
            if turn == ai_mark:
                explore(game.make_move(board, ai.best_move(board, ai_mark), ai_mark))
            else:
                for m in game.legal_moves(board):          # human tries everything
                    explore(game.make_move(board, m, turn))
        explore(game.new_board())
        print(f"\n[AI as {ai_mark}] checked {games[0]} complete games against every human strategy: AI never lost")

    def test_ai_never_loses_as_O(self):
        self._ai_never_loses(O)

    def test_ai_never_loses_as_X(self):
        self._ai_never_loses(X)

    def test_full_cli_game_scripted(self):
        inputs = iter(["1", "5", "5", "9", "2", "3", "4", "6", "7", "8"])  # includes an invalid repeat
        out = []
        result = cli.play(X, lambda _: next(inputs, "9"), out.append)
        print("\n[Scripted CLI game result]:", result)
        self.assertIn(result, ("X", "O", "DRAW"))

    def test_players_alternate(self):
        board = game.new_board()
        self.assertEqual(game.current_player(board), X)
        board = game.make_move(board, 0, X)
        self.assertEqual(game.current_player(board), O)


class AutoDrawTests(unittest.TestCase):
    """Early-draw detection in tictactoe_gui_autodraw.py."""

    def test_win_still_possible_early_game(self):
        board = b("XO " "   " "   ")
        self.assertTrue(auto.someone_can_still_win(board, X))

    def test_win_still_possible_one_move_away(self):
        # O to move can complete the middle column (cells 2,5,8)
        board = b("XOX" "OOX" "X  ")
        self.assertTrue(auto.someone_can_still_win(board, O))

    def test_dead_draw_with_two_empty_cells(self):
        board = b("XOX" "XO " "OX ")
        show("AUTO-DRAW: 2 cells left, O to move", board,
             "someone can still win = " + str(auto.someone_can_still_win(board, O)))
        self.assertFalse(auto.someone_can_still_win(board, O))

    def test_dead_draw_depends_on_turn(self):
        # middle column is O,O,_ but the last cell belongs to X's turn
        board = b("XOX" "XOO" "O X")
        show("AUTO-DRAW: open line but wrong turn (X to move)", board,
             "someone can still win = " + str(auto.someone_can_still_win(board, X)))
        self.assertFalse(auto.someone_can_still_win(board, X))
        self.assertTrue(auto.someone_can_still_win(board, O))   # if it were O's turn

    def test_board_not_modified_by_check(self):
        board = b("XO " "   " "   ")
        before = board[:]
        auto.someone_can_still_win(board, X)
        self.assertEqual(board, before)                        # moves are undone

    def test_gui_ends_game_early_as_draw(self):
        import tkinter as tk
        import time
        try:
            root = tk.Tk()
        except tk.TclError:
            self.skipTest("no display available")
        root.withdraw()
        app = auto.App(root)
        for _ in range(9):                                     # human plays best moves
            if "Draw" in app.status.cget("text") or "win" in app.status.cget("text"):
                break
            if not app.locked:
                app.human_click(auto.best_move(app.board, app.human))
            for _ in range(6):
                root.update()
                time.sleep(0.1)
        status = app.status.cget("text")
        left = app.board.count(auto.EMPTY)
        print(f"\n[AUTO-DRAW GUI game] status: '{status}'  (empty cells left: {left})")
        root.destroy()
        self.assertIn("Nobody can win", status)
        self.assertGreater(left, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
