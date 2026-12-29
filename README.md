# ObsidianToStudyDeck

This Python tool parses structured question–answer pairs written in Markdown from Obsidian and transforms them into a JSON format compatible with the Study Deck flashcard application. It automates flashcard creation, making it easy to turn your notes into a spaced repetition learning system.

## Note 
The tool is designed for Obsidian but works with any plain text Markdown file in the same format.
## Features

- Converts Obsidian Markdown notes to Study Deck–compatible JSON
- Parses question–answer pairs automatically using configurable regex patterns
- Lightweight and simple to use
- Designed for spaced repetition workflows

## Requirements

- Python 3.x
- Obsidian notes structured with question–answer pairs matching the regex patterns in your config

## Configuration

The tool uses a JSON config file (e.g., `config.json`) to define all settings. 

### Example Config (`config.json`):

```json
{
  "directory_path": "/path/to/your/Obsidian Vault/",
  "output_path": "/path/to/output/",
  "tag": "[added_to_study_deck]",
  "question_regex": "^[\\wÄÜÖäüöß<>=!_.,:;*+(){}%/\\\\\\[\\]\\-\\\"' ]+\\?",
  "answers_regex": "^-[\\wÄÜÖäüöß<>=!_.,:;*+(){}%/\\\\\\[\\]\\-\\\"' ]+",
  "module_code_regex": "\\(\\w+\\)",
  "excluded_file_paths": [
    "/path/to/your/Obsidian Vault/Example File.md"
  ],
  "excluded_directory_paths": [
    "/path/to/your/Obsidian Vault/Example Directory"
  ], 
   "invalid_character_replacements": {
    "–": "-",
    "`": ""
  },
  "tag_questions": false,
  "ignore_tagged_questions": false,
  "dry_run_mode": true,
  "hash_files": false,
  "logging_enabled": true,
  "logging_level": "INFO"
}
```

### Key Config Options:

| Option                           | Description                                                                                     |
|----------------------------------|-------------------------------------------------------------------------------------------------|
| `directory_path`                 | Path to your Obsidian vault                                                                     |
| `output_path`                    | Path where the JSON output will be saved                                                        |
| `tag`                            | Tag to add to processed notes                                                                   |
| `question_regex`                 | Regex pattern to match questions (ends with `?`)                                                |
| `answers_regex`                  | Regex pattern to match answers (starts with `-`)                                                |
| `module_code_regex`              | Regex to extract module codes (e.g., `(MP123)`)                                                 |
| `excluded_file_paths`            | Files to skip during conversion                                                                 |
| `excluded_directory_paths`       | Directories to skip during conversion                                                           |
| `invalid_character_replacements` | Replaces specified invalid characters with their mapped values                                  |
| `dry_run_mode`                   | Enable for testing without writing output                                                       |
| `hash_files`                     | When true, save file hashes to `hash_of_files.json` and skip unchanged files on subsequent runs |
| `logging_enabled`                | Enable logging to console                                                                       |
| `logging_level`                  | Logging verbosity (`INFO`, `DEBUG`, `WARNING`, etc.)                                            |

## Usage

1. Clone this repository:
   ```bash
   git clone https://github.com/Benjixx99/ObsidianToStudyDeck.git
   cd ObsidianToStudyDeck
   ```

2. Edit `config.json` with your Obsidian vault path and output path.

3. Run the converter:
   ```bash
   python main.py
   ```
   Or launch the graphical interface:
   ```bash
   python main.py --gui
   ```

4. Import the resulting JSON file into [Study Deck](https://github.com/Benjixx99/StudyDeck).

## Example

### Input (Markdown):

```markdown
What is Python?
- Python is an interpreted programming language

What is the capital of Italy?
- Rome
```

### Output (JSON):

```json
{
  "appName": "Obsidian to Study Deck",
  "version": 1,
  "textSides": [
    {
      "id": 1,
      "text": "What is Python?",
      "side": "FRONT",
      "cardId": 1
    },
    {
      "id": 2,
      "text": "- Python is a interpreted programming language",
      "side": "BACK",
      "cardId": 1
    },
    {
      "id": 3,
      "text": "What is the capital of Italy?",
      "side": "FRONT",
      "cardId": 2
    },
    {
      "id": 4,
      "text": "- Rome",
      "side": "BACK",
      "cardId": 2
    }
  ]
}
```

## Contact

If you want to contact me send an e-mail to: anon_writer@use.startmail.com
