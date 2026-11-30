
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


class GenshinAPI:
    """Client for the Genshin Impact public API."""

    BASE_URL = "https://genshin-api.deve.sh"

    def get_characters(self):
        """Download character summaries from the API."""

        url = f"{self.BASE_URL}/characters?details=true"

        request = Request(
            url,
            headers={
                "User-Agent": "CharacterCatalog/1.0",
                "Accept": "application/json"
            }
        )

        try:
            with urlopen(request, timeout=20) as response:
                data = json.loads(
                    response.read().decode("utf-8")
                )

            if isinstance(data, dict):
                characters = data.get("characters", [])
            elif isinstance(data, list):
                characters = data
            else:
                raise ValueError("Unexpected API response format")

            if not characters:
                raise ValueError("API returned an empty character list")

            return characters

        except HTTPError as error:
            raise RuntimeError(
                f"API HTTP error: {error.code}"
            ) from error

        except URLError as error:
            raise RuntimeError(
                f"Cannot connect to Genshin API: {error.reason}"
            ) from error

        except json.JSONDecodeError as error:
            raise RuntimeError(
                "API returned invalid JSON"
            ) from error

    def get_character(self, character_id):
        """Download detailed information about one character."""

        url = f"{self.BASE_URL}/characters/{character_id}"

        request = Request(
            url,
            headers={"User-Agent": "CharacterCatalog/1.0"}
        )

        try:
            with urlopen(request, timeout=20) as response:
                return json.loads(
                    response.read().decode("utf-8")
                )

        except HTTPError as error:
            raise RuntimeError(
                f"Character API error: HTTP {error.code}"
            ) from error

        except URLError as error:
            raise RuntimeError(
                f"Connection error: {error.reason}"
            ) from error
