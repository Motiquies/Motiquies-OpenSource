package net.minecraft.core; public class BlockPos extends Vec3i {public BlockPos(int x,int y,int z){super(x,y,z);}public BlockPos below(){return new BlockPos(x,y-1,z);}public BlockPos relative(Direction d){return new BlockPos(x+d.x,y+d.y,z+d.z);}public int getX(){return x;}public int getZ(){return z;}public double distSqr(Vec3i p){return (x-p.x)*(x-p.x)+(y-p.y)*(y-p.y)+(z-p.z)*(z-p.z);}public boolean equals(Object o){return o instanceof BlockPos p&&p.x==x&&p.y==y&&p.z==z;}public int hashCode(){return java.util.Objects.hash(x,y,z);}public String toString(){return x+","+y+","+z;}}

/*
 * Motiquies Open Source component source: modules/3.3.0/restaurant-workpoint-e41
 * Purpose, provenance and license terms: see modules/3.3.0/restaurant-workpoint-e41/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
