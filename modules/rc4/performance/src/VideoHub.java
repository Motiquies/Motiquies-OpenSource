package org.motiquies.mobilelite;
import net.caffeinemc.mods.sodium.api.config.*;
import net.caffeinemc.mods.sodium.api.config.structure.ConfigBuilder;
import net.caffeinemc.mods.sodium.client.config.ConfigManager;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;

@ConfigEntryPointForge("motiquies_mobile_lite")
public final class VideoHub implements ConfigEntryPoint {
    public void registerConfigLate(ConfigBuilder b){
        b.registerOwnModOptions().setName("Motiquies").addPage(b.createExternalPage()
            .setName(Component.translatable("motiquies.performance"))
            .setScreenConsumer(parent -> Minecraft.getInstance().setScreen(new PerformanceScreen(parent,true))));
        MobileLite.hasVideoPage=true;
    }
    static boolean pending(){return ConfigManager.CONFIG==null||ConfigManager.CONFIG.anyOptionChanged();}
    static void reload(){ConfigManager.CONFIG.resetAllOptionsFromBindings();}
}

/*
 * Motiquies Open Source component source: modules/rc4/performance
 * Purpose, provenance and license terms: see modules/rc4/performance/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
