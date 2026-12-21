# Historical RC3 rebuild checkpoint

The December 17 comparison used locked Mechanomania 1.1.13.1 inputs and compared 8,878 target paths. It matched 8,825. The CSVs describe the 19 items added in the last comparison and the 53 unresolved paths. This checkpoint concerns historical RC3. For the stable 3.4.0 handoff, first snapshot the current client and server build manifests independently, then repeat the comparison against those targets. Use approved sources for missing mod and media assets.

See docs/PUBLIC-REPRODUCTION.md and docs/TEAM-OPERATIONS.md for the supported workflow. A recovery drill also needs the separately controlled world snapshot, production configuration and access grants.

## Stable 3.4.0 client baseline

stable-3.4.0-client.json records the published standard archive's 4,866 override paths and per-file SHA-256 values, the downloadable mod reference, loader metadata, and both release ZIP hashes. The standard and portable ZIPs were checked against their release hashes. The portable ZIP's embedded modpack.zip matched the standard ZIP byte for byte. This is the client comparison target for a rebuild from pinned upstream inputs. It contains no binaries.

Keep the earlier RC3 unmatched list as historical evidence. A stable server baseline must be collected from an authorized production snapshot or verified deployment artifact, with world, account data and operator settings kept outside Git. Owned fixes should be made in canonical module directories. Source revision, permitted upstream input, toolchain and build command must be recorded per artifact before claiming independent rebuild support.
