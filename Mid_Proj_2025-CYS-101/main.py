"""
Entry point.
    python main.py          -> GUI (default)
    python main.py --cli    -> command-line game
"""

import sys

if __name__ == "__main__":
    if "--cli" in sys.argv:
        import cli
        cli.main()
    else:
        import gui
        gui.main()
