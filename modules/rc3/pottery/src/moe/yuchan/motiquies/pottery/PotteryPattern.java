package moe.yuchan.motiquies.pottery;

import com.mojang.serialization.Codec;
import net.minecraft.core.Registry;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;

public record PotteryPattern(ResourceLocation asset) {
    public static final ResourceKey<Registry<PotteryPattern>> REGISTRY = ResourceKey.createRegistryKey(
            ResourceLocation.fromNamespaceAndPath("motiquies_pottery_compat", "decorated_pot_pattern"));
    public static final String COMPONENT = "minecraft:provides_pottery_pattern";
    public static final String UPDATE_TAG = "motiquies_pottery:render_patterns_v1";
    static final Codec<PotteryPattern> CODEC = ResourceLocation.CODEC.fieldOf("asset_id")
            .xmap(PotteryPattern::new, PotteryPattern::asset).codec();

    public interface Display {
        CompoundTag motiquies$renderPatterns();
    }
}

/*
 * Motiquies Open Source component source: modules/rc3/pottery
 * Purpose, provenance and license terms: see modules/rc3/pottery/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
