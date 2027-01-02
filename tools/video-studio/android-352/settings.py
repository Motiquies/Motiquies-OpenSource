"""Keep source, authorised recordings and local output in separate places."""
from pathlib import Path
from functools import lru_cache
import json
import os
import re

def output_path():
    if not __debug__:
        raise RuntimeError("Keep Python assertions enabled.")
    root = Path(os.environ["MQ_ANDROID_OUTPUT"]).resolve()
    if root == root.parent or any((parent / ".git").exists() for parent in (root, *root.parents)):
        raise ValueError("Select an output directory outside source control.")
    for key in ("MQ_ANDROID_CAPTURE", "MQ_BASE_REVIEW", "MQ_EXTRA_MUSIC", "MQ_VOICE_EDIT"):
        if key in os.environ:
            src = Path(os.environ[key]).resolve()
            if src.is_relative_to(root) or root.is_relative_to(src):
                raise ValueError(f"Separate output from {key}.")
    root.mkdir(parents=True, exist_ok=True)
    tag = root / ".mq-android-output"
    if not tag.exists():
        if any(root.iterdir()):
            raise ValueError("Use a new working directory.")
        with tag.open("x", encoding="ascii") as f:
            f.write("android-352\n")
    if tag.is_symlink() or tag.read_text(encoding="ascii") != "android-352\n":
        raise ValueError("Unrecognised working directory.")
    for subdir in ("proof", "review", "work", "delivery"):
        path = root / subdir
        if path.resolve() != path:
            raise ValueError("Use regular output directories.")
    return root

WORK = output_path()

@lru_cache
def music(episode):
    """The credit slot stays blank for a silent proof without a private edit."""
    sheet = os.environ.get("MQ_ANDROID_CREDITS")
    if not sheet:
        return []
    row = json.loads(Path(sheet).read_text("utf-8-sig"))[episode]
    title, artist, filename, digest = [row[k] for k in ("title", "artist", "file", "sha256")]
    if not all(isinstance(value, str) and value.strip() for value in (title, artist, filename, digest)):
        raise ValueError("Fill in the local recording metadata.")
    if not re.fullmatch("[a-fA-F0-9]{64}", digest) or Path(filename).name != filename or filename == "..":
        raise ValueError("Provide a local filename and SHA-256.")
    return [title, artist, filename, digest]

def subtitle(episode, field):
    value = music(episode)[field]
    # Leave more space around the separator when two long credits share a line.
    return value.replace(" / ", "  /  ") if field == 1 else value
