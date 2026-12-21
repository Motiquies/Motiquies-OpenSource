package moe.yuchan.motiquies.wilderness;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pools.JigsawPlacement;
import net.minecraft.world.level.levelgen.structure.pools.StructureTemplatePool;
import net.minecraft.world.level.levelgen.structure.pools.alias.PoolAliasLookup;
import net.minecraft.world.level.levelgen.structure.structures.JigsawStructure;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.Optional;
import java.util.function.Predicate;

import static moe.yuchan.motiquies.wilderness.MotiquiesWilderness.MOD_ID;

final class CampStructure extends Structure {
    private static final int[] BIOME_SAMPLE_HEIGHTS = {68, 100, 148};
    private static final int NO_BIOME = Integer.MIN_VALUE;
    private static final MapCodec<CampStructure> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            settingsCodec(instance),
            StructureTemplatePool.CODEC.fieldOf("start_pool").forGetter(camp -> camp.pool),
            Codec.BOOL.optionalFieldOf("requires_yard", false).forGetter(camp -> camp.requiresYard)
    ).apply(instance, CampStructure::new));
    private static final DeferredRegister<StructureType<?>> TYPES = DeferredRegister.create(Registries.STRUCTURE_TYPE, MOD_ID);
    private static final DeferredHolder<StructureType<?>, StructureType<CampStructure>> TYPE =
            TYPES.register("abandoned_camp", () -> () -> CODEC);

    private final Holder<StructureTemplatePool> pool;
    private final boolean requiresYard;

    private CampStructure(StructureSettings settings, Holder<StructureTemplatePool> pool, boolean requiresYard) {
        super(settings);
        this.pool = pool;
        this.requiresYard = requiresYard;
    }

    static void register(IEventBus bus) {
        TYPES.register(bus);
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context) {
        int x = context.chunkPos().getMiddleBlockX();
        int z = context.chunkPos().getMiddleBlockZ();
        int y = matchingHeight(context.biomeSource(), context.randomState().sampler(), context.validBiome(),
                context.heightAccessor(), x, z);
        if (y == NO_BIOME) {
            return Optional.empty();
        }
        return Optional.of(new GenerationStub(new BlockPos(x, y, z), builder -> {
            var stub = JigsawPlacement.addPieces(context, pool, Optional.empty(), 1, new BlockPos(x, -2, z), false,
                    Optional.of(Heightmap.Types.WORLD_SURFACE_WG), 24, PoolAliasLookup.EMPTY,
                    JigsawStructure.DEFAULT_DIMENSION_PADDING, JigsawStructure.DEFAULT_LIQUID_SETTINGS);
            if (stub.isEmpty()) {
                return;
            }
            var pieces = stub.get().getPiecesBuilder().build();
            if (pieces.pieces().size() < (requiresYard ? 2 : 1)) {
                return;
            }
            var tent = pieces.pieces().getFirst().getBoundingBox();
            if (isDrySurface(context, tent, pieces.calculateBoundingBox(), x, z)) {
                pieces.pieces().forEach(builder::addPiece);
            }
        }));
    }

    boolean couldStartAt(ServerLevel level, ChunkPos chunk) {
        var source = level.getChunkSource();
        return matchingHeight(source.getGenerator().getBiomeSource(), source.randomState().sampler(), biomes()::contains,
                level, chunk.getMiddleBlockX(), chunk.getMiddleBlockZ()) != NO_BIOME;
    }

    private static int matchingHeight(BiomeSource source, Climate.Sampler sampler, Predicate<Holder<Biome>> matches,
                                      LevelHeightAccessor heightLimits, int x, int z) {
        int quartX = QuartPos.fromBlock(x);
        int quartZ = QuartPos.fromBlock(z);
        for (int height : BIOME_SAMPLE_HEIGHTS) {
            if (!heightLimits.isOutsideBuildHeight(height)
                    && matches.test(source.getNoiseBiome(quartX, QuartPos.fromBlock(height), quartZ, sampler))) {
                return height;
            }
        }
        // Custom terrain may put the walking surface above or below the usual Overworld bands.
        int lowest = QuartPos.fromBlock(heightLimits.getMinBuildHeight());
        int highest = QuartPos.fromBlock(heightLimits.getMaxBuildHeight() - 1);
        for (int quartY = lowest; quartY <= highest; quartY++) {
            if (matches.test(source.getNoiseBiome(quartX, quartY, quartZ, sampler))) {
                return Math.max(heightLimits.getMinBuildHeight(), QuartPos.toBlock(quartY));
            }
        }
        return NO_BIOME;
    }

    private static boolean isDrySurface(GenerationContext context, BoundingBox tent, BoundingBox bounds,
                                        int anchorX, int anchorZ) {
        var generator = context.chunkGenerator();
        var height = context.heightAccessor();
        var state = context.randomState();
        int centerX = (tent.minX() + tent.maxX()) / 2;
        int centerZ = (tent.minZ() + tent.maxZ()) / 2;
        int surface = generator.getBaseHeight(centerX, centerZ, Heightmap.Types.WORLD_SURFACE_WG, height, state);
        int surfaceY = surface - 1;
        var surfaceBiome = context.biomeSource().getNoiseBiome(QuartPos.fromBlock(anchorX), QuartPos.fromBlock(surfaceY),
                QuartPos.fromBlock(anchorZ), state.sampler());
        if (height.isOutsideBuildHeight(surfaceY) || !context.validBiome().test(surfaceBiome)) {
            return false;
        }

        // The two rigid pieces share a floor. Check the unmodified terrain under both pieces, including
        // neighboring columns that can flow into the path or yard after the structure changes the surface.
        int floor = tent.minY() + 1;
        if (floor + 1 < generator.getSeaLevel()) {
            return false; // Terrain adaptation can open air below sea level and let water fill it.
        }
        if (surface > floor + 1 && generator.getBaseHeight(centerX, centerZ, Heightmap.Types.OCEAN_FLOOR_WG, height, state) < surface) {
            return false;
        }
        for (int x = bounds.minX() - 1; x <= bounds.maxX() + 1; x++) {
            for (int z = bounds.minZ() - 1; z <= bounds.maxZ() + 1; z++) {
                var column = generator.getBaseColumn(x, z, height, state);
                if (!column.getBlock(floor + 1).getFluidState().isEmpty()
                        || !column.getBlock(floor + 2).getFluidState().isEmpty()) {
                    return false;
                }
            }
        }
        return true;
    }

    @Override
    public StructureType<?> type() {
        return TYPE.get();
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/motiquies-wilderness
 * Purpose, provenance and license terms: see modules/rc3/motiquies-wilderness/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
