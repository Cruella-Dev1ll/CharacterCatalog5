from cli.parser import ArgsParser
from cli.renderer import ConsoleRenderer
from cli.commands import CharacterCommandStrategy
from core.image_cache import CharacterImageCache
from core.repository import JsonCharacterRepository
from core.catalog_service import CatalogService
from core.genshin_api import GenshinAPI
from core.character_parser import CharacterParser
from core.paths import get_data_path

class CLIApplication:
    """Main facade of Character Catalog."""

    def __init__(self):
        self.repository = JsonCharacterRepository(
            get_data_path("characters.json")
        )

        self.service = CatalogService(self.repository)
        self.renderer = ConsoleRenderer()
        self.command_parser = ArgsParser()

        self.api = GenshinAPI()
        self.character_parser = CharacterParser()
        self.image_cache = CharacterImageCache()
        self.strategy = CharacterCommandStrategy(
            self.service,
            self.renderer,
            self.api,
            self.character_parser,
            self.image_cache
        )

    def run(self):
        self.renderer.show_welcome()

        while True:
            try:
                raw_command = input(
                    "\ncharacter-catalog> "
                ).strip()

                if not raw_command:
                    continue

                if raw_command.lower() in ("exit", "quit"):
                    self.renderer.show_message(
                        "Thank you for using Character Catalog!"
                    )
                    break

                command, args = self.command_parser.parse(
                    raw_command
                )

                self.strategy.execute(command, args)

            except (ValueError, KeyError, RuntimeError) as error:
                self.renderer.show_error(str(error))

            except OSError as error:
                self.renderer.show_error(
                    f"File operation failed: {error}"
                )

            except KeyboardInterrupt:
                self.renderer.show_message(
                    "\nApplication interrupted."
                )
                break
