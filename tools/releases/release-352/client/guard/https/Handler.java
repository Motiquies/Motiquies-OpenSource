package localqa.https;

import java.io.IOException;
import java.net.Proxy;
import java.net.URL;
import java.net.URLConnection;
import java.net.URLStreamHandler;
import java.net.UnknownHostException;

/** Give offline-aware callers the usual checked network error before any socket/DNS request. */
public final class Handler extends URLStreamHandler {
    @Override protected int getDefaultPort() { return 443; }
    @Override protected URLConnection openConnection(URL url) throws IOException {
        throw new UnknownHostException("Intentionally offline UI fixture");
    }
    @Override protected URLConnection openConnection(URL url, Proxy proxy) throws IOException {
        return openConnection(url);
    }
}
