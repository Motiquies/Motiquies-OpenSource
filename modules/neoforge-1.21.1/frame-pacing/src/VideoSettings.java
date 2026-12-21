package moe.motiquies.framepacing;

import net.caffeinemc.mods.sodium.api.config.*;
import net.caffeinemc.mods.sodium.api.config.structure.ConfigBuilder;
import net.caffeinemc.mods.sodium.api.config.option.OptionImpact;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import static moe.motiquies.framepacing.Tuning.*;
import com.seibel.distanthorizons.core.config.Config;
import com.seibel.distanthorizons.api.enums.rendering.EDhApiRendererMode;

@ConfigEntryPointForge("motiquies_frame_pacing")
public final class VideoSettings implements ConfigEntryPoint {
 private static final StorageEventHandler SAVE=Tuning::save;
 private Component label(String key){return Component.translatable("motiquies.tuning."+key);}
 public void registerConfigLate(ConfigBuilder b){
    var page=b.createOptionPage().setName(label("page"));
    for(var section:new Tuning[][]{{DH,TRANSFORMS,PLACEMENT},{TEXTURES,AMBIENT},{MAP,RADAR,MAP_PROGRESS},{COMBAT,ROSTER}}){
      var group=b.createOptionGroup().setName(label(section[0].key()+".section"));
      if(section[0]==DH){
        group.addOption(b.createBooleanOption(ResourceLocation.fromNamespaceAndPath("motiquies_frame_pacing","distant"))
          .setName(label("distant")).setTooltip(label("distant.help")).setDefaultValue(false)
          .setImpact(OptionImpact.HIGH).setStorageHandler(SAVE)
          .setBinding(VideoSettings::distant,()->Config.Client.Advanced.Debugging.rendererMode.get()!=EDhApiRendererMode.DISABLED));
      }
      for(var t:section){
        var option=b.createBooleanOption(ResourceLocation.fromNamespaceAndPath("motiquies_frame_pacing",t.key()))
          .setName(label(t.key())).setTooltip(label(t.key()+".help")).setDefaultValue(t.initial())
          .setImpact(switch(t){
            case MAP_PROGRESS,COMBAT,ROSTER,PLACEMENT -> OptionImpact.LOW;
            case TEXTURES,AMBIENT,MAP -> OptionImpact.MEDIUM;
            default -> OptionImpact.VARIES;
          })
          .setStorageHandler(SAVE).setBinding(v->t.on=v,()->t.on);
        group.addOption(option);
      }
      page.addOptionGroup(group);
    }
    var mod=b.registerOwnModOptions().setName("Motiquies")
      .setColorTheme(b.createColorTheme().setBaseThemeRGB(0x48D6D2)).addPage(page);
    if(org.motiquies.menus.MenuTheme.androidLoader())org.motiquies.mobilelite.LitePanel.add(b,mod);
 }
 private static void distant(boolean on) {
   Config.Client.quickEnableRendering.set(on);
   Config.Client.Advanced.Debugging.rendererMode.set(on?EDhApiRendererMode.DEFAULT:EDhApiRendererMode.DISABLED);
   Config.Common.WorldGenerator.enableDistantGeneration.set(on);
   Config.Server.enableServerGeneration.set(on);
   Config.Server.enableRealTimeUpdates.set(on);
   Config.Server.synchronizeOnLoad.set(on);
 }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/frame-pacing
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/frame-pacing/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
