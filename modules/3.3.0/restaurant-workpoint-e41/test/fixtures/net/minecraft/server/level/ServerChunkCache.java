package net.minecraft.server.level;import java.util.*;import net.minecraft.world.level.chunk.LevelChunk;public class ServerChunkCache{public final Set<String> unloaded=new HashSet<>();public int checks;public LevelChunk getChunkNow(int x,int z){checks++;return unloaded.contains(x+","+z)?null:new LevelChunk();}}

/*
 * Motiquies Open Source component source: modules/3.3.0/restaurant-workpoint-e41
 * Purpose, provenance and license terms: see modules/3.3.0/restaurant-workpoint-e41/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
