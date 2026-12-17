"""Read only explicitly supported receipt image types."""

import base64
from pathlib import Path

IMAGE_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}


def encode_file(path):
    return base64.b64encode(Path(path).read_bytes()).decode("ascii")


def list_files(dirpath):
    """Yield visible, non-symlink files whose signature agrees with the extension."""
    folder = Path(dirpath)
    for path in sorted(folder.iterdir()):
        if path.name.startswith(".") or path.is_symlink() or not path.is_file():
            continue
        media = IMAGE_TYPES.get(path.suffix.lower())
        if not media:
            continue
        with path.open("rb") as image:
            prefix = image.read(8)
        if (
            media == "image/jpeg"
            and prefix.startswith(b"\xff\xd8\xff")
            or media == "image/png"
            and prefix == b"\x89PNG\r\n\x1a\n"
        ):
            yield path.name, str(path)
