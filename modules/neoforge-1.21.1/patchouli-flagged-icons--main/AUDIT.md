# QA resource / recipe log investigation

Read-only evidence: operator-owned `work/release-3.3.0/qa-client330/game/logs/latest.log` dated 2026-11-16, inspected as UTF-8. Original jars and personal data remain intact. No game process, SSH, production change, deletion, commit, push or registry lock refresh was performed.

## Exact inspected JAR identities

| File | SHA-256 |
|---|---|
| Patchouli-1.21.1-92-NEOFORGE.jar | `579f23933f1db9569f35f7770b9f2b0b6592a9389d7b3411272487bf5c77c98d` |
| kaleidoscopetavern-1.2.0-neoforge+mc1.21.1.jar | `90d08d87ea9ff6341eeb371cb95bd82cd613fbc34326bc8d1723f598ca9b957b` |
| modulargolems-3.1.40.jar | `252db0d3ccfc99e9dc2c4d26078f1e3c1437117e5601a8b54f6881bd480e4771` |
| maid_restaurant-0.2.9+motiquies-metadata.1.jar | `abe85b3883185827d18a55e666692a19eb4f9d39ea899407bc61c84190176e36` |
| createdeco-2.1.3.jar | `508451f42357f3c61cb0a2fc1ae2db9465a6c7eb490d2effcaffbe465e0a1ca6` |
| jei-1.21.1-neoforge-19.44.0.403.jar | `31890ccbaf93cf90e2816b8f7cfb5a1340fe20bd8a1680a84e0050f7e07769bd` |

Standalone candidate `motiquies-patchouli-flagged-icons-1.0.0.jar`: SHA-256 `1d9f6d8667ebda98f5c5bba0b8f2f5978399c0b4af3e1ac088931ff8c8e1e216`. This is an offline-tested candidate, not an actual game acceptance or release approval.

## Disabled Patchouli integration icons: candidate source fix

There are 58 `Invalid icon item stack` lines across two book builds: 29 distinct item IDs. Original English book entries in Modular Golems 3.1.40 and Maid Restaurant 0.2.9 already include correct `mod:*` flags. The providers are Twilight Forest, AllTheModium, Ice and Fire, Botania, Alex's Caves, Mowzie's Mobs, Blaze Gear, and Bakeries. Missing `modulargolems:*` items are integration registrations gated by these providers, rather than a missing Modular Golems installation.

Pinned Patchouli bytecode proves `BookContentsBuilder.loadEntry` allocates/parses an entry before invoking `canAdd`. `BookEntry` parses its icon in its constructor, while `canAdd` tests `flag.isEmpty() || PatchouliConfig.getConfigFlag(flag)`. The separate client module moves that same decision immediately before entry construction. Original disabled entries already return null. No icon substitutions, item invention, replacement book text or error-log filters are used. The existing migration resource overlay only covers resource/recipe/tag/loot gaps and does not overlap this client entry gate.

## Custom recipe book warnings: root causes confirmed, unchanged

Two syncs each produce 21 warnings: eight Cataclysm weapon-fusion recipes, one Cataclysm amethyst-bless recipe and twelve Tavern shaker recipes. These specialized custom recipes are reaching vanilla `ClientRecipeBook` without a corresponding vanilla recipe-book category. The Tavern warning's `LogUtils$1ToString` NPE is a secondary formatting failure because the lookup of the recipe type in the built-in registry returns null. It is not a standalone shaker crash.

Shipped Tavern 1.2.0 `ModRecipes.register(RegisterEvent)` initializes raw `RecipeType.simple(...)` instances when the *recipe serializer* event fires, without registering the type instances. Shipped `ShakerRecipe.getType()` returns that raw `SHAKER_RECIPE`; `ShakerRecipe` does not override the default `isSpecial`. The archived local Tavern source already uses a different DeferredRegister implementation; it is not an exact source match for the shipped jar and must not silently replace it.

A complete fix must reconcile registration plus the intended recipe-book visibility contract with the shipped module, testing serializers, shaker/barrel/pressing-tub gameplay, JEI recipe discovery and sync. Marking arbitrary recipes special or suppressing `ClientRecipeBook` warnings would bypass that work. This candidate does neither. Cataclysm's two custom types are registered (their names resolve in the log); their missing category/visibility contract is a separate upstream issue.

## Patchouli JEI keybindings: initialization timing, unchanged

At mod-loading time Patchouli logs `Could not locate JEI keybindings, lookups in books may not work`. The shipped plugin resolves the global `KeyMapping` map once in its static initializer and saves `showRecipe`/`showUses` as final fields. The failed early lookup therefore cannot recover after JEI startup. JEI 19.44 still uses `key.jei.showRecipe` and `key.jei.showUses`; their names have not changed. It also exposes its current mappings through public `IJeiKeyMappings`. A proper fix must use the available runtime and current mappings (including configured keys), handle pre-start/runtime removal, and test book-hover recipe/usage lookup. This candidate leaves the warning visible.

## Create Deco invalid uppercase paths: defect confirmed, origin incomplete

Two `PathPackResources` errors name `createdeco:textures/block/palettes/decals/BLANK_decal_dont_use_n.png` and `_s.png`. Uppercase filename segments violate resource-location rules. Create Deco 2.1.3 contains the source `BLANK_decal_dont_use.png`, but the normal/specular files are absent from the original mod jar and inspected resource-pack zips. They appear to be derived PBR resources; their generation owner is not established by this bounded audit. Do not rename unrelated assets, mutate the third-party jar, or blanket-hide invalid-path errors. Trace the generated resource-pack owner before a source fix.

## Additional genuine warnings preserved

Twenty missing Umapyoi recipe references (ten IDs repeated) also appear in Patchouli. These are recipe-page lookups rather than disabled icon parsing and remain visible. They need reconciliation against the active recipe set before editing books or recipes. IronLib Patreon and Yggdrasil DNS failures match the network-disabled QA environment and are unchanged.

## Verification and limits

The baseline parser-boundary test fails with the observed disabled optional item parse. Candidate tests pass for disabled entries, enabled/unflagged diagnostics, valid icons, missing flag defaults and actual injection callback cancellation. Exact original Patchouli bytes transform successfully using the installed Mixin 0.8.7 implementation; only original `loadEntry` changes and the gate precedes entry allocation. Production code compiles against actual local Minecraft/Patchouli libraries. No Minecraft client or server was started.

Full repository suite: the first default-temp run has two failures and four errors because Windows' sandbox temp directory resolves through a different physical path and the existing source-path authenticity check rejects that alias. A task-local canonical TMP/TEMP directory resolves the environment issue; all 26 tests then pass. No repository authenticity check was weakened.

Module registration and source locks are intentionally left for the coordinating agent. Keep release eligibility false until actual client QA and reviewed integration. Build receipts, baseline failure, Mixin transformation output and full-suite log remain in the operator workspace outside this repository.
