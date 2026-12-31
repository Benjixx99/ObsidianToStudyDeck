import argparse
from src.const.paths import *
from src.obsidian_to_study_deck import ObsidianToStudyDeck

def run_script():
    obsidian_to_study_deck = ObsidianToStudyDeck()
    print(obsidian_to_study_deck.execute())
    return 0

def run_gui():
    from PySide6.QtWidgets import QApplication
    from src.gui import MainWindow

    app = QApplication(sys.argv)
    app.setStyleSheet("""
        QWidget {
            color: #D6D6D6;
            font-family: "Segoe UI", "Arial", sans-serif;
            font-size: 12pt;
        }
    """)
    window = MainWindow()
    window.show()
    return app.exec()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch the graphical interface",
    )
    args = parser.parse_args()

    if args.gui:
        return run_gui()
    else:
        return run_script()


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_FILE.touch(exist_ok=True)
    HASH_OF_FILES_FILE.touch(exist_ok=True)

    if not CONFIG_FILE.exists():
        CONFIG_FILE.write_text("{}", encoding="utf-8")

sys.exit(main())
