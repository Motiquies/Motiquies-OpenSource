# Patchouli flagged entry icons

Private client compatibility candidate for Minecraft 1.21.1, NeoForge 21.1.241 and Patchouli 1.21.1-92-NEOFORGE. Not deployed and not game validated; registry/release eligibility must remain false pending review and client QA.

The shipped Patchouli `BookContentsBuilder.loadEntry` constructs a `BookEntry` (and parses its icon) before `entry.canAdd()` checks its mod/config flag. Disabled integrations therefore try to resolve missing optional items despite already having correct flags. The 2026-11-16 QA log contains 25 distinct Modular Golems icons and four Maid Restaurant/Bakeries icons of this form. Each original English entry was inspected and already had the matching optional mod flag.

The client mixin applies the exact existing empty-flag / `PatchouliConfig.getConfigFlag` decision after localized JSON is loaded and before constructing an entry. Disabled entries retain the upstream `null` load result. Enabled entries use every original parse, validation and diagnostic path. No replacement icons, JSON rewrites, registry mutations, log filters or upstream JAR changes are involved. On book/resource reload the flag is evaluated again. Categories and templates are unchanged.

This does not fix custom recipe type registration, recipe-book categories, JEI keybindings or Umapyoi missing recipes. See `AUDIT.md`.

Build and offline tests (operator supplies existing read-only QA libraries/JAR):

```powershell
python build.py --qa-root <qa-client330-directory> --output <external-build-directory> --baseline
# Expected red: disabled optional entry parsed absent item before flag was applied.
python build.py --qa-root <qa-client330-directory> --output <external-build-directory>
```

`PATCHOULI_ICONS_JAVA_HOME` can select an installed Java 21 JDK. The default uses the existing operator JDK; no dependencies are downloaded. Build refuses a Patchouli input other than SHA-256 `579f23933f1db9569f35f7770b9f2b0b6592a9389d7b3411272487bf5c77c98d`.

Verification compiles production sources against real pinned libraries, uses the installed Mixin 0.8.7 transformer on the exact original `BookContentsBuilder` bytes, checks that only `loadEntry` changes and that the gate precedes entry allocation, exercises the actual injection callback, and tests disabled/enabled/unflagged parser boundaries. The parser fixture is necessary because the real item parser initializes the game registries; these tests do not establish an actual game registry reload result. Offline host adapters retain their origin in the existing Motiquies Tom/JEI test host.

Required client QA: install only in an isolated client candidate; open the Modular Golems and Maid Restaurant guides with providers absent, reload resources, reconnect, and confirm disabled pages stay absent and these 29 premature icon warnings disappear. Confirm enabled pages, icons and links remain present. With the appropriate optional provider or an existing config flag enabled in a separate controlled fixture, verify its entry appears. Preserve genuine required-icon warnings and all recipe/JEI diagnostics. Remove this standalone compatibility JAR to roll back; original JARs remain unchanged.

No third-party classes, book text, icons, assets or licenses are redistributed by this module. Patchouli remains Vazkii's work under its original CC BY-NC-SA 3.0 declaration; this separate compatibility implementation is MIT licensed. Existing author metadata and all third-party files remain untouched.
