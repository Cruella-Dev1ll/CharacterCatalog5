class ConsoleRenderer:
    """Displays character information in the console."""

    def show_welcome(self):
        print("=" * 60)
        print("             GENSHIN CHARACTER CATALOG")
        print("=" * 60)
        print("Welcome to Character Catalog!")
        print("Type 'help' to see available commands.")

    def show_help(self):
        print("""
AVAILABLE COMMANDS:

help                 - Show available commands
list                 - Display all saved characters
refresh              - Download characters from API
cache-images         - Download and cache character images
show <id>            - Show character information
create               - Create a new character
edit <id>            - Edit an existing character
delete <id>          - Delete a character
export               - Export data for graphical interface
exit                 - Exit application
""")

    def show_characters(self, characters):
        if not characters:
            print("The character catalog is empty.")
            return
        print("\nCHARACTER LIST")
        print("-" * 105)
        print(
            f"{'ID':<22}"
            f"{'NAME':<20}"
            f"{'VISION':<15}"
            f"{'WEAPON':<15}"
            f"{'NATION':<18}"
            f"{'RARITY':<8}"
        )
        print("-" * 105)

        for character in characters:
            print(
                f"{str(character.id or 'Unknown')[:20]:<22}"
                f"{str(character.name or 'Unknown')[:18]:<20}"
                f"{str(character.vision or 'Unknown')[:13]:<15}"
                f"{str(character.weapon or 'Unknown')[:13]:<15}"
                f"{str(character.nation or 'Unknown')[:16]:<18}"
                f"{str(character.rarity or 'Unknown'):<8}"
            )
        print("-" * 105)
        print(f"Total characters: {len(characters)}")

    def show_character(self, character):
        print("\nCHARACTER INFORMATION")
        print("-" * 50)

        print(f"ID:            {character.id}")
        print(f"Name:          {character.name}")
        print(f"Vision:        {getattr(character, 'vision', 'Unknown')}")
        print(f"Weapon:        {getattr(character, 'weapon', 'Unknown')}")
        print(f"Nation:        {getattr(character, 'nation', 'Unknown')}")
        print(f"Rarity:        {getattr(character, 'rarity', 'Unknown')}")
        print(f"Constellation: {getattr(character, 'constellation', 'Unknown')}")
        print(f"Birthday:      {getattr(character, 'birthday', 'Unknown')}")
        print(f"Affiliation:   {getattr(character, 'affiliation', 'Unknown')}")
        print(f"Description:   {getattr(character, 'description', 'No description')}")

        print("-" * 50)

    def show_message(self, message):
        print(f"\n{message}")

    def show_error(self, message):
        print(f"\nERROR: {message}")
