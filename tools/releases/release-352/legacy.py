"""Produce the optional 3.5.0 recovery helper and run local checks. No installation, network or publishing."""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import delta
import manual
import manual_qa
import verify
from inputs import (OLD, BASE, NEXT, LOCK, ROOT, ENGINE, Inputs, digest, fresh,
                    normal, pack_jar, require, write_json)


def build(paths, out_path, candidate=None):
    with fresh(out_path) as (work, out):
        paths.verify(old=True, build=True)
        old = delta.inventory(paths.standard350, OLD)
        base = delta.inventory(paths.standard351, BASE)
        delta.validate_history(paths, base)
        origin, initial, installed = work / "origin", work / "initial", work / "base"
        origin.mkdir()
        for name in (normal(BASE), *LOCK["signed351"]):
            shutil.copyfile(paths.signed351 / name, origin / name)
        shutil.copyfile(paths.engine, origin / ENGINE)
        verify.unpack_game(paths, paths.standard350, initial, old)
        verify.unpack_game(paths, paths.standard351, installed, base, (initial, old))
        tests = verify.setup_classes(paths, work, installed)
        report = {}
        if candidate is not None:
            changes = candidate.resolve() / "changes"
            require(changes.is_relative_to(ROOT) and changes.is_dir(), "Only an isolated locally compiled candidate")
            sample = work / "installed"
            manual_qa.copied_game(installed, sample)
            for key in sorted(changes.rglob("*")):
                if key.is_file():
                    dst = sample / key.relative_to(changes)
                    require(not dst.is_file() or dst.stat().st_nlink == 1, "Shared QA file")
                    shutil.copyfile(key, dst)
            report[NEXT] = manual_qa.checks(paths, work, tests, origin, initial, sample, NEXT)
        jar = out / manual.HELPER_JAR
        jar.write_bytes(manual.helper(paths, work))
        report[OLD] = manual_qa.checks(paths, work, tests, origin, initial, initial, OLD, jar)
        text = (manual.REPAIR / "legacy-350.txt").read_bytes()
        bundle = out / "Motiquies-3.5.0-Legacy-Hold-Check-LOCAL-QA.zip"
        bundle.write_bytes(pack_jar({jar.name: jar.read_bytes(), "使用说明.txt": text}))
        for file in (jar, bundle):
            (out / (file.name + ".sha256")).write_bytes((digest(file) + "  " + file.name + "\n").encode())
        report.update({"published": False, "signed": False, "helper_sha256": digest(jar),
                       "bundle_sha256": digest(bundle), "helper_size": jar.stat().st_size})
        write_json(out / "verification.json", report)
    print("Helper and report ready for local review:", out_path.resolve())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--inputs", type=Path)
    cli.add_argument("--out", required=True, type=Path)
    cli.add_argument("--candidate", type=Path, help="Optional locally compiled 3.5.2 layer to test first")
    args = cli.parse_args()
    build(Inputs(args.inputs), args.out, args.candidate)
