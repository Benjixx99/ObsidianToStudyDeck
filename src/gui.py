import json
import logging
from collections.abc import Callable, Sequence
from src.const.detection_modes import *
from src.const.config_ids import *
from src.const.messages import *
from src.const.paths import *
from src.helper import LoggingHelper
from src.obsidian_to_study_deck import ObsidianToStudyDeck
from PySide6.QtGui import QColor, QSyntaxHighlighter, QTextCharFormat
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

FORM_HEIGHT = 750
FORM_WIDTH = 850


class LogHighlighter(QSyntaxHighlighter):
    def highlightBlock(self, text):
        rules = {
            "CRITICAL": "#c000ff",
            "ERROR": "#ff5555",
            "WARNING": "#e0a800",
            "INFO": "#55aa55",
        }

        for level, color in rules.items():
            if level in text:
                fmt = QTextCharFormat()
                fmt.setForeground(QColor(color))
                self.setFormat(0, len(text), fmt)
                break

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.config_fields = {}
        self.config = {}
        self.setWindowTitle("Obsidian to Study Deck")
        self.resize(FORM_WIDTH, FORM_HEIGHT)
        self.setMinimumSize(FORM_WIDTH, FORM_HEIGHT)

        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as file_read:
                self.config = json.load(file_read)
        except FileNotFoundError:
            logging.critical(CONFIG_FILE_NOT_FOUND)
            raise FileNotFoundError(CONFIG_FILE_NOT_FOUND)

        tabs = QTabWidget()
        tabs.addTab(self.__get_run_tab(), "Run")
        tabs.addTab(self.__get_settings_tab(), "Settings")
        tabs.addTab(self.__get_log_tab(), "Logging")
        tabs.setCurrentIndex(1 if self.config == {} else 0)
        layout = QVBoxLayout(self)
        layout.addWidget(tabs)
        self.__set_dry_run(self.config.get(DRY_RUN_MODE, True))
        self.__update_detection_mode(0 if self.config.get(DETECTION_MODE, SIMPLE) == SIMPLE else 1)

    def __get_run_tab(self):
        run_tab = QWidget()
        run_layout = QVBoxLayout(run_tab)
        run_layout.addWidget(QLabel("Run mode:"))

        self.dry_run_dropdown = QComboBox()
        self.dry_run_dropdown.addItems(["Dry mode", "Create mode"])
        self.dry_run_dropdown.currentIndexChanged.connect(self.__update_dry_run_checkbox)
        run_layout.addWidget(self.dry_run_dropdown)

        self.run_output = QPlainTextEdit()
        self.run_output.setPlaceholderText("Run output will appear here…")
        self.run_output.setReadOnly(True)
        run_layout.addWidget(self.run_output, 1)

        run_button = QPushButton("Run")
        run_button.clicked.connect(self.__run_script)
        run_layout.addWidget(run_button)
        return run_tab

    def __get_settings_tab(self):
        settings_tab = QWidget()
        settings_layout = QVBoxLayout(settings_tab)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        form_widget = QWidget()
        form = QFormLayout(form_widget)
        scroll.setWidget(form_widget)
        settings_layout.addWidget(scroll)

        self.__add_text_field(form, DIRECTORY_PATH, "Input vault path", browse=True)
        self.__add_text_field(form, OUTPUT_PATH, "Output path", browse=True)
        self.__add_text_field(form, TAG, "Tag")

        self.detection_mode = (
            self.__add_combobox(form, DETECTION_MODE, "Detection mode",
                [SIMPLE, PATTERN], SIMPLE, self.__update_detection_mode,
        ))

        self.__add_text_field(form, QUESTION_REGEX, "Question regex")
        self.__add_text_field(form, ANSWERS_REGEX, "Answers regex")
        self.__add_text_field(form, MODULE_CODE_REGEX, "Module code regex")
        self.__add_multiline_field(form, EXCLUDED_FILE_PATHS, "Excluded file paths", is_path_list=True)
        self.__add_multiline_field(form, EXCLUDED_DIRECTORY_PATHS, "Excluded directory paths", is_path_list=True)
        self.__add_multiline_field(form, INVALID_CHARACTER_REPLACEMENTS, "Invalid character replacements", is_json=True)

        self.__add_checkbox(form, TAG_CARDS, "Tag cards")
        self.__add_checkbox(form, IGNORE_TAGGED_CARDS, "Ignore tagged cards")
        self.dry_run_checkbox = (
            self.__add_checkbox(form, DRY_RUN_MODE, "Dry run mode", True,
                self.__update_dry_run_dropdown
        ))
        self.__add_checkbox(form, HASH_FILES, "Hash files")
        self.__add_checkbox(form, LOGGING_ENABLED, "Enable logging", True)

        self.logging_level = (
            self.__add_combobox(form, LOGGING_LEVEL, "Logging level",
                ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
                "INFO"
        ))

        save_button = QPushButton("Save settings")
        save_button.clicked.connect(lambda: self.__save_config())
        settings_layout.addWidget(save_button)
        return settings_tab

    def __get_log_tab(self):
        log_tab = QWidget()
        log_layout = QVBoxLayout(log_tab)
        log_layout.addWidget(QLabel("Log file (last 100 lines):"))

        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumBlockCount(100)
        self.log_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.log_view.setStyleSheet("""
            QPlainTextEdit {
                font-family: "Consolas", "Menlo", monospace;
                font-size: 12pt;
            }
        """)
        log_layout.addWidget(self.log_view, 1)
        return log_tab

    def __add_text_field(self, form, key, label, browse=False):
        field = QLineEdit(str(self.config.get(key, "")))
        self.config_fields[key] = field

        if browse:
            row = QWidget()
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.addWidget(field)
            button = QPushButton("Browse…")
            button.clicked.connect(lambda k=key, f=field: self.__choose_folder(k, f))
            row_layout.addWidget(button)
            form.addRow(label, row)
        else:
            form.addRow(label, field)

    def __add_multiline_field(self, form, key, label, is_path_list=False, is_json=False):
        field = QPlainTextEdit()

        if is_path_list:
            value = self.config.get(key, [])
            field.setPlainText("\n".join(value))
            field.setPlaceholderText("Enter one path per line")
        elif is_json:
            value = self.config.get(key, {})
            field.setPlainText(json.dumps(value, ensure_ascii=False, indent=2))

        self.config_fields[key] = field
        form.addRow(label, field)

    def __add_checkbox(self, form, key, label, checked=False,
        state_changed: Callable[[bool], None] | None = None) -> QCheckBox:
        checkbox = QCheckBox()
        checkbox.setChecked(bool(self.config.get(key, checked)))
        if state_changed is not None:
            checkbox.stateChanged.connect(state_changed)

        self.config_fields[key] = checkbox
        form.addRow(label, checkbox)
        return checkbox

    def __add_combobox(self, form, key, label, items: Sequence[str],
        default: str, current_index_changed: Callable[[int], None] | None = None) -> QComboBox:
        combobox = QComboBox()
        combobox.addItems(items)
        combobox.setCurrentText(self.config.get(key, default))
        if current_index_changed is not None:
            combobox.currentIndexChanged.connect(current_index_changed)

        self.config_fields[key] = combobox
        form.addRow(label, combobox)
        return combobox

    def __choose_folder(self, key, field):
        title = "Select Obsidian vault" if key == DIRECTORY_PATH else "Select output folder"
        path = QFileDialog.getExistingDirectory(self, title, field.text())
        if path:
            field.setText(path)

    def __set_dry_run(self, enabled):
        self.dry_run_checkbox.blockSignals(True)
        self.dry_run_dropdown.blockSignals(True)
        self.dry_run_checkbox.setChecked(enabled)
        self.dry_run_dropdown.setCurrentIndex(0 if enabled else 1)
        self.dry_run_dropdown.blockSignals(False)
        self.dry_run_checkbox.blockSignals(False)

    def __update_dry_run_checkbox(self, index):
        self.dry_run_checkbox.blockSignals(True)
        self.dry_run_checkbox.setChecked(index == 0)
        self.dry_run_checkbox.blockSignals(False)
        self.__save_config(False)

    def __update_dry_run_dropdown(self, state):
        self.dry_run_dropdown.blockSignals(True)
        self.dry_run_dropdown.setCurrentIndex(0 if state else 1)
        self.dry_run_dropdown.blockSignals(False)

    def __update_detection_mode(self, index):
        self.detection_mode.blockSignals(True)
        read_only = self.detection_mode.itemText(index) != PATTERN
        for key in (QUESTION_REGEX, ANSWERS_REGEX):
            field = self.config_fields[key]
            field.setReadOnly(read_only)
            field.setStyleSheet("" if not read_only else "QLineEdit { background-color: #3a3a3a; color: #777; }")
        self.detection_mode.blockSignals(False)

    def __load_log(self):
        try:
            if self.config[LOGGING_ENABLED]:
                LoggingHelper.init_logger(self.config[LOGGING_LEVEL])
            else:
                LoggingHelper.disable_logger()

            self.log_view.setPlainText(open(LOGS_FILE, "r", encoding="utf-8").read())
            self.log_highlighter = LogHighlighter(self.log_view.document())
        except FileNotFoundError:
            raise FileNotFoundError(LOGS_FILE_NOT_FOUND)

    def __save_config(self, show_messages=True):
        updated_config = {}

        for key, field in self.config_fields.items():
            if isinstance(field, QCheckBox):
                updated_config[key] = field.isChecked()
            elif isinstance(field, QComboBox):
                updated_config[key] = field.currentText()
            elif isinstance(field, QPlainTextEdit):
                if key in ("excluded_file_paths", "excluded_directory_paths"):
                    text = field.toPlainText()
                    updated_config[key] = [
                        line.strip() for line in text.splitlines() if line.strip()
                    ]
                else:
                    try:
                        text = field.document().toRawText().replace("\u2029", "\n")
                        updated_config[key] = json.loads(text)
                    except json.JSONDecodeError as error:
                        QMessageBox.critical(self,"Invalid JSON",f"Check “{key}”.\n\n{error}")
                        return
            else:
                updated_config[key] = field.text()

        updated_config["_logging_level_comment"] = "Valid levels: DEBUG, INFO, WARNING, ERROR, CRITICAL"

        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as file_write:
                json.dump(updated_config, file_write, ensure_ascii=False, indent=2)
            self.config = updated_config
            self.__load_log()

            if show_messages:
                logging.info(CONFIG_FILE_SAVED)
                QMessageBox.information(self, "Saved", CONFIG_FILE_SAVED)
        except OSError as error:
            if show_messages:
                logging.error(f"{SAVING_SETTINGS_FAILED}: {error}")
                QMessageBox.critical(self, SAVING_SETTINGS_FAILED, str(error))

    def __run_script(self):
        try:
            self.run_output.setPlainText("")
            obsidian_to_study_deck = ObsidianToStudyDeck()
            self.run_output.setPlainText(obsidian_to_study_deck.execute())
        except Exception as error:
            QMessageBox.critical(self, "Error", str(error))
        finally:
            self.__load_log()
