package com.github.tartaricacid.touhoulittlemaid.entity.passive;import net.minecraft.core.BlockPos;public class EntityMaid{public BlockPos pos=new BlockPos(0,5,0),brain=pos;public float radius=64;public BlockPos getBrainSearchPos(){return brain;}public BlockPos blockPosition(){return pos;}public float getRestrictRadius(){return radius;}}

/*
 * Motiquies Open Source component source: modules/3.3.0/restaurant-workpoint-e41
 * Purpose, provenance and license terms: see modules/3.3.0/restaurant-workpoint-e41/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
