package vazkii.patchouli.client.book;
public final class ParserState {
    public static int parses, warnings, renders;
    public static String lastIcon;
    public static void reset() { parses = warnings = renders = 0; lastIcon = null; }
}

/*
 * Motiquies Open Source component source: modules/neoforge-1.21.1/patchouli-flagged-icons--main
 * Purpose, provenance and license terms: see modules/neoforge-1.21.1/patchouli-flagged-icons--main/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
