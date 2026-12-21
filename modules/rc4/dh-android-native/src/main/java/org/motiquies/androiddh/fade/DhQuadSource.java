/*
 * First-party Motiquies Android DH compatibility wrapper (recovered from our
 * own published QA JAR; see ../../../../../../PROVENANCE.md). Rewrites a
 * Distant Horizons GLSL source string textually; no upstream shader file is
 * redistributed here.
 */
package org.motiquies.androiddh.fade;

/**
 * On Android Krypton (GL4ES), fullscreen DH quad passes need explicit vertex
 * positions because the legacy GL profile does not provide the same
 * {@code gl_VertexID} behavior as desktop GL. Only the exact known
 * {@code quad_apply.vert} source is rewritten; any other shader or
 * include-only load returns unchanged.
 */
public final class DhQuadSource {
   private static final String ASSET = "assets/distanthorizons/shaders/shared/gl/quad_apply.vert";
   private static final String VERTEX_ATTRIBUTE = "in vec2 vPosition;";
   private static final String CLIP_POSITION = "gl_Position = vec4(vPosition, 1.0, 1.0);";
   private static final String COORDINATES = "TexCoord = vPosition.xy * 0.5 + 0.5;";

   private DhQuadSource() {
   }

   /**
    * Returns the patched shader source when {@code path}, {@code isInclude}
    * and all three expected declarations match; otherwise returns the input
    * unchanged.
    */
   public static String apply(String path, boolean isInclude, String source) {
      if (!isInclude && ASSET.equals(path)
            && source.contains(VERTEX_ATTRIBUTE)
            && source.contains(CLIP_POSITION)
            && source.contains(COORDINATES)) {
         // Derive both axes from gl_VertexID for a triangle strip covering the
         // full-screen quad (ids 1,2,4 map to +1; 0,3,6 map to -1).
         String generated = "int id = gl_VertexID;\n"
               + "    vec2 vPosition = vec2(id == 1 || id == 2 || id == 4 ? 1.0 : -1.0,\n"
               + "                          id == 2 || id == 4 || id == 5 ? 1.0 : -1.0);\n";
         return source.replace(VERTEX_ATTRIBUTE, "")
               .replace(CLIP_POSITION, generated + CLIP_POSITION);
      } else {
         return source;
      }
   }
}
