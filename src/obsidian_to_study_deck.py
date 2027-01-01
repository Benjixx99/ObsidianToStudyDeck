import re
import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Iterator, Tuple
from src.const.config_ids import *
from src.const.messages import *
from src.const.detection_modes import *
from src.const.paths import CONFIG_FILE, HASH_OF_FILES_FILE
from src.helper import LoggingHelper, MarkDownHelper, HashHelper


class ObsidianToStudyDeck:
    """
    ObsidianToStudyDeck

    Parses Obsidian-style Markdown notes and converts them into a JSON format importable by the Study Deck flashcard app.
    """

    def __init__(self) -> None:
        config = dict()
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as file_read:
                config = json.load(file_read)
            self.__path = config[DIRECTORY_PATH]
            self.__output_path = config[OUTPUT_PATH]
            self.__tag = config[TAG]
            self.__detection_mode = config[DETECTION_MODE]
            self.__question_regex = config[QUESTION_REGEX]
            self.__answers_regex = config[ANSWERS_REGEX]
            self.__module_code_regex = config[MODULE_CODE_REGEX]
            self.__excluded_file_paths = config[EXCLUDED_FILE_PATHS]
            self.__excluded_directory_paths = config[EXCLUDED_DIRECTORY_PATHS]
            self.__invalid_character_replacements = config[INVALID_CHARACTER_REPLACEMENTS]
            self.__dry_run_mode = config[DRY_RUN_MODE]
            self.__tag_cards = config[TAG_CARDS]
            self.__ignore_tagged_cards = config[IGNORE_TAGGED_CARDS]
            self.__hash_files = config[HASH_FILES]
            self.output = ""
            if config[LOGGING_ENABLED]:
                LoggingHelper.init_logger(config[LOGGING_LEVEL])
            else:
                LoggingHelper.disable_logger()
        except FileNotFoundError:
            logging.critical(CONFIG_FILE_NOT_FOUND)
            raise FileNotFoundError(CONFIG_FILE_NOT_FOUND)
        except KeyError as error:
            message = f"Missing config key: {error.args[0]}"
            logging.critical(message)
            raise KeyError(message)

    def __get_module_code(self, line: str) -> str:
        match = re.search(self.__module_code_regex, line)
        return match.group().strip("()") if match else ""

    def __is_excluded_file_path(self, file_path: str) -> bool:
        if file_path in self.__excluded_file_paths:
            return True
        return False

    def __is_excluded_directory_path(self, directory_path: str) -> bool:
        if directory_path in self.__excluded_directory_paths:
            return True
        return False

    def __replace_invalid_characters(self, line: str) -> str:
        for character, replacement in dict(self.__invalid_character_replacements).items():
            if character not in line:
                continue
            logging.info("Line '%s' contains the character '%s'!", line.rstrip("\n")[:40], character)
            line = line.replace(character, replacement)
        return line

    def __hash_list_contains(self, file: str) -> bool:
        if not self.__hash_files:
            return False

        hash_list = dict()
        hash_file = HashHelper.file_hash(file)
        try:
            with open(HASH_OF_FILES_FILE, "r", encoding="utf-8") as file_read:
                content = file_read.read()
                hash_list = json.loads(content) if content.strip() != "" else {}
            if hash_file in hash_list.get("hash_list", ""):
                return True
        except FileNotFoundError:
            logging.warning("File not found: '%s'", HASH_OF_FILES_FILE)
            return False
        except json.JSONDecodeError:
            logging.warning("Not a valid json file: '%s'", HASH_OF_FILES_FILE)
        return False

    def __iterate_valid_files(self, logging_active: bool = False) -> Iterator[Tuple[Path, Path]]:
        root_path = Path(self.__path)
        if self.__path == "":
            logging.critical("Path is empty")
            raise FileNotFoundError("Path is empty")

        if not root_path.is_dir():
            logging.critical("%s is not a directory", self.__path)
            raise NotADirectoryError(f"{self.__path} is not a directory")

        for sub in root_path.iterdir():
            if not sub.is_dir():
                continue
            if self.__is_excluded_directory_path(str(sub)):
                if logging_active:
                    logging.info("%s is excluded", sub)
                continue
            if self.__get_module_code(sub.name) == "" and self.__module_code_regex != "":
                if logging_active:
                    logging.info("%s has no module code", sub.name)
                continue
            for file in sub.iterdir():
                if not file.is_file():
                    continue
                if self.__is_excluded_file_path(str(file)):
                    if logging_active:
                        logging.info("%s is excluded", file)
                    continue
                yield sub, file

    def __tagging_cards(self):
        """
        Add a tag to each card that has been added to study deck
        """

        def create_output(lines) -> str:
            result = ""
            previous_line = ""
            for line in lines:
                if (self.__detection_mode == PATTERN and line.rstrip().endswith("?")
                    and not self.__tag in previous_line):
                    result += f"{self.__tag}\n"
                elif (self.__detection_mode == SIMPLE and not line.isspace() and previous_line.isspace()
                      and not self.__tag in line):
                    result += f"{self.__tag}\n"
                result += line
                previous_line = line
            return result

        if not self.__tag_cards:
            return
        for _sub, file in self.__iterate_valid_files():
            try:
                with open(file, "r", encoding="utf-8") as file_read:
                    output = create_output(file_read)
                if self.__dry_run_mode:
                    self.output += output
                else:
                    with open(file, "w", encoding="utf-8") as file_write:
                        file_write.write(output)
            except (FileNotFoundError, PermissionError, UnicodeDecodeError) as error:
                logging.warning("Skipping %s: %s", file, error)

    def __hashing_files(self):
        """
        Create a hash list of all read files
        """
        if not self.__hash_files:
            return
        hash_list = [HashHelper.file_hash(str(file)) for _, file in self.__iterate_valid_files()]
        output = {"hash_list": hash_list}
        with open(HASH_OF_FILES_FILE, "w", encoding="utf-8") as file_write:
            json.dump(output, file_write, indent=2)

    def __map_module_to_file_content(self) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {}
        for sub, file in self.__iterate_valid_files(logging_active=True):
            if self.__hash_list_contains(str(file)):
                logging.info("List contains hash of file: %s", file)
                continue
            model_code = self.__get_module_code(sub.name)
            key = model_code if model_code != "" else sub.name
            content = result.setdefault(key, [])
            try:
                content.extend(file.read_text(encoding="utf-8").splitlines(keepends=True))
            except (FileNotFoundError, PermissionError, UnicodeDecodeError) as error:
                logging.warning("Skipping %s: %s", file, error)
        return result

    def __load_content_into_dictionary(self, content: list) -> dict:
        """
        :param content: content of the files
        :return: dictionary of the files. key = question, value = answers
        """

        def ignore_tagged_card(line: str, iterator) -> bool:
            if self.__ignore_tagged_cards and self.__tag in line:
                front: str = next(iterator)
                logging.info("Card with front '%s' is ignored", front.strip("\n"))
                return True
            return False

        def simple_mode():
            result = dict()
            ignore = False
            current_front = ""
            read_front = False
            content_iterator = iter(content)
            for line in content_iterator:  # type: str
                line = self.__replace_invalid_characters(line)

                if ignore_tagged_card(line, content_iterator):
                    ignore = True
                    read_front = False
                    continue

                if line.isspace():
                    read_front = False
                    ignore = False
                    continue

                if ignore:
                    continue

                if not read_front:
                    current_front = line
                    result[current_front] = ""
                    read_front = True
                    continue

                if read_front and current_front != "" and line != "":
                    result[current_front] += line + "\n"
            return result

        def pattern_mode():
            result = dict()
            ignore = False
            current_question = ""
            content_iterator = iter(content)
            for line in content_iterator:  # type: str
                line = self.__replace_invalid_characters(line)

                if ignore_tagged_card(line, content_iterator):
                    ignore = True
                    continue

                match = re.search(self.__question_regex, line)
                if ignore and not match:
                    continue

                if match:
                    current_question = match.group()
                    result[current_question] = ""
                    ignore = False

                match = re.search(self.__answers_regex, line)
                if match and current_question != "":
                    result[current_question] += match.group() + "\n"
            return result

        if self.__detection_mode == SIMPLE:
            return simple_mode()
        else:
            return pattern_mode()

    @staticmethod
    def __create_structured_data(data: dict) -> dict:
        """
        :param data: dictionary of the files. key = question, value = answers
        :return: dictionary that represents the structured data
        """

        def get_side(side_id: int, text: str, side: str, card_id: int) -> dict:
            if len(text) > 500:
                logging.warning("'%s...' has more than 500 characters", text[:40])
            elif text == "":
                logging.warning("'%s' has no text", side)
            result = dict()
            result["id"] = side_id
            result["text"] = MarkDownHelper.remove_escape_characters(text)
            result["side"] = side
            result["cardId"] = card_id
            return result

        structured_data = {
            "appName": "Obsidian to Study Deck",
            "version": 1,
            "textSides": []
        }
        id_counter = 1
        card_id_counter = 1
        for key, value in data.items():  # type: str, str
            text_sides = structured_data["textSides"]
            if not isinstance(text_sides, list):
                raise TypeError("textSides must be a list")
            text_sides.append(get_side(id_counter, key, "FRONT", card_id_counter))
            id_counter += 1
            text_sides.append(get_side(id_counter, value, "BACK", card_id_counter))
            id_counter += 1
            card_id_counter += 1

            if value == "":
                logging.warning("Back side of '%s' is empty!", key[:40])
        return structured_data

    def __create_json_file(self, structured_data: dict, module_code: str):
        """
        :param structured_data: data that can be converted to JSON
        """
        if not structured_data["textSides"]:
            logging.info("No data has been added to the structure with module code '%s'", module_code)
            return
        if self.__dry_run_mode:
            self.output += f"Module code: {module_code}"
            self.output += json.dumps(structured_data, indent=2)
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M")
            filename = os.path.join(f"{self.__output_path}", f"{timestamp}_{module_code}.json")
            with open(filename, "w", encoding="utf-8") as file_write:
                json.dump(structured_data, file_write, indent=2)
                self.output += f"Saved output file to {filename}"

    def execute(self):
        for module_code, content in self.__map_module_to_file_content().items():
            self.__create_json_file(
                structured_data=self.__create_structured_data(
                    data=self.__load_content_into_dictionary(content)
                ),
                module_code=module_code
            )
        self.__tagging_cards()
        self.__hashing_files()
        return self.output
