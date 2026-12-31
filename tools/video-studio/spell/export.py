"""Rebuild the 1080p60 V44 export from verified video plates and an optional licensed soundtrack."""

from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent


def hash_file(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("ZH", "EN"))
    parser.add_argument("--clips", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--audio",
        type=Path,
        help="An authorized soundtrack aligned to the beginning of the original edit.",
    )
    parser.add_argument(
        "--reencode",
        action="store_true",
        help="Render all frames using libx264. Default copies the verified frames.",
    )
    parser.add_argument(
        "--v45-overlay",
        type=Path,
        help="Directory containing the verified V45 English replacement clips.",
    )
    args = parser.parse_args()
    if args.v45_overlay and args.language != "EN":
        parser.error("--v45-overlay requires EN")
    overlay = json.loads((ROOT / "V45-overlay.json").read_bytes()) if args.v45_overlay else {}
    chapters = "V45-EN.ffmeta" if args.v45_overlay else args.language + ".ffmeta"
    manifest = json.loads((ROOT / "render-inputs.json").read_bytes())
    names = json.loads((ROOT / (args.language + ".json")).read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.exists():
        parser.error("Choose a new output file")
    if not args.output.suffix.lower() == ".mp4":
        parser.error("Use an MP4 file")
    for path in (args.clips, args.v45_overlay, args.audio):
        if path and any(c in str(path.resolve()) for c in ("\r", "\n")):
            parser.error("Invalid input filename")
    with tempfile.TemporaryDirectory(prefix="motiquies-v44-") as temporary:
        sequence = Path(temporary) / "timeline.ffconcat"
        lines = ["ffconcat version 1.0"]
        for name in names:
            entry = manifest["clips"][name]
            root = args.clips
            filename = name
            if name in overlay:
                replacement = overlay[name]
                if replacement["frames"] != entry["frames"]:
                    raise ValueError("Replacement changes the edit length: " + name)
                root = args.v45_overlay
                filename = replacement["file"]
                entry = replacement
            path = (root / filename).resolve(strict=True)
            if (
                not path.is_relative_to(root.resolve())
                or path.stat().st_size != entry["bytes"]
                or hash_file(path) != entry["sha256"]
            ):
                raise ValueError("Unverified clip: " + name)
            quoted = path.as_posix().replace("'", "'\\\\''")
            lines += [f"file '{quoted}'", f"duration {entry['frames'] / manifest['fps']:.9f}"]
        sequence.write_text("\n".join(lines) + "\n", encoding="utf-8")
        command = [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-n",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            sequence,
        ]
        audio = args.audio is not None
        if audio:
            command += ["-i", args.audio.resolve(strict=True)]
        command += ["-f", "ffmetadata", "-i", ROOT / chapters, "-map", "0:v:0"]
        if audio:
            command += ["-map", "1:a:0", "-c:a", "aac", "-b:a", "320k"]
        metadata = str(2 if audio else 1)
        command += ["-map_metadata", metadata, "-map_chapters", metadata]
        if args.reencode:
            command += [
                "-threads",
                "2",
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "17",
                "-pix_fmt",
                "yuv420p",
                "-r",
                str(manifest["fps"]),
            ]
        else:
            command += ["-c:v", "copy"]
        command += [
            "-t",
            f"{manifest['frames'] / manifest['fps']:.9f}",
            "-movflags",
            "+faststart",
            args.output,
        ]
        subprocess.run(command, check=True)
    probe = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_streams",
                "-of",
                "json",
                args.output,
            ]
        )
    )["streams"][0]
    actual = (probe["width"], probe["height"], probe["avg_frame_rate"], int(probe["nb_frames"]))
    expected = (
        manifest["width"],
        manifest["height"],
        str(manifest["fps"]) + "/1",
        manifest["frames"],
    )
    if actual != expected:
        raise ValueError(f"Unexpected export: {actual}, expected: {expected}")
    print(args.language, actual, hash_file(args.output))


if __name__ == "__main__":
    run()
