"""Finish the audience edition from local renders and optionally an operator-supplied sound edit.

No audio, URLs or recording names are distributed in this module. Track references
are SHA-256 pinned. All time values in an edit are seconds except for frame counts.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import quiet
from trail_plan import FILMS

RATE = 48000
SAMPLES_PER_FRAME = RATE // 60


def digest(p):
    with p.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def run(*args, data=None):
    return subprocess.check_output(
        ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-xerror", *args],
        input=data,
    )


def track(plan, identity):
    return plan["resolved"][identity]


def load_edit(file):
    if not file:
        return None
    plan = json.loads(file.read_text("utf8"))
    resolved = {}
    for identity, record in plan["inputs"].items():
        path = Path(record["file"])
        if not path.is_absolute():
            path = file.parent / path
        if not path.is_file() or digest(path) != record["sha256"]:
            raise ValueError("Missing or changed input " + identity)
        resolved[identity] = path.resolve()
    plan["resolved"] = resolved
    used = set()
    if set(plan["cuts"]) - set(FILMS):
        raise ValueError("Unknown episode in cut sheet")
    for key, cuts in plan["cuts"].items():
        previous = -1
        for c in cuts:
            identity = c["id"]
            if identity not in resolved:
                raise ValueError("Unknown recording " + identity)
            mark = plan["inputs"][identity]["sha256"]
            if mark in used:
                raise ValueError("The same recording appears twice")
            used.add(mark)
            start = c["start"]
            if not (
                0 <= start < FILMS[key].length / 60
                and start > previous
                and 0 < c["duration"] <= FILMS[key].length / 60 - start + 0.00001
                and c["sourceIn"] >= 0
                and 0.95 <= c["speed"] <= 1.05
                and 0 < c["gain"] <= 16
                and 0 <= c["fadeIn"] <= c["duration"]
                and 0 <= c["fadeOut"] <= c["duration"]
            ):
                raise ValueError("Bad edit timing or gain in " + key)
            previous = start
    if plan.get("opening"):
        opener = plan["opening"]
        if opener not in resolved or plan["inputs"][opener]["sha256"] in used or "00" in plan["cuts"]:
            raise ValueError("The opening must have its own supplied recording")
    if plan.get("effects"):
        sounds = plan["effects"]
        for role in ("paper", "keys"):
            if sounds.get(role) not in resolved:
                raise ValueError("Missing effect " + role)
    return plan


def decode(path, edit):
    import numpy as np
    import soundfile as sf

    seconds, speed = edit["duration"], edit["speed"]
    with sf.SoundFile(path) as src:
        rate, channels = src.samplerate, src.channels
        start = round(edit["sourceIn"] * rate)
        if start:
            src.seek(start)
        raw = src.read(round(rate * (seconds * speed + 0.13)), dtype="float32", always_2d=True)
    if not np.isfinite(raw).all() or len(raw) < rate * (seconds * speed - 0.18):
        raise ValueError("Incomplete local recording " + path.name)
    limit = round(seconds * RATE)
    if rate == RATE and channels == 2 and speed == 1:
        return raw[:limit]
    filters = ["-af", f"atempo={speed}"] if speed != 1 else []
    output = run(
        "-filter_threads",
        "1",
        "-f",
        "f32le",
        "-ar",
        str(rate),
        "-ac",
        str(channels),
        "-i",
        "pipe:0",
        *filters,
        "-ar",
        str(RATE),
        "-ac",
        "2",
        "-f",
        "f32le",
        "pipe:1",
        data=memoryview(raw).cast("B"),
    )
    result = np.frombuffer(output, dtype="<f4").reshape(-1, 2)[:limit].copy()
    if len(result) < limit - 0.15 * RATE:
        raise ValueError("Short audio section after conversion")
    return result


def make_mix(film, plan, directory):
    import numpy as np
    import soundfile as sf

    import musiccut as audio

    stereo = np.zeros((SAMPLES_PER_FRAME * film.length, 2), np.float32)
    for edit in plan["cuts"].get(film.key, []):
        take = decode(track(plan, edit["id"]), edit)
        take *= edit["gain"]
        audio.fade(take, edit["fadeIn"], edit["fadeOut"])
        start = round(edit["start"] * RATE)
        size = min(len(take), len(stereo) - start)
        if "hold" in edit:
            pos, pause = (int(x) * SAMPLES_PER_FRAME for x in edit["hold"])
            mark = pos - start
            assert 3*RATE < mark < len(take)-3*RATE and pause > 0
            audio.fade(take[:mark], 0, 3.0)
            audio.fade(take[mark:], 2.7, 0)
            stereo[start:pos] += take[:mark]
            size = min(len(take) - mark, len(stereo) - pos - pause)
            stereo[pos+pause:pos+pause+size] += take[mark:mark+size]
        else:
            stereo[start : start + size] += take[:size]
        del take
    if plan.get("effects"):
        old = audio.home
        try:
            audio.home = directory
            audio.foley.cache_clear()
            for role in ("paper", "keys"):
                shutil.copyfile(track(plan, plan["effects"][role]), directory / (role + ".wav"))
            audio.cue_sounds(
                stereo,
                film.intimes,
                [film.prelude / 60 + 0.33] + [i[0] / 60 for i in film.points],
                film.finish / 60,
            )
            for frame, role, level in getattr(film, "insert_foley", []):
                audio.effects(stereo, frame / 60., role, level)
            audio.coda(stereo, film.finish / 60)
        finally:
            audio.foley.cache_clear()
            audio.home = old
    audio.dynamics(stereo)
    gain = plan.get("trimDb", {}).get(film.key, 0)
    if not math.isfinite(gain) or abs(gain) > 12:
        raise ValueError("Invalid mastering trim")
    stereo *= 10 ** (gain / 20)
    if not np.isfinite(stereo).all() or abs(stereo).max() >= 0.96:
        raise ValueError("Not enough output headroom for " + film.key)
    tmp = directory / "mix.wav"
    sf.write(tmp, stereo, RATE, "PCM_24")
    return tmp


def media_info(file):
    return json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-of",
                "json",
                "-show_entries",
                "stream=codec_type,codec_name,duration,nb_frames,avg_frame_rate,width,height,sample_rate,channels:chapter=start_time:chapter_tags=title",
                file,
            ]
        )
    )


def verify(film, src, dest, music):
    source, output = media_info(src), media_info(dest)
    streams = output["streams"]
    v = next(i for i in streams if i["codec_type"] == "video")
    a = [i for i in streams if i["codec_type"] == "audio"]
    if (int(v["nb_frames"]), v["avg_frame_rate"], v["width"], v["height"]) != (
        film.length,
        "60/1",
        1920,
        1080,
    ):
        raise ValueError("Unexpected video size, duration or frame rate")
    if len(a) != int(music):
        raise ValueError("Unexpected track count")
    if music and (
        a[0].get("channels") != 2
        or a[0]["codec_name"] != "aac"
        or a[0]["sample_rate"] != "48000"
        or abs(float(a[0]["duration"]) - film.length / 60) > 0.03
    ):
        raise ValueError("Expected an AAC stereo edit with matching duration")
    chapters = source["chapters"]
    if len(chapters) < 2 or len(chapters) != len(output["chapters"]):
        raise ValueError("Chapter count changed")
    for x, y in zip(chapters, output["chapters"]):
        if x.get("tags") != y.get("tags") or abs(float(x["start_time"]) - float(y["start_time"])) > 0.002:
            raise ValueError("Chapter title or time changed")

    def video_hash(path):
        return run("-i", path, "-map", "0:v:0", "-c", "copy", "-f", "hash", "-")

    if video_hash(src) != video_hash(dest):
        raise ValueError("The visual master changed during mixing")


def finish(key, dest, plan):
    film = FILMS[key]
    source = list(Path("deliver/分集").glob(key + "-*.silent.mp4"))
    subtitles = list(Path("deliver/分集字幕").glob(key + "-*.zh-CN.srt"))
    if len(source) != 1 or len(subtitles) != 1:
        raise ValueError("Expected one visual master and subtitle file for " + key)
    source, sub = source[0], subtitles[0]
    video_out, sub_out = dest / "分集" / film.file.name, dest / "分集字幕" / film.sub.name
    for out in (video_out, sub_out):
        if out.resolve() != out or out.exists():
            raise FileExistsError("Use a fresh output location for " + str(out))
        out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="local-mix-", dir=dest) as tmp:
        folder = Path(tmp)
        video = folder / "episode.mp4"
        opening = key == "00" and plan and plan.get("opening")
        scored = bool(plan and (opening or key in plan["cuts"] or plan.get("effects")))
        if not scored:
            shutil.copyfile(source, video)
        else:
            audio_file = track(plan, opening) if opening else make_mix(film, plan, folder)
            audio_args = ["-c:a", "copy"] if opening else ["-c:a", "aac", "-ar", "48000", "-b:a", "192k"]
            run(
                "-n",
                "-i",
                source,
                "-i",
                audio_file,
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-map_metadata",
                "0",
                "-map_chapters",
                "0",
                "-metadata",
                "title=动静交映入门指南 " + key + " · " + film.title,
                "-c:v",
                "copy",
                *audio_args,
                "-movflags",
                "+faststart",
                video,
            )
        verify(film, source, video, scored)
        with sub.open("rb") as inp, sub_out.open("xb") as output:
            shutil.copyfileobj(inp, output)
        os.replace(video, video_out)
        print(film.key, film.title, film.length, "frames checked", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("dest", type=Path)
    cli.add_argument("--edit", type=Path, help="Operator-supplied JSON with local recordings")
    cli.add_argument("--episodes", nargs="+", choices=tuple(FILMS))
    args = cli.parse_args()
    edit = load_edit(args.edit)
    folder = args.dest.resolve()
    if folder == Path("deliver").resolve():
        cli.error("Output belongs in a separate directory")
    for key in args.episodes or FILMS:
        finish(key, folder, edit)
