
from core.models import Character


class CharacterParser:
    """Converts API JSON data into Character objects."""

    @staticmethod
    def parse_one(data):
        if not isinstance(data, dict):
            raise ValueError("Character data must be a JSON object")

        character_id = (
            data.get("key")
            or data.get("id")
            or data.get("name", "").lower().replace(" ", "-")
        )

        name = data.get("name")

        if not character_id or not name:
            raise ValueError("Character ID or name is missing")

        images = data.get("img") or data.get("images") or {}

        if not isinstance(images, dict):
            images = {}

        image_card = (
            images.get("card")
            or images.get("portrait")
            or images.get("icon")
            or ""
        )

        image_icon = (
            images.get("icon")
            or images.get("portrait")
            or image_card
        )

        description = data.get("description", "")

        if not description:
            description = data.get("title", "No description available")

        return Character(
            id=str(character_id),
            name=name,
            species=data.get("species", "Human"),
            role=data.get("weapon", "Unknown"),
            description=description,
            image_url=image_card,
            vision=data.get("vision") or "Unknown",
            weapon=data.get("weapon") or "Unknown",
            nation=data.get("nation") or "Unknown",
            rarity=data.get("rarity") or 0,
            constellation=data.get("constellation") or "Unknown",
            birthday=data.get("birthday") or "Unknown",
            affiliation=data.get("affiliation") or "Unknown",
            image_card=image_card,
            image_icon=image_icon,
            source="api"
        )

    @classmethod
    def parse_many(cls, data):
        if not isinstance(data, list):
            raise ValueError("Expected a list of characters")

        result = []

        for item in data:
            try:
                result.append(cls.parse_one(item))
            except (ValueError, TypeError, AttributeError):
                continue

        if not result:
            raise ValueError("No valid characters were found in JSON")

        return result
