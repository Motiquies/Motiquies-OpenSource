# Create: Gears and Tavern — optional Twilight items

3.4.1 server compatibility recipe. Author yision's [original Modrinth version](https://modrinth.com/mod/create-gears-and-tavern/version/1.1.6) is a locked prerequisite. Obtain it from the author; the source tree contains only the first-party transformation. The rule makes the 14 optional `kaleidoscope_twilight` drinks in `data/create/tags/item/upright_on_belt.json` nonrequired. This leaves the registered items usable when present and permits the tag to load when they are absent.

```sh
python -B modules/server-overlays/create-gears-tavern-resources/build.py --upstream <author-jar> --output <new-external-jar>
```

The author SHA-256 is `6bbb610bedd6b6ff35523fd65ba83c6ebca398fdf47440f27a20fa626ab6f5f0`. The transformation reproduces the installed server SHA-256 `cd58b8f99d6c8085a66b3ed17a6dc3f469a3c517d36a5c7571b83a76a0ffdcec`. All other archive entries are unchanged in content. Build verified on Windows with Python 3.14. The author JAR and resources are obtained externally and retain their original permissions. Generated JARs are not published here.
