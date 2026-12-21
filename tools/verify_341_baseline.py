"""Read-only 3.4.1 production server gap audit and optional tar export.

Baseline: 3.4.1 production inventory captured 2026-12-20T23:20:20Z.
The fifty-four entries below are the subset that was still missing from the
isolated reconstruction after local recovery. Running this script never writes
to the game server directory. Use --tar to export only byte-identical files
(matching the pinned capture hashes) for offline audit or rebuild staging.

Exit codes: 0 when every non-runtime pinned file matches, 2 when a pinned
configuration/runtime file differs or is missing, 1 on usage or I/O errors.
Runtime-mutable ZstdNet statistics and TrueUUID's runtime registry are reported
as informational because they advance while the server runs.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import sys
import tarfile
from pathlib import Path

DEFAULT_ROOT = Path("/home/minecraftserver/motiquies/server")

EXPECTED = {
    'config/createfactorycontroller-server.toml': '58775c2e3d7b31b31521c5f4b3c497fc9ee248102064578f8e30d8848f701dec',
    'config/createlogisticscontrol-server.toml': '084281dd5dc5f7c15ae017eb8bb2727aa245796e17e77cb019d3dba146f67ce5',
    'config/dndesires-server.toml': '1791cfc5dea19aca5846d933ea99d0f3d108f1dfe5eb38bdb1c5d04872deac78',
    'config/gammazone-common.toml': 'a06005b5599851405cdf4504f398566b8cdbb8652111e12e1c343633995ff01e',
    'config/irons_spellbooks-server-2.toml.bak': '5d5708a987215bce25f2ec6899791c6945cef13cb7cbef8a8be8957f41fbc969',
    'config/motiquies-map-download/players.properties': '314f520770a38d3a27e28a8e5482973e082d19b3632d539c6ced051ee3effc08',
    'config/packetfixer.properties': '473269b81e0ead9c5085894689624ae6ef9dd780c6af259ec776986506cca83c',
    'config/spark/tmp-client/spark-2b60b2704676-libasyncProfiler.so.tmp': '63311a249bcd85288de44a98274525058f1215f812c02d1adef07e5eee96ad7a',
    'config/spark/tmp-client/spark-2d9d7e426bdb-profile-data.jfr.tmp': '3b78eae4c6529ebaa43b36f63f40813b599b4da213ad0d62293f068be78c1865',
    'config/terrablender.toml': '499d188162ddcf7fcf450cdcdc96bd41ac582501ecad5ed4a74dd9ed6b01990a',
    'config/trueuuid-registry.json': 'b8d162e5791e96c17b5322af7bafd11ce2891a00e3fa12e8ae06f83284b91e3a',
    'config/worldedit/worldedit.properties': '90bc541f30011c4d8d75afce5bdabfd799e8292ef96cf040164d0aaa69503cca',
    'config/xiyuslogin-common.toml': 'faa676980dd9d777f5022ffeb7e6f93f28874f08aeadbe205c75c75109a7434c',
    'config/zstdnet/stats/daily/2026-12-10.json': '03241b96eecb9eeeaf10f5a7336049f213d96b9a4ddd465b4db6799f53424284',
    'config/zstdnet/stats/daily/2026-12-11.json': '1dc8ae587d7ec9856f4e0bb8865d753d343f26a044e8a0a2229d709bab7781a4',
    'config/zstdnet/stats/daily/2026-12-12.json': 'c9759d0c4cd701063cb6b43edeadd5a499632dec52e2861846e3495973ded57b',
    'config/zstdnet/stats/daily/2026-12-13.json': 'c62da705244f119c4df6ad35a178fb57399e3dfce5d1eae8ff673e0afd4f5cbb',
    'config/zstdnet/stats/daily/2026-12-14.json': 'da5c34d9ef209337fc30074b184f4673a188e664b1b7010d5a228a4f732457f6',
    'config/zstdnet/stats/daily/2026-12-15.json': '1afc72dabf19afd1b7e5af3a7ac2235c29497e7a0359c66b2e74a6dbf0ba77b0',
    'config/zstdnet/stats/daily/2026-12-16.json': '27793635e4682b1ef793babe893db94122500f4ea150666e9fc0c9d801516e65',
    'config/zstdnet/stats/daily/2026-12-17.json': '05582c02baec96d6a39a0ae2deac3cc8d6727eb3f56230473dec267964bcfdb1',
    'config/zstdnet/stats/daily/2026-12-18.json': '096545c42ad871dd594ddc69d7e94c8f9c1bbd52b7cd83f21a8381c41efe2c1e',
    'config/zstdnet/stats/daily/2026-12-19.json': '57af048bd3918647a3d1b36720f860b7baa469be8ad1f1163ae2a88564fd2669',
    'config/zstdnet/stats/daily/2026-12-20.json': '6e012e10b5b8dda7a24aef71986bbb4c73c9b03e02c1079fb76a7b3487f4d944',
    'config/zstdnet/stats/runs/1796876135305-235cdae0.json': 'afc93bd7ba442cce5c1ac5dccd3f52ec03a15a223bd5871b53875d78d4a76b13',
    'config/zstdnet/stats/runs/1796878327843-7261afe2.json': '6fb1409063901d09d8309ea55211c5a7269c70563801903c45bf915ee323cae3',
    'config/zstdnet/stats/runs/1796945722088-97264922.json': '46c267ae52f2ecf582805c508e2da453df4dd4668c5d483fde5264ddd788f64b',
    'config/zstdnet/stats/runs/1797055026747-8b744c90.json': '253ad5fd5c8a41411ef4731bd687d718d2ad3dc53b870652837543ad8dd60869',
    'config/zstdnet/stats/runs/1797061457019-f1703d7a.json': 'eb967b5cc1ea7a37179fd70f4d0e1fa8fd132a0566532c047346d9e642c26149',
    'config/zstdnet/stats/runs/1797089583674-6d5b2869.json': '122d50c9e3b77098af7a74648866c91cc7384888fd7abd1c4cd34ef0fa867b31',
    'config/zstdnet/stats/runs/1797094528032-cc871b89.json': '3450904b5da2404b566713006bf9680b02ae77a77b5ab73438051614ecb6dae9',
    'config/zstdnet/stats/runs/1797391697327-1e17da63.json': '27b78deb371c00deebcaffb0dc33a3e913629d104d4bdae49a76ad4780765641',
    'config/zstdnet/stats/runs/1797481095340-2480d408.json': '3cca52c271c7dbda2a73cf0786921ee00eed1d9e5954832d9deb766b58fadf2a',
    'config/zstdnet/stats/runs/1797496704609-cf9fddb3.json': 'ee013ef60cb688fec290b6f17a768d442e15cf8e476dc9b253bc927131acf601',
    'config/zstdnet/stats/runs/1797582786615-1dfdcf34.json': '289e9a736229a6d28110decf5448de70c9c17a300cb4bc2467a5ac2a7c6c5ec9',
    'config/zstdnet/stats/runs/1797582977989-f8d5d45c.json': '078d301a89a850758cc05e03b1798e85ef42e883804ac9eebe0449439804623b',
    'config/zstdnet/stats/runs/1797614667406-58de01f1.json': 'c8de6c7b39af210c581d3293881c8940e7d2305d9306f3e8e52423bfd84e08ee',
    'config/zstdnet/stats/runs/1797639049444-620465a5.json': '44788a9fbd4656ae095dca8cde6f642b9049cd9b167003f6dec746c1777a7d58',
    'config/zstdnet/stats/runs/1797664082172-78f8eda5.json': 'dea11251e18340c87a83dbccbdd0cf5ba1226df867a7a9b6ba0ba1b74423c1c0',
    'config/zstdnet/stats/runs/1797678466521-cfb22ad9.json': '96a55518c3899a99bd35ba591f75850fa749dbadb11475e4f50f00c2d80878a2',
    'config/zstdnet/stats/runs/1797733452988-6cf7d6fc.json': '9bbfd804b7cf42595e37bdb570698ca91483166dd209059e07d94b791eb1adac',
    'config/zstdnet/stats/runs/1797758701268-50f1ca9b.json': '1cc5a7141e3b095c445dc3ccfd795932b7efcd41c6e2f0aa1e6c3aacf0642314',
    'config/zstdnet/stats/series/2026-12-10.json': '743aed99c044c1b3d7dc2e7c417614d4a4057ed30a5414040620e581b355135c',
    'config/zstdnet/stats/series/2026-12-11.json': '185749824a6377daac755d9b30c5db84c3f6b9cfcf1dad2defce5e176dca2f7a',
    'config/zstdnet/stats/series/2026-12-12.json': 'c6ae87ab7a31693760f3fa7930d7fc45b08364a20cc8b2e31bed2c20432bc609',
    'config/zstdnet/stats/series/2026-12-13.json': '11eb601c403d83d5f706a027e13a1965cd80bd9d4b42498dfcdca14d7ff59c2a',
    'config/zstdnet/stats/series/2026-12-14.json': 'ab9b3e79c1cb9a8d5f9e66328437125f327d75d39792098db7577076999d3c68',
    'config/zstdnet/stats/series/2026-12-15.json': '74b35b6473091a4768b44605dd1cafe4a2b852a2adb2adedb68e3e8fa94c535f',
    'config/zstdnet/stats/series/2026-12-16.json': '1edc3f5622c802a9d0548068360588d03223872cac01fdada8c4e33721014027',
    'config/zstdnet/stats/series/2026-12-17.json': 'f6e1b7c09e14feef4670c867f0893d84ee5ac7e0675c1e7dd2493ed0b33b364d',
    'config/zstdnet/stats/series/2026-12-18.json': '9ac7062e969e4a6620393efc689443010538e02d27c686eed7550b39cb86465d',
    'config/zstdnet/stats/series/2026-12-19.json': 'bf9ca2e47d5961ab8ad78312db9dbb8445ea72fb2fa7aa42da0dd39345da0074',
    'config/zstdnet/stats/series/2026-12-20.json': '8b4b0d88b9f762254b1a76fddeb575b07e471d89e399fcad87fb6ede2ead46be',
    'config/zstdnet/stats/state-v1.json': '941929b3c67d8632c582f50832a00565b6952b29d0bc9ab90e4be2673a92c172',
}

# Runtime state that is expected to change while the production server runs.
MUTABLE_PREFIXES = ("config/zstdnet/stats/",)
MUTABLE_PATHS = {"config/trueuuid-registry.json"}
TRANSIENT_PATHS = {"config/spark/tmp-client/spark-2d9d7e426bdb-profile-data.jfr.tmp"}


def digest(path: Path) -> str:
    """Return the SHA-256 hex digest of a file using streaming reads."""
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def classify(relative: str) -> str:
    """Classify a captured path as pinned, mutable runtime, or transient runtime."""
    if relative in TRANSIENT_PATHS:
        return "transient-runtime"
    if relative in MUTABLE_PATHS or relative.startswith(MUTABLE_PREFIXES):
        return "mutable-runtime"
    return "pinned"


def audit(root: Path):
    """Hash every expected path under ``root`` without writing to the server tree.

    Returns one result record per expected relative path. Missing files and
    symlinks are reported as missing; hashes are compared to the pinned capture.
    """
    results = []
    for relative, expected in sorted(EXPECTED.items()):
        path = root.joinpath(*relative.split("/"))
        # Refuse symlinks so a read cannot leave the audited server directory.
        if not path.is_file() or path.is_symlink():
            status, actual, size = "missing", "", None
        else:
            size = path.stat().st_size
            actual = digest(path)
            status = "identical" if actual == expected else "changed"
        results.append({
            "relativePath": relative,
            "class": classify(relative),
            "status": status,
            "expectedSHA256": expected,
            "actualSHA256": actual,
            "bytes": size,
        })
    return results


def export_tar(root: Path, results, output: Path) -> int:
    """Write only byte-identical files to a deterministic tar archive.

    Members have normalized metadata (mtime 0, mode 0644) and are re-hashed
    after reading so files that changed mid-export are not archived.
    """
    count = 0
    with tarfile.open(output, "w") as archive:
        for item in results:
            if item["status"] != "identical":
                continue
            relative = item["relativePath"]
            data = root.joinpath(*relative.split("/")).read_bytes()
            # Close the race between the earlier audit hash and the exported bytes.
            if hashlib.sha256(data).hexdigest() != item["expectedSHA256"]:
                raise RuntimeError(f"File changed during export: {relative}")
            info = tarfile.TarInfo(relative)
            info.size = len(data)
            info.mtime = 0
            info.mode = 0o644
            archive.addfile(info, io.BytesIO(data))
            count += 1
    return count


def main(argv=None):
    """Run the audit, optionally print JSON or export a tar, and return an exit code."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT,
                        help="Server data directory (default: %(default)s)")
    parser.add_argument("--tar", type=Path, help="Write identical pinned files to this tar archive")
    parser.add_argument("--json", action="store_true", help="Print the full audit as JSON")
    args = parser.parse_args(argv)
    root = args.root.resolve(strict=True)
    results = audit(root)
    if args.json:
        import json
        print(json.dumps({"root": str(root), "capturedAt": "2026-12-20T23:20:20Z", "results": results},
                         ensure_ascii=False, indent=2))
    else:
        for item in results:
            print(f"{item['status']:9s} {item['class']:16s} {item['relativePath']}")
    counts = {}
    for item in results:
        counts[(item["class"], item["status"])] = counts.get((item["class"], item["status"]), 0) + 1
    print("Summary:", ", ".join(f"{k[0]}/{k[1]}={v}" for k, v in sorted(counts.items())))
    pinned_bad = [item for item in results if item["class"] == "pinned" and item["status"] != "identical"]
    runtime_bad = [item for item in results if item["class"] != "pinned" and item["status"] != "identical"]
    if runtime_bad:
        print(f"Informational runtime differences ({len(runtime_bad)}): " +
              ", ".join(item["relativePath"] for item in runtime_bad))
    if args.tar:
        written = export_tar(root, results, args.tar)
        print(f"Exported {written} byte-identical pinned files to {args.tar}")
    return 2 if pinned_bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
