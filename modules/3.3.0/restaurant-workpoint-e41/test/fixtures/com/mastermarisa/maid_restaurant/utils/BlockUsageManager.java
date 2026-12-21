package com.mastermarisa.maid_restaurant.utils;import java.util.*;import net.minecraft.core.BlockPos;public class BlockUsageManager{public static final Map<BlockPos,Integer> users=new HashMap<>();public static int getUserCount(BlockPos p){return users.getOrDefault(p,0);}}

/*
 * Motiquies Open Source component source: modules/3.3.0/restaurant-workpoint-e41
 * Purpose, provenance and license terms: see modules/3.3.0/restaurant-workpoint-e41/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
