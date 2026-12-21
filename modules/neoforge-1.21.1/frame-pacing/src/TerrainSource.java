package moe.motiquies.dhfast;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;

/** Client-only, original terrain shader of DH 3.2.0-b. No assets bundled. */
public final class TerrainSource {
 private static final String KNOWN="cbcef50c73f16f0d9f53deec7b6e671ebdfe06ea788dd0a1643274ed37b82576";
 private static final System.Logger LOG=System.getLogger("Motiquies-DH-Terrain");
 private TerrainSource(){}
 public static CharSequence patch(CharSequence input){
    String s=input.toString();
    if(s.contains("mqsUseEarly"))return input;
    if(!s.contains("texelFetch(uBlockAtlas") || !s.contains("bayerMatrix4x4(gl_FragCoord.xy)"))return input;
    String hash;
    try{
       hash=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(
         s.replace("\r","").replace("\n","").getBytes(StandardCharsets.UTF_8)));
    }catch(NoSuchAlgorithmException unavailable){return input;}
    if(!KNOWN.equals(hash)){
       LOG.log(System.Logger.Level.INFO,"MQS-DH18 unchanged shader {0}",hash);
       return input;
    }
    int main=s.indexOf("void main()");
    int fetch=s.indexOf("if (vTextureTileId != 0u)",main);
    int dist=s.indexOf("float viewDist = length(vertexWorldPos);",fetch);
    int noise=s.indexOf("if (uNoiseEnabled",dist);
    if(main<0||fetch<=main||dist<=fetch||noise<=dist)return input;
    // Exact bit decomposition of the 4x4 threshold pattern for non-negative pixel positions.
    // The atlas reads use integer texelFetch with a fixed mip and do not require derivatives.
    String src=s;
    String original=src.substring(main).replace("void main()","void mqsBase()");
    String early=src.substring(main,fetch).replace("void main()","void mqsFast()")
       +src.substring(dist,noise).replace("bayerMatrix4x4(gl_FragCoord.xy)","mqsBayer(ivec2(gl_FragCoord.xy))")
       +src.substring(fetch,dist)+src.substring(noise);
    String bayer="\nuniform bool mqsUseEarly;\nfloat mqsBayer(ivec2 p){int t=p.x^p.y;return float(((t&1)<<3)|((p.y&1)<<2)|(t&2)|((p.y&2)>>1))/16.0;}\n";

    return src.substring(0,main)+bayer+original+"\n"+early+"\nvoid main(){if(mqsUseEarly){mqsFast();}else{mqsBase();}}\n";
 }
}
