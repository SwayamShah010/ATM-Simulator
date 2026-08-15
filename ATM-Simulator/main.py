"""
ATM Simulator — entry point.

Run with:  python main.py
"""

from database.database import Database
from ui.menu import MainMenu


def main():
    db = Database()
    try:
        MainMenu(db).run()
    except KeyboardInterrupt:
        print("\n\nSession interrupted. Goodbye!")
    finally:
        db.close()


if __name__ == "__main__":
    main()
