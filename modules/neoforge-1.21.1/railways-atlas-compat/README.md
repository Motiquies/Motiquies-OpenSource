# motiquies_railways_atlas

Publish the phantom sprites after the physical block atlas has loaded. Verified nine held-item states and one in-world reload with the stock Railways JAR.

Independent Motiquies compatibility source for Minecraft 1.21.1 and NeoForge 21.1.248. Compile with Java 21 and the external matching mapped NeoForge classpath. Include Railways 0.2.1 for NeoForge 1.21.1 as compile-only inputs. Package `src/main/resources` and the compiled Java classes. Build inputs, test worlds and QA classes stay outside the repository.

Tested isolation artifact `motiquies-railways-atlas-0.1.0-isolated.jar` with SHA-256 `f294af3ae3b2bfe00fd37371d6cd9f88627c75983e3dd1174a5cdcb0ec0b35a6`. Side `client`. Roll back by removing this additional mod from the isolated instance. This module is an isolation candidate. Publication and production eligibility are tracked separately.
