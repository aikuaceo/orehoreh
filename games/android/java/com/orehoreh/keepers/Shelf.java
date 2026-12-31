package com.orehoreh.keepers;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/**
 * 앱 안에 담긴 게임 파일을 주소로 꺼내 준다. 인터넷에서 받는 것은 하나도 없다.
 * 안드로이드 없이도 시험할 수 있도록 파일을 여는 법만 밖에서 받는다(시험은 tools/ShelfServer.java).
 */
public final class Shelf {
  /** 앱 안쪽 화면에만 쓰는 주소. 구글이 이런 쓰임으로 비워 둔 이름이라 바깥 인터넷에는 없다 */
  public static final String HOST = "appassets.androidplatform.net";

  public interface Opener { InputStream open(String name) throws IOException; }

  private final Opener opener;
  private final Map<String, String> same = new HashMap<>();   // 여러 게임에 똑같이 든 파일은 한 벌만 담고, 여기에 '이 이름은 저 파일'이라고 적어 둔다
  /** 앱을 켜면 열 쪽: 대문이 들어 있으면 hub, 게임 하나만 담은 앱이면 그 게임(g1, g2, g3). 무엇이 담겼는지 보고 안다 */
  public final String home;

  public Shelf(Opener opener) {
    this.opener = opener;
    try (BufferedReader r = new BufferedReader(new InputStreamReader(opener.open("same.txt"), StandardCharsets.UTF_8))) {
      for (String line; (line = r.readLine()) != null; ) { int t = line.indexOf('\t'); if (t > 0) same.put(line.substring(0, t), line.substring(t + 1)); }
    } catch (IOException none) { /* 표가 없으면 모두 제자리에 있는 것이다 */ }
    String first = "hub"; for (String g : new String[] {"hub", "g1", "g2", "g3"}) try (InputStream in = open(g + "/index.html")) { first = g; break; } catch (IOException none) { /* 담기지 않은 쪽 */ }
    home = first;
  }

  /** 주소의 경로(/g1/js/main.js)를 담긴 이름(g1/js/main.js)으로. 담을 수 없는 이름이면 null */
  public String name(String path) {
    if (path == null) return null;
    int i = 0; while (i < path.length() && path.charAt(i) == '/') i++;
    String n = path.substring(i);
    if (n.isEmpty()) n = home + "/index.html"; else if (n.endsWith("/")) n += "index.html";
    for (String part : n.split("/")) if (part.equals("..") || part.equals(".") || part.isEmpty()) return null;
    return n;
  }

  /** 경로에 있는 파일을 연다. 없으면 IOException */
  public InputStream open(String path) throws IOException {
    String n = name(path); if (n == null) throw new IOException("이름이 바르지 않음");
    String s = same.get(n); return opener.open(s != null ? s : n);
  }

  /** 글로 된 파일인가(글자 묶음을 함께 알려야 하는가) */
  public static boolean text(String mime) { return mime.startsWith("text/") || mime.equals("application/json") || mime.equals("image/svg+xml"); }

  public static String mime(String path) {
    int d = path.lastIndexOf('.'); String e = d < 0 || path.indexOf('/', d) >= 0 ? "" : path.substring(d + 1).toLowerCase(Locale.ROOT);
    switch (e) {
      case "": case "html": return "text/html";          // 폴더 주소는 그 안의 index.html 이다
      case "js": case "mjs": return "text/javascript";   // 이 이름이 아니면 모듈이 열리지 않는다
      case "css": return "text/css";
      case "json": return "application/json";
      case "txt": case "csv": case "md": return "text/plain";
      case "svg": return "image/svg+xml";
      case "png": return "image/png";
      case "jpg": case "jpeg": return "image/jpeg";
      case "webp": return "image/webp";
      case "gif": return "image/gif";
      case "ico": return "image/x-icon";
      case "mp3": return "audio/mpeg";
      case "ogg": return "audio/ogg";
      case "wav": return "audio/wav";
      case "mp4": return "video/mp4";
      case "woff2": return "font/woff2";
      case "woff": return "font/woff";
      case "wasm": return "application/wasm";
      default: return "application/octet-stream";
    }
  }
}
