"""Make optional Twilight drinks safe in Create: Gears and Tavern 1.1.6."""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

UPSTREAM_SHA = "6bbb610bedd6b6ff35523fd65ba83c6ebca398fdf47440f27a20fa626ab6f5f0"
TARGET_SHA = "cd58b8f99d6c8085a66b3ed17a6dc3f469a3c517d36a5c7571b83a76a0ffdcec"
TAG = "data/create/tags/item/upright_on_belt.json"
BEFORE_SHA = "9d34e06bc67f4e8f3f497e84d16466a2cbf7e48cab50c7c7e057ed986dddcd13"
AFTER_SHA = "707fee3b3d57987efb424fe5345681397b32084eca94419bee88c37cf7f07388"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def patch(data):
    if digest(data) != BEFORE_SHA:
        raise ValueError("Unexpected upstream tag")
    tag = json.loads(data)
    tag["values"] = [
        {"id": value, "required": False}
        if isinstance(value, str) and value.startswith("kaleidoscope_twilight:") else value
        for value in tag["values"]
    ]
    result = (json.dumps(tag, indent=2, ensure_ascii=False) + "\n").encode()
    if digest(result) != AFTER_SHA:
        raise ValueError("Unexpected patched tag")
    return result


def build(upstream, output):
    if digest(upstream.read_bytes()) != UPSTREAM_SHA:
        raise ValueError("Unexpected author JAR")
    repository = Path(__file__).resolve().parents[3]
    output = output.resolve()
    if output.is_relative_to(repository) or output.exists():
        raise ValueError("Use a new output path outside the repository")
    buffer = BytesIO()
    with ZipFile(upstream) as source, ZipFile(buffer, "w") as target:
        if source.namelist().count(TAG) != 1:
            raise ValueError("Unexpected tag layout")
        target.comment = source.comment
        for entry in source.infolist():
            data = source.read(entry)
            target.writestr(entry, patch(data) if entry.filename == TAG else data)
    artifact = buffer.getvalue()
    actual = digest(artifact)
    if actual != TARGET_SHA:
        raise ValueError("Rebuilt JAR does not match the release lock")
    with output.open("xb") as stream:
        stream.write(artifact)
    print(actual, "whole release matches")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    build(args.upstream, args.output)


if __name__ == "__main__":
    main()
