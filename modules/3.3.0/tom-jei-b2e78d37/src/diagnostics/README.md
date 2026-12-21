# Archived 1.0.2 diagnostic sources

These exact bytes were preserved before the 1.0.3 production-source cleanup.
Provenance: main352b346ab0e1316f69aebd8a2728906c173b20f8 and the original source
lock entries. Existing authorship/license declarations remain applicable.

`java/` contains the original probe types plus snapshots of their mod entrypoint
and terminal mixin. `tools/` contains the original external JDI probe tool. They
are excluded from compilation and packaging. Duplicate Java type names here are
intentional archival snapshots, not another runtime implementation.

Do not add this directory to the production classpath. No game/JDI tool was run
to make this archive.
