"""Check the real exit migration using synthetic files only, no launcher or game."""
from __future__ import annotations

import time
from zipfile import ZipFile

from inputs import BOOT, LOCK, MENU, NEXT, digest, require
from patches import WORKER

HANDOFF_CASES = (
    "windows", "non-windows", "custom", "bad-backup", "bad-worker", "disable-after-schedule",
    "hold-after-schedule", "hold-before-confirm", "disabled-before-confirm", "newer-bootstrap",
)


def check(g, label, run, boot, validate, installed, target, preference, state, receipt):
    """Enter with current == 3.5.2, no pending transaction, old bootstrap still installed."""
    require(receipt(g, "current") == NEXT and receipt(g, "pending") is None,
            "Cannot migrate before startup commits the target")
    old = installed[BOOT]
    before = g / state / ("updater-before-" + old + ".jar.bak")
    worker = g / state / "bootstrap-migration-worker-352.jar"

    def simulate(which):
        return run(MENU, "menus.HandoffProbe", which)

    if label in ("hold-before-confirm", "disabled-before-confirm"):
        require("blocked" in simulate("blocked") and not before.exists(), "Pending pause bypassed")
        boot("nonet")
        validate(installed, NEXT)
        if label == "hold-before-confirm":
            require(receipt(g, "hold") == "", "An unproven hold disappeared")
            return "healthy transaction committed; later hold retained, no fetch or replacement"
        require((g / preference).read_bytes() == b"off\n", "Disabled preference reset")
        (g / preference).write_bytes(b"on\n")  # Synthetic user re-enables updates.
    if label in ("bad-backup", "custom"):
        message = simulate(label)
        require(("backup refused" if label == "bad-backup" else "custom retained") in message,
                "Unsafe bootstrap replacement")
        actual = digest(g / BOOT)
        require((actual == old) == (label == "bad-backup"), "Unexpected fixture contents")
        validate({**installed, BOOT: actual}, NEXT)
        return message.strip()
    if label in ("windows", "non-windows", "bad-worker", "disable-after-schedule", "hold-after-schedule"):
        require("scheduled" in simulate(label), "Shutdown test missing")
        if label in ("disable-after-schedule", "hold-after-schedule"):
            require(not worker.exists() and not before.exists(), "Scheduled worker ignored preference change")
            boot("nonet")
            validate(installed, NEXT)
            require(receipt(g, "hold") == "" if label == "hold-after-schedule"
                    else (g / preference).read_bytes() == b"off\n", "Request did not survive")
            return "user paused before exit; worker not launched"
        if label == "bad-worker":
            require(" WORKER ERROR " in receipt(g, "failure.txt") and not before.exists(),
                    "Worker integrity error was not preserved")
            require(worker.read_bytes() == b"not an executable", "Worker overwritten")
            validate(installed, NEXT)
            return "untrusted worker refused before execution, failure recorded"
        if label == "windows":
            # The real javaw worker exits independently. Wait for its durable replacement.
            deadline = time.monotonic() + 25
            while digest(g / BOOT) != target[BOOT] and time.monotonic() < deadline:
                time.sleep(.15)
            with ZipFile(g / MENU) as menu:
                require(worker.read_bytes() == menu.read(WORKER), "Windows worker differs from embedded worker")
        else:
            require(not worker.exists(), "Unexpected external process for the in-process path")
    elif old != target[BOOT]:
        require("direct complete" in simulate("direct"), "Direct worker refused healthy update")
    if old != target[BOOT]:
        require(digest(before) == old, "Official updater backup missing")
    else:
        require(not before.exists(), "Current updater backed up unnecessarily")
    require(target[BOOT] == LOCK["bootstrap352"] and not receipt(g, "failure.txt"), "Wrong final backup state")
    validate(target, NEXT)
    require("blocked" in simulate("blocked"), "Repeated migration")
    if label in ("windows", "non-windows"):
        boot("timeout")  # First normal bootstrap after handoff: no live traffic.
        require(" INDEX TIMEOUT " in receipt(g, "failure.txt") and receipt(g, "hold") is None,
                "Transient transport error was not kept distinct from rollback")
        validate(target, NEXT)
        return "shutdown handoff, backup verified, repeat skipped, next cold-start double timeout preserved"
    return None
