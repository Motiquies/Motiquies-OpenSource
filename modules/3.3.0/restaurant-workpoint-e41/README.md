# Restaurant stockpot candidate chair eligibility — E41 candidate

First-party compatibility addon, version1.0.0, for Minecraft1.21.1/NeoForge21.1.241 and exact installed Restaurant0.2.9+motiquies.metadata.1 (JAR SHA abe85b3883185827d18a55e666692a19eb4f9d39ea899407bc61c84190176e36). Original upstream JAR/source, all prior failed fixtures and game state remain preserved. No install/game/SSH/Git/registry operation was performed. This is an offline candidate, not actual game acceptance or a general release.

## Trigger and resulting behavior

Original StockpotCookTask.searchWorkBlock enumerates native stockpot POIs, maps them to positions, filters by native BlockUsageManager.getUserCount(pos)<=0, then selects nearest using the native comparator. MaidApproachCookBlockTask checks chairs only around that one returned pot. If that pot has no free valid chair but a farther candidate does, the original search can repeatedly return an unusable nearest candidate and never try the farther candidate during that search. The deterministic pinned-binary headless test reproduces this case for both sit_while_cooking flag values.

The recorded E40 finite attempt failed its5717tick bound and eventually delivered2foods/2empty buckets at2433517. That supports investigation of a temporary starvation risk. This addon does NOT establish the whole observed delay's cause, permanent deadlock, fairness or performance bounds, and does not reinterpret E40 as a pass.

The addon adds chair eligibility to the existing stockpot candidate predicate BEFORE the existing nearest selection. The native predicate runs first and short-circuits false without any new chunk/block/entity query. Only a native-eligible candidate with at least one native-valid available adjacent chair remains eligible. Farther eligible loaded candidates can then be selected by the original nearest comparator.

## Scope of the Mixin

One core Sponge Mixin @Redirect on the ONE Stream.filter inside exact StockpotCookTask.searchWorkBlock(ServerLevel,EntityMaid,int,int). It retains the incoming native Predicate and receives original outer arguments, as verified by the actual Mixin0.8.7 weave. Handler returns candidates.filter(pos -> nativePredicate.test(pos) && chairAvailable(level,maid,pos)). It does not replace the method, POI lookup, radius/search center, encounter order, distance comparator, native usage semantics or ownership.

Chair rule is exactly native horizontal NORTH,SOUTH,EAST,WEST positions at pot.below().relative(side), TagBlock.SIT_BLOCK, getEntitiesOfClass(EntityMaid.class,new AABB(chair)), allowing zero occupants or exactly one occupant equal to this maid. Self plus another maid is rejected. It adds no chair/workpoint reservation and writes no usage/owner/request/task/material state. Non-stockpot classes and Approach are not patched; no event handler, diagnostic/product API, QA coordinate, recipe or gameplay material change is introduced.

To honor the no-load/no-generation requirement, each chair's chunk must already be a loaded full chunk via ServerChunkCache.getChunkNow. A null result skips that chair before getBlockState. The exact SDK implementation reads present cache/visible chunk data and returns null instead of requesting/loading/generating a chunk. An unloaded potential chair is conservatively unavailable until loaded normally. Native Approach's eventual navigation/claim lifecycle is unchanged; availability can change later and this filter does not provide an atomic reservation or guarantee eventual progress.

## Own artifact and metadata

build/motiquies-restaurant-workpoint-1.0.0.jar contains exactly FOUR entries: own RestaurantWorkpointMod.class, own StockpotWorkpointMixin.class, own Mixin JSON and own NeoForge TOML. No official class, whole vendor method/class copy, test boundary, fixture, diagnostics, source-world data or third-party library is shipped. Entry mod constructor is empty. Mixin requires/expects/allows exactly1site and configuration is required, failing on unsupported target shape. No MixinExtras or new runtime dependency is added.

