import shlex

class ArgsParser:
    """Parses commands entered by the user"""

    def parse(self, raw_string):
        parts = shlex.split(raw_string)

        if not parts:
            raise ValueError("Please enter a command")
        command = parts[0].lower()
        arguments = parts[1:]

        return command, arguments
