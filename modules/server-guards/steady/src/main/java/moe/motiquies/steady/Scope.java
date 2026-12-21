package moe.motiquies.steady;
import java.util.*;
/** Main chassis first, followed by its exact companion IDs. No default vehicle. */
record Scope(UUID chassis, Set<UUID> all) {
    static Scope parse(String value) {
        if(value==null || value.length()>36*7+6)return null;
        String[] ids=value.split(",",-1);
        if(ids.length!=7)return null;
        Set<UUID> members=new HashSet<>();
        try {
            for(String id:ids){
                UUID u=UUID.fromString(id);
                if(!u.toString().equalsIgnoreCase(id) || !members.add(u))return null;
            }
            return new Scope(UUID.fromString(ids[0]),Set.copyOf(members));
        }catch(IllegalArgumentException invalid){return null;}
    }
    static boolean quiet(double velocitySq,double angularSq) {
        // A resting rigid body retained 1.99834e-35 rad²/s² in this pipeline.
        // Allow only sub-femtoscale angular residue. Translation must be exactly zero.
        return velocitySq==0 && angularSq>=0 && angularSq<1e-30;
    }
}
