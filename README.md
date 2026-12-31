# ObsidianToStudyDeck

This Python tool converts Markdown notes into JSON format compatible with the Study Deck flashcard application. 
This makes it easy to turn your notes into a spaced repetition learning system.

## Note 

The tool is designed for Obsidian but works with any plain text Markdown file in the same format.

## Features

- Converts Obsidian Markdown notes to Study Deck–compatible JSON
- Supports two detection modes for identifying flashcard fronts and backs:
  - **Simple**: Uses blank lines to separate cards; the first line is the front and subsequent lines form the back
  - **Pattern**: Uses configurable `question_regex` and `answers_regex` patterns
- Lightweight and simple to use
- Designed for spaced repetition workflows

## Requirements

- Python 3.x
- Obsidian notes formatted for the selected detection mode

## Configuration

The tool uses a JSON config file (e.g., `config.json`) to define all settings. 

### Example Config (`config.json`):

```json
{
  "directory_path": "/path/to/your/Obsidian Vault/",
  "output_path": "/path/to/output/",
  "tag": "[added_to_study_deck]",
  "detection_mode": "Simple",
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
  "tag_cards": false,
  "ignore_tagged_cards": false,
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
| `tag`                            | Tag to add to processed cards                                                                   |
| `detection_mode`                 | Choose how cards are identified: Simple or Pattern                                              |
| `question_regex`                 | Regex pattern to match questions (ends with `?`)                                                |
| `answers_regex`                  | Regex pattern to match answers (starts with `-`)                                                |
| `module_code_regex`              | Regex to extract module codes (e.g., `(MP123)`)                                                 |
| `excluded_file_paths`            | Files to skip during conversion                                                                 |
| `excluded_directory_paths`       | Directories to skip during conversion                                                           |
| `invalid_character_replacements` | Replaces specified invalid characters with their mapped values                                  |
| `tag_cards`                      | When enabled, adds the configured `tag` to processed cards                                      |
| `ignore_tagged_cards`            | When enabled, skips cards that already contain the configured `tag`                             |
| `dry_run_mode`                   | Enable for testing without writing output                                                       |
| `hash_files`                     | When true, save file hashes to `hash_of_files.json` and skip unchanged files on subsequent runs |
| `logging_enabled`                | Enable logging to console                                                                       |
| `logging_level`                  | Logging verbosity (`INFO`, `DEBUG`, `WARNING`, etc.)                                            |

## Detection Modes

The tool offers two ways to identify the front & back of the cards in your notes. 
Set `detection_mode` in `config.json` to either `"Simple"` or `"Pattern"`.

### Simple Mode

In this mode, the tool relies on spacing rather than specific characters:
- The first line following an empty line is treated as the front of the card.
- All subsequent lines are added to the back of the card.
- A new empty line signals the start of a new card.

### Pattern Mode

In this mode, the tool uses `question_regex` and `answers_regex`, defined in your config, 
to identify the front and back of the cards.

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

## Example (Pattern)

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
