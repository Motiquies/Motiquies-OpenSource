package net.minecraft.world.entity.ai.village.poi; import java.util.*;import java.util.function.*;import java.util.stream.*;import net.minecraft.core.*;public class PoiManager {public enum Occupancy{ANY}public final List<PoiRecord> entries=new ArrayList<>();public int queriedRadius;public BlockPos queriedCenter;public Stream<PoiRecord> getInRange(Predicate<Holder<PoiType>> p,BlockPos center,int radius,Occupancy o){queriedRadius=radius;queriedCenter=center;return entries.stream().filter(v->p.test(v.type())&&v.pos().distSqr(center)<=radius*radius);}}

/*
 * Motiquies Open Source component source: modules/3.3.0/restaurant-workpoint-e41
 * Purpose, provenance and license terms: see modules/3.3.0/restaurant-workpoint-e41/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
