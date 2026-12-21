package org.motiquies.androiddh.fade;

public final class DhQuadSource {
   private static final String ASSET = "assets/distanthorizons/shaders/shared/gl/quad_apply.vert";
   private static final String VERTEX_ATTRIBUTE = "in vec2 vPosition;";
   private static final String CLIP_POSITION = "gl_Position = vec4(vPosition, 1.0, 1.0);";
   private static final String COORDINATES = "TexCoord = vPosition.xy * 0.5 + 0.5;";

   private DhQuadSource() {
   }

   public static String apply(String var0, boolean var1, String var2) {
      if (!var1 && "assets/distanthorizons/shaders/shared/gl/quad_apply.vert".equals(var0) && var2.contains("in vec2 vPosition;") && var2.contains("gl_Position = vec4(vPosition, 1.0, 1.0);") && var2.contains("TexCoord = vPosition.xy * 0.5 + 0.5;")) {
         String var3 = "int id = gl_VertexID;\n    vec2 vPosition = vec2(id == 1 || id == 2 || id == 4 ? 1.0 : -1.0,\n                          id == 2 || id == 4 || id == 5 ? 1.0 : -1.0);\n";
         return var2.replace("in vec2 vPosition;", "").replace("gl_Position = vec4(vPosition, 1.0, 1.0);", var3 + "gl_Position = vec4(vPosition, 1.0, 1.0);");
      } else {
         return var2;
      }
   }
}
