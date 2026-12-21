package net.minecraft.server.level;import java.util.*;import net.minecraft.core.*;import net.minecraft.world.phys.*;import net.minecraft.world.entity.ai.village.poi.*;import net.minecraft.world.level.block.state.*;public class ServerLevel{public final PoiManager poi=new PoiManager();public final ServerChunkCache chunks=new ServerChunkCache();public final Set<BlockPos> stools=new HashSet<>();public final Map<BlockPos,List<?>> occupants=new HashMap<>();public int blockReads,entityReads;public final Set<BlockPos> blockPositions=new HashSet<>();public PoiManager getPoiManager(){return poi;}public ServerChunkCache getChunkSource(){return chunks;}public BlockState getBlockState(BlockPos p){blockReads++;blockPositions.add(p);if(chunks.unloaded.contains((p.x>>4)+","+(p.z>>4)))throw new AssertionError("Unloaded block read");return new BlockState(stools.contains(p));}@SuppressWarnings("unchecked")public <T>List<T> getEntitiesOfClass(Class<T> c,AABB box){entityReads++;return (List<T>)occupants.getOrDefault(box.pos,List.of());}}

/*
 * Motiquies Open Source component source: modules/3.3.0/restaurant-workpoint-e41
 * Purpose, provenance and license terms: see modules/3.3.0/restaurant-workpoint-e41/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
