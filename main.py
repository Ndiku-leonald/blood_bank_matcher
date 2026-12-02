"""
Blood Bank Matcher - start the program from here
================================================
    python main.py            interactive hospital menu (starts with an empty bank)
    python main.py --demo     guided presentation demo with sample data (Enter between scenes)
    python main.py --auto     the same demo without pauses

Module owner: Elimu Brian Joshua
"""
import argparse
from datetime import date

from bloodbank.demo import run_demo
from bloodbank.menu import run_menu


def main():
    parser = argparse.ArgumentParser(description="Blood Bank Matcher - CSC2105 OOP group project")
    parser.add_argument("--demo", action="store_true", help="guided demo with sample data")
    parser.add_argument("--auto", action="store_true", help="guided demo without pauses")
    args = parser.parse_args()
    today = date.today()                   # the computer's date, so expiry checks are live
    try:
        if args.demo or args.auto:
            run_demo(today, auto=args.auto)
        else:
            run_menu(today)
    except (KeyboardInterrupt, EOFError):
        print("\nProgram closed.")


if __name__ == "__main__":
    main()
