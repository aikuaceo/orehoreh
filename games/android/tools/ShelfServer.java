import com.orehoreh.keepers.Shelf;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpsConfigurator;
import com.sun.net.httpserver.HttpsServer;
import java.io.FileInputStream;
import java.io.FileNotFoundException;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.security.KeyStore;
import java.util.concurrent.Executors;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import javax.net.ssl.KeyManagerFactory;
import javax.net.ssl.SSLContext;

/**
 * 전화기 없이 앱의 속을 시험한다: 다 만든 앱 파일(APK)을 그대로 열어, 앱과 똑같은 코드(Shelf)로 대답하는 작은 서버.
 * 크롬에 --host-resolver-rules 로 appassets.androidplatform.net 을 이 서버로 보내면 앱 안의 화면과 같은 주소로 열린다.
 *   java -cp <Shelf 클래스>:<이 클래스> ShelfServer <앱.apk> <열쇠.p12> <포트>
 */
public class ShelfServer {
  public static void main(String[] a) throws Exception {
    ZipFile z = new ZipFile(a[0]); Shelf shelf = new Shelf(n -> { ZipEntry e = z.getEntry("assets/" + n); if (e == null || e.isDirectory()) throw new FileNotFoundException(n); return z.getInputStream(e); });
    char[] pw = System.getenv().getOrDefault("KEEPERS_KEY_PASS", "keepers-test").toCharArray(); KeyStore ks = KeyStore.getInstance("PKCS12"); try (FileInputStream in = new FileInputStream(a[1])) { ks.load(in, pw); }
    KeyManagerFactory k = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm()); k.init(ks, pw); SSLContext c = SSLContext.getInstance("TLS"); c.init(k.getKeyManagers(), null, null);
    HttpsServer s = HttpsServer.create(new InetSocketAddress("127.0.0.1", Integer.parseInt(a[2])), 64); s.setHttpsConfigurator(new HttpsConfigurator(c)); s.setExecutor(Executors.newFixedThreadPool(12));
    s.createContext("/", x -> { try (HttpExchange e = x) { answer(shelf, e); } catch (IOException ignored) { } }); s.start(); System.out.println("ready " + a[2] + " " + shelf.home);
  }
  static void answer(Shelf shelf, HttpExchange x) throws IOException {
    String p = x.getRequestURI().getPath(), m = Shelf.mime(p); InputStream in; try { in = shelf.open(p); } catch (IOException none) { System.out.println("없음 " + p); x.sendResponseHeaders(404, -1); return; }
    x.getResponseHeaders().set("Content-Type", Shelf.text(m) ? m + "; charset=utf-8" : m); x.getResponseHeaders().set("Cache-Control", "public, max-age=31536000, immutable"); x.getResponseHeaders().set("Access-Control-Allow-Origin", "*");
    x.sendResponseHeaders(200, 0); try (InputStream i = in; OutputStream o = x.getResponseBody()) { i.transferTo(o); }
  }
}
