package org.motiquies.menus.mixin;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
@Mixin(net.minecraft.client.Minecraft.class)
abstract class WindowTitle {
    @ModifyExpressionValue(method={"<init>", "updateTitle"}, at=@At(value="INVOKE",
        target="Lnet/minecraft/client/Minecraft;createTitle()Ljava/lang/String;"), require=2)
    private String motiquies$packTitle(String title) {
        if ("Motiquies".equals(title) || "Motiquies 3.5.0".equals(title) || "Motiquies 3.4.5".equals(title) || "Motiquies 3.4.4".equals(title) || "Motiquies 3.4.3".equals(title) || "Motiquies 3.4.2".equals(title) || "Motiquies 3.4.1".equals(title) || "Motiquies 3.4.0".equals(title) || "Motiquies 3.4.0-RC4A".equals(title) || "Motiquies 3.4.0-RC3".equals(title) || "Motiquies 3.4.0-RC4".equals(title) || "Motiquies 3.4.0-RC4B".equals(title) || "Motiquies 3.4.0-RC6".equals(title) || "Motiquies 3.4.0-RC4C".equals(title) || "Motiquies 3.4.0-RC7".equals(title))
            return "Motiquies 3.5.1";
        return title;
    }
}
