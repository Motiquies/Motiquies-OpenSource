# Immersive Paintings 0.7.15 for Motiquies

This is a modified build of Luke100000's Immersive Paintings, licensed under GPL-3.0-only. Keep LICENSE, THIRD_PARTY_NOTICES.md and the notices in licenses/ with the source. The TwelveMonkeys components retain their own terms.

The pinned [NeoForge project](https://github.com/Motiquies/ImmersivePaintings/tree/0d407af721a4ebbe1beb115c594ac0709741fa51) supplies the base code and resources. Motiquies contributors changed five common Java files for the original-color import and transparency option in December 2026. The client also includes the 13 December 2026 F7 translation changes. The historical client JAR recorded the translation sources but omitted the five earlier source edits from its embedded ZIP.

The 15 December 2026 reconstruction adds those edits to the separate client-source directory. Use that corrected directory when inspecting or sharing the modified sources. The historical JAR and its embedded ZIP are retained only for comparison. The server-source directory is the unmodified pinned source baseline for the server.

For an ordinary build, use JDK 21 and Gradle 8.12 and run `gradle :neoforge:build`. For the exact historical layout use [the upstream build instructions](https://github.com/Motiquies/Motiquies-OpenSource/tree/main/rebuild/from-upstream), with the pinned source checkout and locked libraries. The original base uses debug information. The color overlay uses debug information plus parameter names for six selected classes. Two unchanged inner classes keep their baseline bytes. The translation overlay uses the compiler's ordinary debug defaults. Both overlays are built against the freshly compiled server classes.
