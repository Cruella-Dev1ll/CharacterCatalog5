import os
import subprocess
import sys
from core.models import Character
from core.models import Character

class CharacterCommandStrategy:
    """Executes commands related to character management"""

    def __init__(
            self,
            service,
            renderer,
            api,
            parser,
            image_cache
    ):
        self.service = service
        self.renderer = renderer
        self.api = api
        self.parser = parser
        self.image_cache = image_cache
        self.commands = {
            "help": self.help,
            "list": self.list_characters,
            "refresh": self.refresh,
            "cache-images": self.cache_images,
            "show": self.show_character,
            "create": self.create_character,
            "edit": self.edit_character,
            "delete": self.delete_character,
            "export": self.export,
        }

    def execute(self, command, args):
        action = self.commands.get(command)

        if action is None:
            raise ValueError(
                f"Unknown command: {command}. Type 'help'"
            )

        action(args)

    def help(self, args):
        self.renderer.show_help()

    def list_characters(self, args):
        if args:
            raise ValueError("Usage: list")

        characters = self.service.get_all()
        self.renderer.show_characters(characters)

    def refresh(self, args):
        if args:
            raise ValueError("Usage: refresh")

        self.renderer.show_message(
            "Connecting to Genshin Impact API..."
        )

        characters = self.service.refresh_from_api(
            self.api,
            self.parser
        )

        self.renderer.show_message(
            f"Successfully loaded {len(characters)} characters from API."
        )

        self.renderer.show_characters(characters)

    def show_character(self, args):
        if len(args) != 1:
            raise ValueError("Usage: show <id>")

        character_id = args[0].strip().lower()

        try:
            character = self.service.get_by_id(character_id)

        except KeyError:
            self.renderer.show_error(
                f"Character '{character_id}' is not in the local catalog."
            )
            return

        if character.source == "api":
            try:
                details = self.api.get_character(character.id)
                updated_character = self.parser.parse_one(details)

                # Preserve the original ID so the update finds the record.
                updated_character.id = character.id

                self.service.update(updated_character)
                character = updated_character

            except (RuntimeError, KeyError, ValueError) as error:
                self.renderer.show_error(
                    f"Could not update remote details: {error}"
                )
                self.renderer.show_message(
                    "Showing saved character information instead."
                )

        # Display character information in the console.
        self.renderer.show_character(character)

        # Find the character image in the local cache.
        image_urls = [
            getattr(character, "image_card", None),
            getattr(character, "image_url", None),
            getattr(character, "image_icon", None)
        ]

        image_path = None

        for image_url in image_urls:
            if image_url:
                image_path = self.image_cache.get_local_path(image_url)
                if image_path:
                    break

        if not image_path:
            self.renderer.show_message(
                "Character image is not cached. Run 'cache-images' first."
            )
            return

        # Open the image using the operating system's default image viewer
        try:
            if sys.platform.startswith("win"):
                os.startfile(image_path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", image_path])
            else:
                subprocess.Popen(["xdg-open", image_path])

            self.renderer.show_message(
                "Opening character image..."
            )
        except OSError as error:
            self.renderer.show_error(
                f"Could not open character image: {error}"
            )

    def create_character(self, args):
        if args:
            raise ValueError("Usage: create")

        self.renderer.show_message(
            "Creating a new character."
        )

        name = input("Name: ").strip()

        if not name:
            self.renderer.show_error("Name cannot be empty.")
            return

        vision = input("Vision: ").strip() or "Unknown"
        weapon = input("Weapon: ").strip() or "Unknown"
        nation = input("Nation: ").strip() or "Unknown"
        description = input("Description: ").strip()
        image_url = input("Image URL: ").strip()

        character = Character(
            id=self.service.next_id(),
            name=name,
            species="Human",
            role=weapon,
            description=description,
            image_url=image_url,
            vision=vision,
            weapon=weapon,
            nation=nation,
            image_card=image_url,
            source="local"
        )

        self.service.create(character)

        self.renderer.show_message(
            f"Character '{name}' created successfully."
        )

    def edit_character(self, args):
        if len(args) != 1:
            raise ValueError("Usage: edit <id>")

        character = self.service.get_by_id(args[0])

        self.renderer.show_message(
            "Leave a field empty to keep its current value."
        )

        name = input(f"Name [{character.name}]: ").strip()
        vision = input(f"Vision [{character.vision}]: ").strip()
        weapon = input(f"Weapon [{character.weapon}]: ").strip()
        nation = input(f"Nation [{character.nation}]: ").strip()
        description = input(
            f"Description [{character.description}]: "
        ).strip()
        image_url = input(
            f"Image URL [{character.image_url}]: "
        ).strip()

        updated = Character(
            id=character.id,
            name=name or character.name,
            species=character.species,
            role=weapon or character.role,
            description=description or character.description,
            image_url=image_url or character.image_url,
            vision=vision or character.vision,
            weapon=weapon or character.weapon,
            nation=nation or character.nation,
            rarity=character.rarity,
            constellation=character.constellation,
            birthday=character.birthday,
            affiliation=character.affiliation,
            image_card=image_url or character.image_card,
            image_icon=character.image_icon,
            source=character.source
        )

        self.service.update(updated)

        self.renderer.show_message(
            "Character updated successfully."
        )

    def delete_character(self, args):
        if len(args) != 1:
            raise ValueError("Usage: delete <id>")

        character = self.service.get_by_id(args[0])

        confirmation = input(
            f"Delete {character.name}? (y/n): "
        ).strip().lower()

        if confirmation == "y":
            self.service.delete(character.id)
            self.renderer.show_message(
                "Character deleted successfully."
            )
        else:
            self.renderer.show_message("Deletion cancelled.")

    def export(self, args):
        if args:
            raise ValueError("Usage: export")

        path = self.service.export_for_gui()

        self.renderer.show_message(
            f"Character data exported to {path}"
        )

    def cache_images(self, args):
        if args:
            raise ValueError("Usage: cache-images")

        characters = self.service.get_all()

        if not characters:
            self.renderer.show_message(
                "The character catalog is empty"
            )
            return
        self.renderer.show_message(
            "Starting character image caching..."
        )
        result = self.image_cache.cache_characters(
            characters
        )
        self.renderer.show_message(
            "Image caching completed"
        )
        self.renderer.show_message(
            f"Downloaded: {result['downloaded']}"
        )
        self.renderer.show_message(
            f"Already cached: {result['skipped']}"
        )
        self.renderer.show_message(
            f"Failed: {result['failed']}"
        )
        self.renderer.show_message(
            f"Invalid URLs: {result['invalid']}"
        )

