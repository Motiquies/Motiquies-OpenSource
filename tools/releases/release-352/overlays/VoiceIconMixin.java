package org.motiquies.menus.mixin;

import org.motiquies.menus.VoiceSurface;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;

@Pseudo
@Mixin(targets = "de.maxhenkel.voicechat.gui.widgets.ImageButton", remap = false)
abstract class VoiceIconMixin implements VoiceSurface.Icon {}
