package org.motiquies.menus.mixin;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
@Mixin(net.minecraft.client.Minecraft.class)
abstract class WindowTitle {
    @ModifyExpressionValue(method={"<init>", "updateTitle"}, at=@At(value="INVOKE",
        target="Lnet/minecraft/client/Minecraft;createTitle()Ljava/lang/String;"), require=2)
    private String motiquies$packTitle(String title) {
        if ("Motiquies 3.4.0-RC4A".equals(title) || "Motiquies 3.4.0-RC3".equals(title) || "Motiquies 3.4.0-RC4".equals(title) || "Motiquies 3.4.0-RC4B".equals(title) || "Motiquies 3.4.0-RC6".equals(title) || "Motiquies 3.4.0-RC4C".equals(title) || "Motiquies 3.4.0-RC7".equals(title))
            return "Motiquies 3.4.0";
        return title;
    }
}

/*
 * Motiquies Open Source component source: archive/rc4c-handoff/next54
 * Purpose, provenance and license terms: see archive/rc4c-handoff/next54/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
