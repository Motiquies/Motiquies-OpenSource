package moe.motiquies.meter;
import org.lwjgl.opengl.*;
import java.util.function.LongSupplier;
import static org.lwjgl.opengl.GL15C.*;
import static org.lwjgl.opengl.GL33C.GL_TIMESTAMP;
import static org.lwjgl.opengl.GL33C.glGetQueryObjectui64;
import static org.lwjgl.opengl.GL33C.glQueryCounter;

/** Two timestamps enclose GameRenderer.render. Do not synchronize the GPU for profiling. */
final class Timing {
    private static final int CAP=16;
    private final int[] begin=new int[CAP],end=new int[CAP],row=new int[CAP];
    private int head,queued;
    private boolean available,pending;
    private LongSupplier cpu;
    private long before=-1;
    String device="unavailable";
    Timing(){
        try {
            var b=java.lang.management.ManagementFactory.getThreadMXBean();
            if(b.isCurrentThreadCpuTimeSupported() && b.isThreadCpuTimeEnabled())cpu=b::getCurrentThreadCpuTime;
        }catch(LinkageError|RuntimeException ignored){}
        try {
            String name=GL11C.glGetString(GL11C.GL_RENDERER);
            if(name!=null)device=name.replaceAll("[\\r\\n\\t]"," ").substring(0,Math.min(120,name.length()));
            var c=GL.getCapabilities();
            available=(c.OpenGL33||c.GL_ARB_timer_query)&&c.glQueryCounter!=0&&c.glGetQueryObjectui64v!=0;
            if(available){
                for(int i=0;i<CAP;i++){
                    begin[i]=glGenQueries();end[i]=glGenQueries();
                    if(begin[i]==0||end[i]==0){available=false;break;}
                }
            }
        }catch(LinkageError|RuntimeException err){available=false;}
    }
    long cpuDelta(){
        if(cpu==null)return -1;
        try {
            long last=before;before=cpu.getAsLong();
            return last>=0&&before>=last?before-last:-1;
        }catch(LinkageError|RuntimeException ex){cpu=null;return -1;}
    }
    void render(boolean enter){
        if(!available)return;
        try {
            int t=(head+queued)%CAP;
            if(enter){
                if(!pending&&queued<CAP){glQueryCounter(begin[t],GL_TIMESTAMP);pending=true;}
            }else if(pending){
                glQueryCounter(end[t],GL_TIMESTAMP);
                queued++;pending=false;row[t]=-2;
            }
        }catch(LinkageError|RuntimeException ex){available=false;}
    }
    void resolve(long[] gpu,int current){
        if(!available)return;
        try {
            if(queued>0){
                int t=(head+queued-1)%CAP;
                if(row[t]==-2)row[t]=current;
            }
            while(queued>0){
                if(glGetQueryObjecti(end[head],GL_QUERY_RESULT_AVAILABLE)==0 ||
                   glGetQueryObjecti(begin[head],GL_QUERY_RESULT_AVAILABLE)==0)return;
                if(row[head]>=0){
                    long dt=glGetQueryObjectui64(end[head],GL_QUERY_RESULT)-glGetQueryObjectui64(begin[head],GL_QUERY_RESULT);
                    if(dt>0&&dt<60_000_000_000L)gpu[row[head]]=dt;
                }
                head=(head+1)%CAP;queued--;
            }
        }catch(LinkageError|RuntimeException ex){available=false;}
    }
    void close(){
        for(int i=0;i<CAP;i++){
            try {
                if(begin[i]!=0)glDeleteQueries(begin[i]);
                if(end[i]!=0)glDeleteQueries(end[i]);
            }catch(LinkageError|RuntimeException ignored){break;}
        }
    }
}
