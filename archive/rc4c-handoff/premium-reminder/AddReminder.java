import java.nio.file.Files;
import java.nio.file.Path;
import org.objectweb.asm.*;

public final class AddReminder {
    public static void main(String[] args) throws Exception {
        final String auth = "org/xiyu/yee/xiyuslogin/manager/AuthManager";
        final String player = "Lnet/minecraft/server/level/ServerPlayer;";
        ClassReader reader = new ClassReader(Files.readAllBytes(Path.of(args[0])));
        ClassWriter writer = new ClassWriter(reader, ClassWriter.COMPUTE_MAXS);
        int[] inserted = {0};
        reader.accept(new ClassVisitor(Opcodes.ASM9, writer) {
            @Override
            public MethodVisitor visitMethod(int access, String name, String desc, String sig, String[] exceptions) {
                MethodVisitor parent = super.visitMethod(access, name, desc, sig, exceptions);
                if (!name.equals("completeTrueUuidPremiumAuthentication")
                        || !desc.equals("(" + player + "ZLjava/lang/String;)V")) {
                    return parent;
                }
                return new MethodVisitor(Opcodes.ASM9, parent) {
                    @Override
                    public void visitInsn(int opcode) {
                        if (opcode == Opcodes.RETURN) {
                            super.visitVarInsn(Opcodes.ALOAD, 0);
                            super.visitVarInsn(Opcodes.ALOAD, 1);
                            super.visitMethodInsn(Opcodes.INVOKESTATIC,
                                    "org/xiyu/yee/xiyuslogin/compat/PremiumPasswordReminder",
                                    "afterVerifiedLogin", "(L" + auth + ";" + player + ")V", false);
                            inserted[0]++;
                        }
                        super.visitInsn(opcode);
                    }
                };
            }
        }, 0);
        if (inserted[0] != 1) {
            throw new IllegalStateException("Expected one return in the verified-login completion method");
        }
        Files.write(Path.of(args[1]), writer.toByteArray());
    }
}

/*
 * Motiquies Open Source archived source: archive/rc4c-handoff/premium-reminder
 * Purpose, inputs and license notes: see archive/rc4c-handoff/premium-reminder/README.md and archive/README.md.
 * Footer kept after the final class so existing source line numbers (and javac debug tables) remain unchanged.
 */
