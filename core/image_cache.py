import hashlib
import json
import mimetypes
import ssl
import certifi
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from core.paths import get_data_path, get_app_dir


class CharacterImageCache:
    """Downloads and stores character images locally"""

    def __init__(
        self,
        cache_dir=None,
        manifest_path=None
    ):
        self.cache_dir = Path(
            cache_dir or get_data_path("image_cache")
        )
        self.manifest_path = Path(
            manifest_path or get_data_path("image_cache.json")
        )
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.manifest_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )
        self.manifest = self._load_manifest()
        self.failed_urls = set()

    def _load_manifest(self):
        """Load the image cache index"""

        if not self.manifest_path.exists():
            return {}

        try:
            with self.manifest_path.open(
                "r",
                encoding="utf-8"
            ) as file:
                return json.load(file)

        except (json.JSONDecodeError, OSError):
            return {}

    def _save_manifest(self):
        """Save the image cache index"""

        with self.manifest_path.open(
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                self.manifest,
                file,
                ensure_ascii=False,
                indent=4
            )

    def get_local_path(self, image_url):
        """Return the local path if the image is already cached."""

        if not image_url:
            return None

        cached_path = self.manifest.get(image_url)

        if not cached_path:
            return None

        path = Path(cached_path)

        if not path.is_absolute():
            path = get_app_dir() / path

        if path.is_file():
            return str(path)

        return None

    def download_image(self, image_url):
        """Download an image or reuse an existing cached file."""

        if not image_url:
            return None

        existing_path = self.get_local_path(image_url)

        if existing_path:
            return existing_path

        # Skip URLs that have already failed during this session.
        if image_url in self.failed_urls:
            return None

        filename_hash = hashlib.sha256(
            image_url.encode("utf-8")
        ).hexdigest()

        request = Request(
            image_url,
            headers={
                "User-Agent": "CharacterCatalog/1.0"
            }
        )

        ssl_context = ssl.create_default_context(
            cafile=certifi.where()
        )

        try:
            with urlopen(
                    request,
                    timeout=20,
                    context=ssl_context
            ) as response:
                image_data = response.read()
                content_type = response.headers.get(
                    "Content-Type",
                    ""
                )

            if not content_type.startswith("image/"):
                self.failed_urls.add(image_url)
                return None

            extension = mimetypes.guess_extension(
                content_type.split(";")[0]
            )

            if not extension:
                extension = (
                        Path(image_url.split("?")[0]).suffix
                        or ".img"
                )

            filename = filename_hash + extension
            local_path = self.cache_dir / filename

            with local_path.open("wb") as file:
                file.write(image_data)

            self.manifest[image_url] = str(local_path)
            self._save_manifest()

            return str(local_path)

        except HTTPError as error:
            self.failed_urls.add(image_url)

            if error.code == 404:
                return None

            print(f"HTTP error {error.code}: {image_url}")
            return None

        except (URLError, TimeoutError, OSError) as error:
            self.failed_urls.add(image_url)
            print(f"Download error: {error}")
            return None

    def cache_characters(self, characters):
        """Cache portraits and icons for all characters"""
        downloaded = 0
        skipped = 0
        failed = 0

        for character in characters:
            image_urls = {
                character.image_card,
                character.image_icon,
                character.image_url
            }
            image_urls.discard("")

            for image_url in image_urls:
                if self.get_local_path(image_url):
                    skipped += 1
                    continue

                result = self.download_image(image_url)

                if result:
                    downloaded += 1
                else:
                    failed += 1

        return {
            "downloaded": downloaded,
            "skipped": skipped,
            "failed": failed,
            "invalid": len(self.failed_urls)
        }
