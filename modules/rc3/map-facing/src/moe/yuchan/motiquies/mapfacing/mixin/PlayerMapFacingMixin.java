package moe.yuchan.motiquies.mapfacing.mixin;

import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.saveddata.maps.MapDecorationType;
import net.minecraft.world.level.saveddata.maps.MapDecorationTypes;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArgs;
import org.spongepowered.asm.mixin.injection.invoke.arg.Args;

@Mixin(MapItemSavedData.class)
abstract class PlayerMapFacingMixin {
    @Shadow @Final public int centerX;
    @Shadow @Final public int centerZ;
    @Shadow @Final public byte scale;
    @Shadow @Final public ResourceKey<Level> dimension;

    @ModifyArgs(method = "addDecoration",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/saveddata/maps/MapDecoration;<init>(Lnet/minecraft/core/Holder;BBBLjava/util/Optional;)V"))
    private void motiquies$matchPlayerMapFacing(Args decoration, Holder<MapDecorationType> type, LevelAccessor level,
                                               String name, double x, double z, double yaw, Component label) {
        Holder<MapDecorationType> finalType = decoration.get(0);
        boolean inside = finalType.is(MapDecorationTypes.PLAYER);
        if (!inside && !finalType.is(MapDecorationTypes.PLAYER_OFF_MAP)
                && !finalType.is(MapDecorationTypes.PLAYER_OFF_LIMITS)) return;

        if (dimension == Level.NETHER && level != null) {
            int time = (int) (level.getLevelData().getGameTime() / 10);
            decoration.set(3, (byte) ((time * time * 34187121 + time * 121 >> 15) & 15));
        } else if (!inside) {
            // The original out-of-map branch leaves the incoming yaw in degrees.
            double offset = yaw < 0 ? -8 : 8;
            decoration.set(3, (byte) ((yaw + offset) * 16 / 360));
        }

        if (inside) {
            int blocksPerPixel = 1 << scale;
            decoration.set(1, motiquies$edgeCoordinate((float) (x - centerX) / blocksPerPixel, decoration.get(1)));
            decoration.set(2, motiquies$edgeCoordinate((float) (z - centerZ) / blocksPerPixel, decoration.get(2)));
        }
    }

    private static byte motiquies$edgeCoordinate(float relative, byte coordinate) {
        if (relative <= -63) return -128;
        if (relative >= 63) return 127;
        return coordinate;
    }
}
