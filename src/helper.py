import logging
import hashlib
from src.const.paths import LOGS_FILE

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

        LoggingHelper.enable_logger()
        logging.basicConfig(
            level=logging_level_converter(),
            filename=LOGS_FILE,
            filemode="a",
            force=True,
            format="%(asctime)s [%(levelname)s]: %(message)s")

    @staticmethod
    def disable_logger():
        logging.disable()

    @staticmethod
    def enable_logger():
        logging.disable(logging.NOTSET)