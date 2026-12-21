"""Stage the verified carrier and switch signed feeds after explicitly enabling activation."""

import argparse
import base64
import hashlib
import io
import sys
import zipfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


CHANNEL = "3.4.0-RC10"
SOURCES = [f"3.4.0-RC{n}" for n in range(3, 10)]
DOMAINS = ("motiquies.yuchan.moe", "mc.yzstu.top")


def fetch(domain, filename, headers=None):
    """Download up to 400001 bytes of a published file and return (status, body)."""
    request = Request(
        f"https://{domain}/downloads/{filename}",
        headers={"Cache-Control": "no-cache", **(headers or {})},
    )
    with urlopen(request, timeout=20) as response:
        return response.status, response.read(400001)


def main():
    """Sign plans, upload the carrier, and optionally switch signed feeds with rollback."""
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("delta", "operations"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--legacy-release", type=Path, action="append", required=True)
    parser.add_argument("--activate", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(args.operations.resolve()))
    from signing import key, public
    from sitecheck import web

    signed = {}
    signing_key = key()
    trusted = public(signing_key).encode("ascii")
    # Every supported legacy updater must trust the signing key used for the new plans.
    for path in args.legacy_release:
        with zipfile.ZipFile(path) as pack, zipfile.ZipFile(io.BytesIO(pack.read("overrides/mods/motiquies-updater.jar"))) as jar:
            assert trusted in jar.read("org/motiquies/update/Boot.class"), f"Signing key is not trusted by {path.name}"
    for release in [*SOURCES, CHANNEL]:
        tag = f"Motiquies-{release}-update.txt"
        body = (args.delta / f"{release}.plan").read_bytes()
        signature = signing_key.sign(body)
        signing_key.public_key().verify(signature, body)
        signed[tag] = base64.b64encode(signature) + b"\n" + body

    carrier = args.delta / f"Motiquies-{CHANNEL}-CurseForge.zip"
    data = carrier.read_bytes()
    expected = hashlib.sha256(data).hexdigest()
    with web.connect() as conn, conn.open_sftp() as sftp:
        name = carrier.name
        sftp.put(str(carrier), web.SITE + "/.stage-" + name, confirm=True)
        print(web.run(conn, f"site={web.SITE!r}\nname={name!r}\nchecksum={expected!r}\n" + r'''
from pathlib import Path
import hashlib, json, os
root = Path(site)
assert root.resolve(strict=True) == root and root.name == 'site-downloads'
stage, destination = root / ('.stage-' + name), root / name
assert stage.is_file() and not stage.is_symlink() and not destination.is_symlink()
assert hashlib.sha256(stage.read_bytes()).hexdigest() == checksum
if destination.exists():
    assert destination.is_file() and hashlib.sha256(destination.read_bytes()).hexdigest() == checksum
    stage.unlink()
else:
    stage.chmod(0o644)
    os.replace(stage, destination)
print(json.dumps({'carrier_sha256': checksum}))
'''))
    # Both public mirrors must serve the exact carrier prefix before activation.
    for domain in DOMAINS:
        assert fetch(domain, carrier.name, {"Range": "bytes=0-4095"}) == (206, data[:4096])
        print(domain, "carrier verified", flush=True)
    if not args.activate:
        return

    terminal = f"Motiquies-{CHANNEL}-update.txt"
    # Capture current feed hashes so the remote script can back them up for rollback.
    before = {}
    for name in signed:
        try:
            status, blob = fetch(DOMAINS[0], name)
        except HTTPError as exc:
            if exc.code == 404 and name == terminal:
                continue
            raise
        assert status == 200
        before[name] = hashlib.sha256(blob).hexdigest()
    with web.connect() as conn:
        # Many signed plans exceed the remote command argument limit. Transfer through SFTP.
        with conn.open_sftp() as sftp:
            for name, payload in signed.items():
                with sftp.open(web.SITE + "/.rc10-" + name, "wb") as remote:
                    remote.write(payload)
        hashes = {n: hashlib.sha256(b).hexdigest() for n, b in signed.items()}
        print(web.run(conn, f"site={web.SITE!r}\nnew={hashes!r}\nold={before!r}\nterminal={terminal!r}\n" + r'''
from pathlib import Path
import hashlib, json, os, tempfile

root = Path(site)
assert root.resolve(strict=True) == root and root.name == 'site-downloads'
prior, files = {}, {}
def checksum(data):
    return hashlib.sha256(data).hexdigest()
for name, expected in new.items():
    staging = root / ('.rc10-' + name)
    dest = root / name
    assert not staging.is_symlink() and not dest.is_symlink()
    files[name] = staging.read_bytes()
    assert checksum(files[name]) == expected
    if name in old:
        prior[name] = dest.read_bytes()
        assert checksum(prior[name]) == old[name]
    else:
        assert name == terminal and not dest.exists()
assert terminal not in prior
backup = root / '.3.4.1-rc10-feed-rollback'
backup.mkdir(mode=0o700)
for name, data in prior.items():
    with (backup / name).open('xb') as prev:
        prev.write(data); prev.flush(); os.fsync(prev.fileno())

def replace(name, data):
    with tempfile.NamedTemporaryFile(dir=root, delete=False) as stream:
        stream.write(data); stream.flush()
        os.fchmod(stream.fileno(), 0o644); os.fsync(stream.fileno())
    os.replace(stream.name, root / name)

try:
    replace(terminal, files[terminal])
    for name in prior:
        replace(name, files[name])
    assert all((root / name).read_bytes() == data for name, data in files.items())
except BaseException:
    for name, data in prior.items():
        replace(name, data)
    if (root / terminal).is_file() and (root / terminal).read_bytes() == files[terminal]:
        (root / terminal).unlink()
    raise
for name in files:
    (root / ('.rc10-' + name)).unlink()
print(json.dumps({'active_feeds': len(files)}))
'''))
    # Re-fetch every signed feed from both mirrors to confirm the switch propagated.
    for domain in DOMAINS:
        for name, data in signed.items():
            assert fetch(domain, name) == (200, data)
        print(domain, "all feeds verified", flush=True)


if __name__ == "__main__":
    main()
