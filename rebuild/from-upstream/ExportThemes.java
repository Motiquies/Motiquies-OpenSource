import de.keksuccino.fancymenu.util.rendering.ui.theme.*;
import java.nio.file.*;

public final class ExportThemes {
    public static void main(String[] args) throws ReflectiveOperationException, java.io.IOException {
        Path output = Path.of(args[0]);
        for (int i = 1; i < args.length; i++) {
            String type = UITheme.class.getPackageName() + ".themes." + args[i] + "UITheme";
            UITheme theme = Class.forName(type).asSubclass(UITheme.class).getConstructor().newInstance();
            String text = UIColorThemeSerializer.serializeTheme(theme);
            Files.writeString(output.resolve(args[i] + ".json"), text, StandardOpenOption.CREATE_NEW);
        }
    }
}

/*
 * Motiquies Open Source component source: rebuild/from-upstream
 * Purpose, provenance and license terms: see rebuild/from-upstream/README.md, LICENSE and PROVENANCE.md (where present)
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
