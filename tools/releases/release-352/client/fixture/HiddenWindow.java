package lab352.mixin;

import com.mojang.blaze3d.platform.Window;
import java.nio.file.Files;
import java.nio.file.Path;
import org.lwjgl.glfw.GLFW;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Same hidden-window strategy as the 3.5.1 fixture. */
@Mixin(Window.class)
abstract class HiddenWindow {
    @Shadow @Final private long window;
    @Inject(method = "<init>", at = @At(value = "INVOKE", target = "Lorg/lwjgl/glfw/GLFW;glfwDefaultWindowHints()V",
        shift = At.Shift.AFTER, remap = false))
    private void lab$hidden(CallbackInfo info) {
        if (!Files.isRegularFile(Path.of(".offline-ui-lab"))) throw new IllegalStateException();
        GLFW.glfwWindowHint(GLFW.GLFW_VISIBLE, 0);
        GLFW.glfwWindowHint(GLFW.GLFW_FOCUSED, 0);
        GLFW.glfwWindowHint(GLFW.GLFW_FOCUS_ON_SHOW, 0);
    }

    @Inject(method = "<init>", at = @At("RETURN"))
    private void lab$keepHidden(CallbackInfo info) { GLFW.glfwHideWindow(window); }
}
