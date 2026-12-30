package org.motiquies.motion.mixin;

import moe.motiquies.framepacing.Tuning;
import moe.motiquies.framepacing.VideoSettings;
import net.caffeinemc.mods.sodium.api.config.option.OptionImpact;
import net.caffeinemc.mods.sodium.api.config.structure.ConfigBuilder;
import net.caffeinemc.mods.sodium.api.config.structure.OptionGroupBuilder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import org.motiquies.motion.Options;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(value = VideoSettings.class, remap = false)
abstract class OptionsMixin {
    @Inject(method = "group", at = @At("RETURN"), require = 0)
    private void motiquies$addOptions(ConfigBuilder builder, String title, Tuning[] entries,
                                        CallbackInfoReturnable<OptionGroupBuilder> ci) {
        if ("textures.section".equals(title)) {
            ci.getReturnValue().addOption(builder.createBooleanOption(
                ResourceLocation.fromNamespaceAndPath("motiquies_motion", "workbench_view"))
                .setName(Component.translatable("motiquies.motion.workbench"))
                .setTooltip(Component.translatable("motiquies.motion.workbench.help"))
                .setDefaultValue(false).setImpact(OptionImpact.MEDIUM)
                .setStorageHandler(Options::save)
                .setBinding(value -> Options.workbench = value, () -> Options.workbench));
            ci.getReturnValue().addOption(builder.createBooleanOption(
                ResourceLocation.fromNamespaceAndPath("motiquies_motion", "item_rules"))
                .setName(Component.translatable("motiquies.motion.rules"))
                .setTooltip(Component.translatable("motiquies.motion.rules.help"))
                .setDefaultValue(true).setImpact(OptionImpact.LOW)
                .setStorageHandler(Options::save)
                .setBinding(value -> Options.rules = value, () -> Options.rules));
            ci.getReturnValue().addOption(builder.createBooleanOption(
                ResourceLocation.fromNamespaceAndPath("motiquies_motion", "idle_service"))
                .setName(Component.translatable("motiquies.motion.idle"))
                .setTooltip(Component.translatable("motiquies.motion.idle.help"))
                .setDefaultValue(true).setImpact(OptionImpact.MEDIUM)
                .setStorageHandler(Options::save)
                .setBinding(value -> Options.idle = value, () -> Options.idle));
        }
        if (!"map.section".equals(title)) return;
        ci.getReturnValue().addOption(builder.createBooleanOption(
            ResourceLocation.fromNamespaceAndPath("motiquies_motion", "radar_equipment"))
            .setName(Component.translatable("motiquies.motion.radar"))
            .setTooltip(Component.translatable("motiquies.motion.radar.help"))
            .setDefaultValue(true).setImpact(OptionImpact.MEDIUM)
            .setStorageHandler(Options::save)
            .setBinding(value -> Options.radar = value, () -> Options.radar));
        ci.getReturnValue().addOption(builder.createBooleanOption(
            ResourceLocation.fromNamespaceAndPath("motiquies_motion", "split_save"))
            .setName(Component.translatable("motiquies.motion.map"))
            .setTooltip(Component.translatable("motiquies.motion.map.help"))
            .setDefaultValue(true).setImpact(OptionImpact.MEDIUM)
            .setStorageHandler(Options::save)
            .setBinding(value -> Options.map = value, () -> Options.map));
    }
}
