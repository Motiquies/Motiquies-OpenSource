package moe.yuchan.motiquies.wilderness;

import net.minecraft.core.BlockPos;
import net.minecraft.core.QuartPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BiomeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.level.biome.BiomeManager;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;

/** Builds the biome preview in slices without requesting terrain chunks. */
final class ExplorerMapPreview {
    private static final int WIDTH = MapItem.IMAGE_WIDTH;
    private static final int AREA = WIDTH * WIDTH;
    private final byte[] colors = new byte[AREA];
    private final boolean[] watery = new boolean[AREA];
    private final BlockPos.MutableBlockPos sample = new BlockPos.MutableBlockPos();
    private final BiomeManager biomes;
    private final int stride;
    private final int left;
    private final int top;
    private int sampled;
    private int painted;

    ExplorerMapPreview(ServerLevel level, BlockPos target, byte zoom) {
        var bounds = MapItemSavedData.createFresh(target.getX(), target.getZ(), zoom, true, true, level.dimension());
        stride = 1 << zoom;
        left = bounds.centerX / stride - WIDTH / 2;
        top = bounds.centerZ / stride - WIDTH / 2;
        var chunks = level.getChunkSource();
        biomes = level.getBiomeManager().withDifferentSource((x, y, z) -> {
            var loaded = chunks.getChunkNow(QuartPos.toSection(x), QuartPos.toSection(z));
            return loaded == null ? level.getUncachedNoiseBiome(x, y, z) : loaded.getNoiseBiome(x, y, z);
        });
    }

    boolean advance(long deadline) {
        // Check the budget between small batches. Never ask a chunk future to complete from this path.
        while (painted < AREA && System.nanoTime() < deadline) {
            for (int step = 0; step < 32 && painted < AREA; step++) {
                if (sampled < AREA) {
                    int x = sampled % WIDTH;
                    int z = sampled / WIDTH;
                    watery[sampled++] = biomes.getBiome(sample.set((left + x) * stride, 0, (top + z) * stride))
                            .is(BiomeTags.WATER_ON_MAP_OUTLINES);
                } else {
                    paint(painted++);
                }
            }
        }
        return painted == AREA;
    }

    byte[] colors() {
        return colors;
    }

    private void paint(int pixel) {
        int x = pixel % WIDTH;
        int z = pixel / WIDTH;
        if (x == 0 || x == WIDTH - 1 || z == 0 || z == WIDTH - 1) {
            return;
        }
        int waterNeighbors = 0;
        for (int dz = -1; dz <= 1; dz++) {
            for (int dx = -1; dx <= 1; dx++) {
                if ((dx != 0 || dz != 0) && watery[pixel + dx + dz * WIDTH]) {
                    waterNeighbors++;
                }
            }
        }
        if (!watery[pixel]) {
            if (waterNeighbors != 0) {
                var shade = waterNeighbors > 3 ? MapColor.Brightness.NORMAL : MapColor.Brightness.LOWEST;
                colors[pixel] = MapColor.COLOR_BROWN.getPackedId(shade);
            }
            return;
        }
        if (waterNeighbors == 8 && z % 2 != 0) {
            return;
        }
        MapColor.Brightness shade;
        if (waterNeighbors == 8) {
            int band = (x + (int) (Mth.sin(z) * 7)) / 8 % 5;
            shade = switch (band) {
                case 0, 4 -> MapColor.Brightness.LOW;
                case 1, 3 -> MapColor.Brightness.NORMAL;
                case 2 -> MapColor.Brightness.HIGH;
                default -> MapColor.Brightness.LOWEST;
            };
        } else {
            shade = waterNeighbors > 5 ? MapColor.Brightness.NORMAL
                    : waterNeighbors > 1 ? MapColor.Brightness.LOW : MapColor.Brightness.LOWEST;
        }
        colors[pixel] = MapColor.COLOR_ORANGE.getPackedId(shade);
    }
}