Metadata pins exact installed Restaurant version0.2.9+motiquies.metadata.1, Minecraft1.21.1 and NeoForge21.1.241. displayTest=IGNORE_SERVER_VERSION, no network channels/registries: matching addon presence/version is not required across client/server. Common Mixin targets common StockpotCookTask and affects its server-level AI selector only; actual dedicated/client integration is still a real-game gate. Build additionally refuses any Restaurant JAR content SHA except the pinned original. Operational deployment must retain that reviewed artifact identity; a matching version string alone is not a runtime SHA certificate.

## Offline RED/GREEN and exact weave

From the canonical repository root, keep the reviewed SDK outside the repository and supply its absolute path (placeholder below):

```powershell
$env:MOTIQUIES_QA_SERVER = 'D:/absolute/path/to/reviewed/qa-server330'
python modules/3.3.0/restaurant-workpoint-e41/build.py baseline
python modules/3.3.0/restaurant-workpoint-e41/build.py
```

The SDK must contain the reviewed mods/ and libraries/ layout; the same exact official Restaurant SHA guard remains mandatory. No download, game start or installation occurs. The builder creates its local build/ directory if absent. MOTIQUIES_QA_SERVER defaults to the original sibling qa-server330 path for the retained external working layout. RESTAURANT_QA_JAVA_HOME may point to the existing JDK21 installation; no game SDK path needs to be embedded in source or registry. The pre-portability builder is retained privately at build/provenance/build.before-sdk-env.py.

In the original external workspace the same default build remains:

    python work/release-3.3.0/fixes-e41-restaurant-workpoint/build.py baseline
    python work/release-3.3.0/fixes-e41-restaurant-workpoint/build.py

Uses existing JDK21 and existing pinned game/Mixin0.8.7/ASM9.8 libraries only. Never starts Minecraft. build/selector-RED.log runs the selector/lambdas from the pinned ORIGINAL class:83checks,13expected failures, including occupied-nearest/farther-available with both configuration values. build/mixin-weave.log uses real MixinTransformer on the COMPLETE original target class, not a handwritten replacement or mocked transform. Full original-method comparison in original-method-diff.tsv proves exactly searchWorkBlock changes; every other original method and field is unchanged. PotCookTask, SteamerCookTask and MaidApproachCookBlockTask transform results are byte-identical. Exact outer-argument redirect weaving is exercised rather than assumed.

After weaving, the headless runner derives a private selector-only execution view from actual original/transformed bytecode, retaining original searchWorkBlock/native lambdas plus injected private methods. It omits unrelated methods/interface loading solely to avoid bootstrapping Minecraft. Test boundaries model POI enumeration, loaded chunks, SIT block tags and entity query results; selector and injected predicate are actual bytecode, not reimplemented selector logic. Generated transformed/selector test artifacts are private evidence and never included in the addon. Test stubs and host Mixin service stay under test/, separate from production compilation against the real SDK.

build/selector-GREEN.log:83checks,0failures. Covers free/self-only/multiple/non-SIT/all-blocked/no-chair cases; all4horizontal directions; native usage false short-circuit and no ownership writes; native POI type, search center/radius and nearest ordering; empty streams; unloaded-chair no block dereference/load. Both sit configuration values are exercised at the selector boundary. Actual Approach ride/stand accept branches remain unmodified and were NOT executed as a real maid/navigation test. Headless tests do not prove runtime navigation, race/fairness, UI or overall meal latency.

build/receipt.json pins output SHA and states gameStarted=false/installed=false/actualAcceptance=false/releaseEligible=false. frozen-review-evidence.json pins source/test/resource/tool hashes and product entry audit; primary-selector-chair-chunk.txt records actual target/Approach/chunk bytecode. Original official JAR is rechecked unchanged.

## Next gate and rollback

Root coordinates independent review first, then a separate controlled isolated game test if approved. Preserve native request/material budgets, all original failed receipts, legacy maids and prior artifacts. Observe loaded nearest occupied versus farther available candidates and normal final product/accounting/closure guards; no direct AI/cook/request calls or fabricated output prove acceptance.

Rollback for a later controlled installation: stop that isolated game normally and remove only this own addon JAR from its reviewed mod set, retaining the original official Restaurant JAR and world/receipts. The addon registers no saved data, ownership or migration schema to undo. Rollback does not erase historical outcomes or restore a world by itself. No rollback/install was performed here.
