# motiquies_sable_portal_compat

Find a nearby loaded moving Sable destination after a static spectator portal lookup misses. Verified real portal use and kept the vanilla static exit first.

Independent Motiquies compatibility source for Minecraft 1.21.1 and NeoForge 21.1.248. Compile with Java 21 and the external matching mapped NeoForge classpath. Include Motiquies Wilderness 0.1.0 and Sable 1.2.2 from the published 1.2.2.1 file as compile-only inputs. Package `src/main/resources` and the compiled Java classes. Build inputs, test worlds and QA classes stay outside the repository.

Tested isolation artifact `motiquies-sable-portal-compat-0.1.0-isolated.jar` with SHA-256 `c5fc95b8bb220f01394d421aed4b3d899626f3cbffc3c5ebc0dfe30827fbcf02`. Side `both`. Roll back by removing this additional mod from the isolated instance. This module is an isolation candidate. Publication and production eligibility are tracked separately.
