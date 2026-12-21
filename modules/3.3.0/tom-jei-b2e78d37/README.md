# Tom / JEI search compatibility 1.0.3-production

This first-party client compatibility source preserves the installed modified Tom
2.4.1-perf5.2 and JEI 19.44.0.403 JARs. Existing module ownership and declared
All Rights Reserved license remain unchanged. Third-party code is not bundled.

`production` describes the diagnostic-free artifact layout. `releaseEligible`
remains false: this exact artifact still requires independent review and actual
client acceptance. It has not been installed or deployed by this change.

Build from this directory, with the existing external pinned QA SDK inputs and a
new external output directory:

```powershell
python -B build.py --release-root <release-3.3.0> --output <new-output> --legacy-shim <reviewed-1.0.2-e36.jar>
```

The builder verifies the original Tom, JEI and reviewed 1.0.2 hashes; compiles only
`src/main/java`; packages an explicit seven-class product; and runs the real Mixin
weave, 15 isolation checks and extended focus/lifecycle/display event contracts
with the product JAR on the classpath. An actual compiled-method comparison with
1.0.2 proves all 13 retained runtime method bodies are identical. Only four own
diagnostic methods, one diagnostic interface, its two classes and the unused
`buttonSearchType` shadow are removed. The `searchField` shadow and JEI runtime
accessor still serve gameplay and remain.

The archive verifier rejects diagnostic references/entrypoints, test/vendor
classes and unlisted resources. Tools, fixtures and `src/diagnostics` are outside
the production source set. The old reviewed artifact is read-only, never edited.

## Preserved diagnostics

`src/diagnostics` retains exact source bytes from main
352b346ab0e1316f69aebd8a2728906c173b20f8: the two probe types, the old mod entrypoint,
the old terminal mixin and the external JDI tool. These files are archival QA
source, not standalone production mixins. Their previous import origin metadata
and origin hashes are retained in the source lock when paths move. The old
1.0.2 source and artifact outside this repository remain untouched.

Root-controlled acceptance can inspect native fields externally; no product
`probeSnapshot` API is retained. Verify actual rebind/unbind, hidden-overlay
editing, IME, lifecycle/input and personal-data preservation against this new SHA.
Earlier 1.0.2 actual acceptance remains useful evidence, not an actual-run claim
for 1.0.3. Rollback restores the reviewed original 1.0.2 artifact as an explicit
QA operation; never install both versions together.
