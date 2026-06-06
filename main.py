import re
import os
import json
import logging
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Iterator, Tuple

class ObsidianToStudyDeck:
    """
    ObsidianToStudyDeck

    Parses Obsidian-style Markdown notes and converts them into a JSON format importable by the Study Deck flashcard app.
    """

    def __init__(self) -> None:
        config = dict()
        try:
            with open("config.json", "r", encoding="utf-8") as file_read:
                config = json.load(file_read)
            self.__path = config["directory_path"]
            self.__output_path = config["output_path"]
            self.__tag = config["tag"]
            self.__question_regex = config["question_regex"]
            self.__answers_regex = config["answers_regex"]
            self.__module_code_regex = config["module_code_regex"]
            self.__excluded_file_paths = config["excluded_file_paths"]
            self.__excluded_directory_paths = config["excluded_directory_paths"]
            self.__dry_run_mode = config["dry_run_mode"]
            self.__tag_questions = config["tag_questions"]
            self.__ignore_tagged_questions = config["ignore_tagged_questions"]
            self.__hash_files = config["hash_files"]
            if config["logging_enabled"]:
                LoggingHelper.init_logger(config["logging_level"])
        except FileNotFoundError:
            raise FileNotFoundError("File not found: config.json")
        except KeyError as error:
            raise KeyError(f"Missing config key: {error.args[0]}")

    def __get_module_code(self, line: str):
        match = re.search(self.__module_code_regex, line)
        return match.group().strip("()") if match else ""

    def __is_excluded_file_path(self, file_path: str) -> bool:
        if file_path in self.__excluded_file_paths:
            return True
        return False

    def __is_excluded_directory_path(self, directory_path: str) -> bool:
        if directory_path in self.__excluded_file_paths:
            return True
        return False

    @staticmethod
    def __hash_list_contains(file: str) -> bool:
        hash_list = dict()
        hash_file = HashHelper.file_hash(file)
        try:
            with open("hash_of_files.json", "r", encoding="utf-8") as file_read:
                hash_list = json.load(file_read)
            if hash_file in hash_list["hash_list"]:
                return True
        except FileNotFoundError:
            logging.warning("File not found: hash_of_files.json")
            return False
        return False

    def __iterate_valid_files(self, logging_active: bool = False) -> Iterator[Tuple[Path, Path]]:
        root_path = Path(self.__path)
        if not root_path.is_dir():
            raise NotADirectoryError(f"{self.__path} is not a directory")

        for sub in root_path.iterdir():
            if not sub.is_dir():
                continue
            if self.__is_excluded_directory_path(str(sub)):
                if logging_active:
                    logging.info("%s is excluded", sub)
                continue
            if self.__get_module_code(sub.name) == "":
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

    def __map_module_to_file_content(self) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {}
        for sub, file in self.__iterate_valid_files(logging_active=True):
            if self.__hash_list_contains(str(file)) and self.__hash_files:
                logging.info("List contains hash of file: %s", file)
                continue
            key = self.__get_module_code(sub.name)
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
        result = dict()
        ignore = False
        current_question = ""
        content_iterator = iter(content)
        for line in content_iterator:  # type: str
            if self.__ignore_tagged_questions and self.__tag in line:
                question: str = next(content_iterator)
                logging.info("Question %s is ignored", question.strip("\n"))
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

    @staticmethod
    def __create_structured_data(data: dict) -> dict:
        """
        :param data: dictionary of the files. key = question, value = answers
        :return: dictionary that represents the structured data
        """

        def get_side(side_id: int, text: str, side: str, card_id: int) -> dict:
            if len(text) > 500:
                logging.warning("%s... has more than 500 characters", text[:40])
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
        return structured_data

    def __tagging_questions(self):
        """
        Add a tag to each question that has been added to study deck
        """

        def create_output(lines) -> str:
            result = ""
            previous_line = ""
            for line in lines:
                if line.rstrip().endswith("?") and not self.__tag in previous_line:
                    result += f"{self.__tag}\n"
                result += line
                previous_line = line
            return result

        if not self.__tag_questions:
            return
        for _sub, file in self.__iterate_valid_files():
            try:
                with open(file, "r", encoding="utf-8") as file_read:
                    output = create_output(file_read)
                if self.__dry_run_mode:
                    print(output)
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
        with open("hash_of_files.json", "w", encoding="utf-8") as file_write:
            json.dump(output, file_write, indent=2)

    def __create_json_file(self, structured_data: dict, module_code: str):
        """
        :param structured_data: data that can be converted to JSON
        """
        if not structured_data["textSides"]:
            logging.info("No data has been added to the structure with module code %s", module_code)
            return
        if self.__dry_run_mode:
            print(json.dumps(structured_data, indent=2))
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M")
            filename = os.path.join(f"{self.__output_path}", f"{timestamp}_{module_code}.json")
            with open(filename, "w", encoding="utf-8") as file_write:
                json.dump(structured_data, file_write, indent=2)
                logging.info("Saved structured data to %s", filename)

    def execute(self):
        for module_code, content in self.__map_module_to_file_content().items():
            self.__create_json_file(
                structured_data=self.__create_structured_data(
                    data=self.__load_content_into_dictionary(content)
                ),
                module_code=module_code
            )
        self.__tagging_questions()
        self.__hashing_files()


class MarkDownHelper:
    @staticmethod
    def remove_escape_characters(line: str) -> str:
        markdown_unescape_map = {
            r"\`": "`", r"\*": "*", r"\_": "_", r"\{": "{", r"\}": "}", r"\[": "[", r"\]": "]",
            r"\(": "(", r"\)": ")", r"\#": "#", r"\+": "+", r"\-": "-", r"\.": ".", r"\!": "!",
            r"\<": "<", r"\>": ">", r"\=": "=", r"\\": "\\",
        }
        result = line
        for old, new in markdown_unescape_map.items():
            result = result.replace(old, new)
        return result


class HashHelper:
    @staticmethod
    def file_hash(path: str, algorithm: str = 'sha256', chunk_size: int = 8192) -> str:
        hash_object = hashlib.new(algorithm)
        with open(path, "rb") as file:
            for chunk in iter(lambda: file.read(chunk_size), b""):
                hash_object.update(chunk)
        return hash_object.hexdigest()


class LoggingHelper:
    @staticmethod
    def init_logger(level: str = "INFO"):

        def logging_level_converter():
            if level == "DEBUG":
                return logging.DEBUG
            elif level == "INFO":
                return logging.INFO
            elif level == "WARNING":
                return logging.WARNING
            elif level == "ERROR":
                return logging.ERROR
            elif level == "CRITICAL":
                return logging.CRITICAL
            else:
                return logging.NOTSET

        logging.basicConfig(
            level=logging_level_converter(),
            filename="logs.log",
            filemode="a",
            format="%(asctime)s [%(levelname)s]: %(message)s")


def main():
    """
    main function of the program
    """
    obsidian_to_study_deck = ObsidianToStudyDeck()
    obsidian_to_study_deck.execute()


if __name__ == "__main__":
    main()
