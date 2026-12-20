package moe.yuchan.motiquies.dndzh;

import net.minecraft.client.resources.language.I18n;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Pseudo
@Mixin(targets = "mezz.jei.neoforge.platform.ModHelper", remap = false)
abstract class JeiModName {
    // Keep the original metadata and cache intact. JEI reads this name for @ searches.
    @Inject(method = "getModNameForModId(Ljava/lang/String;)Ljava/lang/String;",
            at = @At("RETURN"), cancellable = true, require = 0, remap = false)
    private void motiquies$appendChineseName(String id, CallbackInfoReturnable<String> result) {
        if (!"dndesires".equals(id)) return;
        String key = "motiquies.dnd_zh.search";
        if (!I18n.exists(key)) return;
        String original = result.getReturnValue();
        String local = I18n.get(key);
        if (original != null && !original.contains(local)) {
            result.setReturnValue(original + " / " + local);
        }
    }
}
