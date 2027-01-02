package localqa;

import java.security.Permission;

/** Additional process-local restrictions for the isolated JDK 21 fixture only. */
@SuppressWarnings("removal")
public final class LocalOnly extends SecurityManager {
    @Override public void checkPermission(Permission permission) {
        String type = permission.getClass().getName();
        if (type.equals("java.net.SocketPermission") ||
            (type.equals("javax.sound.sampled.AudioPermission") && permission.getName().equals("record")) ||
            (type.equals("java.lang.RuntimePermission") && permission.getName().equals("setSecurityManager"))) {
            throw new SecurityException("Isolated UI fixture");
        }
    }
    @Override public void checkExec(String item) { throw new SecurityException("Subprocess denied"); }
    @Override public void checkConnect(String host, int port) { throw new SecurityException("Offline"); }
    @Override public void checkConnect(String host, int port, Object context) { throw new SecurityException("Offline"); }
    @Override public void checkAccept(String host, int port) { throw new SecurityException("Offline"); }
    @Override public void checkMulticast(java.net.InetAddress group) { throw new SecurityException("Offline"); }
    @Override public void checkListen(int port) { throw new SecurityException("Offline"); }
}
