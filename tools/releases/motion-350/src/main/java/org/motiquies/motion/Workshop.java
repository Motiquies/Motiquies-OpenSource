package org.motiquies.motion;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.tacz.guns.block.entity.GunSmithTableBlockEntity;
import com.tacz.guns.block.entity.TargetBlockEntity;
import com.tacz.guns.compat.iris.IrisCompat;
import net.minecraft.client.Minecraft;
import net.minecraft.world.level.block.entity.BlockEntity;

public final class Workshop {
    public static boolean outsideView(BlockEntity be, PoseStack stack) {
        if (!Options.workbench || !RenderSystem.isOnRenderThread()) return false;
        if (Options.MEASURE) Options.tested++;
        if (be instanceof GunSmithTableBlockEntity table) {
            var id = table.getId();
            if (id == null || !"tacz".equals(id.getNamespace())) return false;
            switch (id.getPath()) {
                case "gun_smith_table", "ammo_workbench", "attachment_workbench" -> { }
                default -> { return false; }
            }
        } else if (!(be instanceof TargetBlockEntity)) return false;
        var game = Minecraft.getInstance();
        if (game.level == null || be.getLevel() != game.level || be.isRemoved()
                || IrisCompat.isPackInUseQuick() || IrisCompat.isRenderShadow()) return false;
        var cam = game.gameRenderer.getMainCamera();
        if (!cam.isInitialized()) return false;
        var eye = cam.getPosition();
        var p = be.getBlockPos();
        var dir = cam.getLookVector();
        if (!ClipGuard.current().outside(RenderSystem.getProjectionMatrix(), RenderSystem.getModelViewMatrix(),
              stack.last().pose(), p.getX()-eye.x, p.getY()-eye.y, p.getZ()-eye.z, dir.x, dir.y, dir.z)) {
            return false;
        }
        if (Options.MEASURE) Options.rejected++;
        return true;
    }
    private Workshop() {}
}
