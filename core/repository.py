import json
from pathlib import Path
from core.models import Character

class JsonCharacterRepository:
    """Stores and retrieves characters using JSON"""

    def __init__(self, file_path):
        self.file_path = Path(file_path)

        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )
        if not self.file_path.exists():
            self.save_all([])

    def get_all(self):
        try:
            with self.file_path.open(
                "r",
                encoding="utf-8"
            ) as file:
                data = json.load(file)
            return [
                Character.from_dict(item)
                for item in data
            ]
        except json.JSONDecodeError as error:
            raise ValueError(
                "The character data file contains invalid JSON"
            ) from error

    def save_all(self, characters):
        with self.file_path.open(
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                [character.to_dict() for character in characters],
                file,
                ensure_ascii=False,
                indent=4
            )
