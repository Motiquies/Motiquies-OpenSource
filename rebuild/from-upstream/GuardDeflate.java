import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.EOFException;
import java.util.zip.Deflater;
import java.util.zip.DeflaterOutputStream;

/** Raw DEFLATE streams for the historical Gradle JARs, using the same JDK as javac. */
public final class GuardDeflate {
    public static void main(String[] args) throws Exception {
        var input = new DataInputStream(System.in);
        var output = new DataOutputStream(System.out);
        int count = input.readInt();
        for (int i = 0; i < count; i++) {
            int size = input.readInt();
            byte[] plain = input.readNBytes(size);
            if (plain.length != size) throw new EOFException();
            var compressed = new ByteArrayOutputStream();
            var codec = new Deflater(6, true);
            try (var stream = new DeflaterOutputStream(compressed, codec)) {
                stream.write(plain);
            } finally {
                codec.end();
            }
            output.writeInt(compressed.size());
            compressed.writeTo(output);
        }
        output.flush();
    }
}
