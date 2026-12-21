package net.minecraft.world.entity.ai.village.poi; import net.minecraft.core.*; public record PoiRecord(BlockPos pos,Holder<PoiType> type){public BlockPos getPos(){return pos;}}
