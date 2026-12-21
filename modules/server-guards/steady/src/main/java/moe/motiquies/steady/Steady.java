package moe.motiquies.steady;

import dev.ryanhcode.sable.api.SubLevelHelper;
import dev.ryanhcode.sable.api.sublevel.SubLevelContainer;
import dev.ryanhcode.sable.neoforge.event.ForgeSablePostPhysicsTickEvent;
import dev.ryanhcode.sable.sublevel.ServerSubLevel;
import java.util.*;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.level.LevelEvent;
import org.joml.Vector3d;

@Mod(value="motiquies_steady",dist=Dist.DEDICATED_SERVER)
public final class Steady {
    private static final Scope scope=Scope.parse(System.getProperty("motiquies.steady.vehicle"));
    private final Rebound state=new Rebound();
    private ServerSubLevel last;
    private static final Map<ServerSubLevel,UUID> selected=new WeakHashMap<>();
    private final Vector3d linear=new Vector3d(),angular=new Vector3d();
    public Steady() {
        NeoForge.EVENT_BUS.addListener(this::update);
        NeoForge.EVENT_BUS.addListener(this::unload);
    }
    private void unload(LevelEvent.Unload event) {
        if(event.getLevel().isClientSide())return;
        if(last!=null && last.getLevel()==event.getLevel()){state.reset();last=null;}
        selected.keySet().removeIf(b->b.getLevel()==event.getLevel());
    }
    public static UUID target(ServerSubLevel body) {
        if(scope==null || body.isRemoved() || !body.getLevel().getServer().isSameThread())return null;
        var parent=selected.get(body);
        if(parent==null)return null;
        // Revalidate the mechanical connection at point of use. A loading dependency
        // alone (such as a rope) must never grant access to another chassis' wheels.
        for(var actor:body.getPlot().getBlockEntityActors()){
            if(!(actor instanceof dev.simulated_team.simulated.content.blocks.swivel_bearing.link_block.SwivelBearingPlateBlockEntity plate))continue;
            var deps=plate.sable$getConnectionDependencies();
            if(deps!=null)for(var linked:deps)if(linked!=null && !linked.isRemoved() && parent.equals(linked.getUniqueId()))return parent;
        }
        return null;
    }
    private static boolean near(ServerSubLevel a,ServerSubLevel b) {
        var x=a.boundingBox();var y=b.boundingBox();
        return !(x.maxX()+3<y.minX() || x.minX()>y.maxX()+3 ||
                 x.maxY()+3<y.minY() || x.minY()>y.maxY()+3 ||
                 x.maxZ()+3<y.minZ() || x.minZ()>y.maxZ()+3);
    }
    private void update(ForgeSablePostPhysicsTickEvent event) {
        var s=event.getPhysicsSystem();
        var level=s.getLevel();
        if(scope==null || !level.getServer().isSameThread() || level.dimension()!=net.minecraft.world.level.Level.OVERWORLD)return;
        selected.clear();
        var c=SubLevelContainer.getContainer(level);
        if(c==null){state.reset();last=null;return;}
        var bodies=c.getAllSubLevels();
        boolean disabled=Boolean.getBoolean("motiquies.steady.disable") || bodies.size()<scope.all().size() ||
             s.getConfig().substepsPerTick!=2 || s.getConfig().solverIterations!=18;
        if(disabled || !(c.getSubLevel(scope.chassis()) instanceof ServerSubLevel b) || b.isRemoved()){
            state.reset();last=null;return;
        }
        if(last!=b){state.reset();last=b;}
        var pipe=s.getPipeline();
        {
            if(state.idle() && b.latestLinearVelocity.y> -0.8 && b.latestLinearVelocity.y<5.5)return;
            var v=pipe.getLinearVelocity(b,linear);
            var w=pipe.getAngularVelocity(b,angular);
            if(!state.update(b,b.logicalPose().position().y,v.y,v.x*v.x+v.z*v.z,w.lengthSquared()))return;
            var chain=SubLevelHelper.getLoadingDependencyChain(b);
            var mass=b.getMassTracker();
            if(chain.size()!=scope.all().size() || !chain.contains(b) || mass==null || mass.isInvalid()){state.reset();return;}
            double hi=mass.getMass(),lo=hi;
            for(var m:chain){
                if(!scope.all().contains(m.getUniqueId()) || m.isRemoved() || m.getLevel()!=level ||
                      !m.logicalPose().position().isFinite() || !m.logicalPose().orientation().isFinite()){state.reset();return;}
                var md=m.getMassTracker();
                if(md==null || md.isInvalid() || !(md.getMass()>0 && md.getMass()<=hi)){state.reset();return;}
                lo=Math.min(lo,md.getMass());
            }
            if(!Double.isFinite(hi) || hi<lo*10){state.reset();return;}
            for(int j=0;j<bodies.size();j++){
                var other=bodies.get(j);
                if(chain.contains(other))continue;
                if(other.isRemoved() || !Scope.quiet(other.latestLinearVelocity.lengthSquared(),other.latestAngularVelocity.lengthSquared())){
                    state.reset();return;
                }
                for(var m:chain)if(near(m,other)){state.reset();return;}
            }
            for(var m:chain)if(m!=b)selected.put(m,b.getUniqueId());
        }
    }
}
