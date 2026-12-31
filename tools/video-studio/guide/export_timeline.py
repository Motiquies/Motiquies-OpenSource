"""Rebuild navigation and captions from the same scene definitions used by the camera."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from package_film import T, cards, write_notes


def export():
    out = {"frame_rate": 60, "frames": 0, "chapters": 0, "subtitles": 0, "srt": {}}
    out["chapter_sha256"] = {}
    for episode in sorted(T, key=lambda item: item.key):
        chapters, lines, sections = cards(episode)
        if not (
            episode.length > 0
            and chapters
            and lines
            and sections
            and len(sections) == len(chapters)
        ):
            raise ValueError(f"Empty or incomplete episode {episode.key}")
        if episode.key in out["srt"]:
            raise ValueError(f"Repeated episode key {episode.key}")
        if any(not 0 <= frame < episode.length for frame, _ in chapters):
            raise ValueError(f"Invalid chapter start {episode.key}")
        out["chapter_sha256"][episode.key] = hashlib.sha256(
            json.dumps(chapters, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        write_notes(episode)
        out["frames"] += episode.length
        out["chapters"] += len(chapters)
        out["subtitles"] += len(lines)
        out["srt"][episode.key] = hashlib.sha256(episode.sub.read_bytes()).hexdigest()
    Path("timeline.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf8")
    print(out["frames"], out["chapters"], out["subtitles"])


if __name__ == "__main__":
    export()
