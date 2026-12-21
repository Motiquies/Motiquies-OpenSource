package org.motiquies.client.mixin;
import java.io.*;
import java.util.HashMap;
import net.minecraft.core.Registry;
import net.minecraft.world.level.biome.Biome;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;
import org.spongepowered.asm.mixin.gen.Invoker;
import xaero.map.file.MapSaveLoad;
import xaero.map.region.MapBlock;
@Mixin(value=MapSaveLoad.class,remap=false)
public interface NativeMapSaveAccess {
 @Accessor("regionSavePalette") HashMap<?,?> motiquies$blockPalette();
 @Accessor("regionSaveBiomePalette") HashMap<?,?> motiquies$biomePalette();
 @Invoker("savePixel") void motiquies$savePixel(MapBlock block,DataOutputStream out,Registry<Biome> biomes)throws IOException;
}

/*
 * Motiquies Open Source component source: modules/client-data-migration
 * Purpose, provenance and license terms: see modules/client-data-migration/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
