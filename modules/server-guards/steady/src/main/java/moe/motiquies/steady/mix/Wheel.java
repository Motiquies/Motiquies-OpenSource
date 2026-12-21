package moe.motiquies.steady.mix;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import com.llamalad7.mixinextras.sugar.ref.LocalRef;
import dev.ryanhcode.sable.sublevel.ServerSubLevel;
import dev.ryanhcode.sable.sublevel.SubLevel;
import moe.motiquies.steady.Steady;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3d;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(targets="dev.ryanhcode.offroad.content.blocks.wheel_mount.WheelMountBlockEntity",remap=false)
abstract class Wheel {
    @Shadow protected abstract int getSteeringSignal();
    // Only the world-normal spring impulse before the local transform, friction and drive.
    @ModifyExpressionValue(method="sable$physicsTick",at=@At(value="INVOKE",ordinal=0,
        target="Ldev/ryanhcode/offroad/content/blocks/wheel_mount/WheelMountBlockEntity$TerrainCastResult;subLevel()Ldev/ryanhcode/sable/sublevel/SubLevel;"),require=1)
    private SubLevel mqs$contact(SubLevel ground,@Local(argsOnly=true) ServerSubLevel body,
                @Local(index=14) double effective,@Local(index=39) Vector3d velocity,@Local(index=45) LocalRef<Vec3> impulse) {
        if(ground!=null)return ground;
        var parent=Steady.target(body);
        if(parent==null)return ground;
        var normal=impulse.get();
        if(normal.x!=0 || normal.z!=0 || !(normal.y>0) || !Double.isFinite(normal.y))return ground;
        var wheel=(com.simibubi.create.content.kinetics.base.KineticBlockEntity)(Object)this;
        if(wheel.getSpeed()!=0 || getSteeringSignal()!=0)return ground;
        double rise=body.logicalPose().orientation().transform(new Vector3d(velocity)).y;
        if(!(Math.abs(rise)<5 && Math.abs(rise)>.04) || !Double.isFinite(effective) || effective<=0)return ground;
        // Bounded dissipative component. No lateral impulse or reversal of the normal.
        double delta=Math.max(-.30*normal.y,Math.min(.70*normal.y,.25*effective*rise));
        impulse.set(new Vec3(0,normal.y-delta,0));
        if(Boolean.getBoolean("motiquies.offlineBench") && Boolean.getBoolean("motiquies.steady.trace"))
            System.out.println("STEADY23 "+parent.toString().substring(0,8)+" "+body.getUniqueId().toString().substring(0,8)+" "+(rise*delta));
        return ground;
    }
}
