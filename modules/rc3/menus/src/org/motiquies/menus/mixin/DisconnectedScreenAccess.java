package org.motiquies.menus.mixin;

import net.minecraft.client.gui.screens.DisconnectedScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.DisconnectionDetails;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(DisconnectedScreen.class)
public interface DisconnectedScreenAccess {
    @Accessor("details")
    DisconnectionDetails motiquies$details();

    @Accessor("parent")
    Screen motiquies$parent();
}
