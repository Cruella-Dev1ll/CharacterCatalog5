import json
from pathlib import Path
from core.paths import get_data_path

class CatalogService:
    """Business logic for character catalog."""

    def __init__(self, repository):
        self.repository = repository

    def get_all(self):
        return self.repository.get_all()

    def get_by_id(self, character_id):
        characters = self.get_all()
        search_id = str(character_id).strip().lower()

        for character in characters:
            current_id = str(character.id).strip().lower()
            current_name = str(character.name).strip().lower()

            if current_id == search_id or current_name == search_id:
                return character
        raise KeyError(f"Character '{character_id}' was not found")

    def next_id(self):
        characters = self.get_all()

        numeric_ids = [
            int(character.id)
            for character in characters
            if character.id.isdigit()
        ]

        return str(max(numeric_ids, default=0) + 1)

    def create(self, character):
        characters = self.get_all()

        if any(item.id == character.id for item in characters):
            raise ValueError("Character ID already exists")

        characters.append(character)
        self.repository.save_all(characters)

    def update(self, updated_character):
        characters = self.get_all()

        for index, character in enumerate(characters):
            if character.id == updated_character.id:
                characters[index] = updated_character
                self.repository.save_all(characters)
                return

        raise KeyError("Character was not found")

    def delete(self, character_id):
        characters = self.get_all()

        updated = [
            character for character in characters
            if character.id != str(character_id)
        ]

        if len(updated) == len(characters):
            raise KeyError("Character was not found")

        self.repository.save_all(updated)

    def refresh_from_api(self, api, parser):
        """Update API characters and preserve local characters."""

        raw_data = api.get_characters()
        api_characters = parser.parse_many(raw_data)

        local_characters = [
            character
            for character in self.get_all()
            if character.source != "api"
        ]

        updated_characters = local_characters + api_characters

        self.repository.save_all(updated_characters)

        return api_characters

    def export_for_gui(self):
        """Export normalized data for future graphical interface."""

        characters = self.get_all()

        output = get_data_path("gui_characters.json")
        output.parent.mkdir(parents=True, exist_ok=True)

        data = [
            character.to_dict()
            for character in characters
        ]

        with output.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

        return output
