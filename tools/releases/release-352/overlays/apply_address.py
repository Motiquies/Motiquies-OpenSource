"""3.5.2 menu overlay. Apply after the Voice Chat adapter to the new sources."""
from pathlib import Path
import sys
OLD = 'case "selectServer.direct" -> placeMultiplayer(widget, left, actionWidth, buttonTop, height, 1, 3);'
NEW = '''// Retry and the route screen can initialize in either order. The label's
                    // translation key can therefore change before we assign the grid cell.
                    case "selectServer.direct", "motiquies_retry.address", "screen.motiquies_menus.manual_address" ->
                        placeMultiplayer(widget, left, actionWidth, buttonTop, height, 1, 3);'''
def patch(path):
    path = Path(path)
    if path.is_dir(): path /= 'MenuTheme.java'
    text = path.read_text(encoding='utf8')
    if NEW in text and OLD not in text: return
    if text.count(OLD) != 1 or NEW in text:
        raise ValueError(f"Not the expected route layout: {path.name}")
    path.write_text(text.replace(OLD, NEW),encoding="utf8",newline="\n")
if __name__ == '__main__':patch(sys.argv[1])
