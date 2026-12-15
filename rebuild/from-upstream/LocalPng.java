import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;

/** Serialize a caller-supplied PNG with the legacy JDK encoding. No external files or downloads. */
public final class LocalPng {
    public static void main(String[] args) throws Exception {
        ImageIO.setUseCache(false);
        BufferedImage source = ImageIO.read(System.in);
        if (source == null) throw new IllegalArgumentException("No image");
        BufferedImage result = switch (args[0]) {
            case "indexed" -> source;
            case "argb" -> {
                int w = source.getWidth(), h = source.getHeight();
                var packed = new BufferedImage(w, h, BufferedImage.TYPE_INT_ARGB);
                packed.setRGB(0, 0, w, h, source.getRGB(0, 0, w, h, null, 0, w), 0, w);
                yield packed;
            }
            default -> throw new IllegalArgumentException("Unknown layout");
        };
        if (!ImageIO.write(result, "png", System.out)) throw new IllegalStateException("PNG writer unavailable");
    }
}
