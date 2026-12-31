"""The interludes stay beside their parent films without renumbering published links."""


def tag(n):
    return {14: "01A", 15: "02B"}.get(n, f"{n:02d}")
