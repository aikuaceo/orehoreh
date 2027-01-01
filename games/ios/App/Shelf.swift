import Foundation
import WebKit

/// 앱 안에 담긴 게임 파일을 주소로 꺼내 주는 선반 (안드로이드의 Shelf.java 와 같은 일). 인터넷에서 받는 것은 하나도 없다.
/// 게임은 oreh://app/g1/js/main.js 같은 주소로 파일을 달라고 하고, 여기서는 앱 꾸러미 안의 web 폴더에서 찾아 준다.
/// web/files.txt(ios/build.mjs 가 만든다)에 적힌 이름만, 글자의 크고 작음까지 똑같을 때만 준다. 거기에 없는 것은 '없음'이다.
/// 웹 화면이 부르는 곳(start, stop)과 답하는 곳(answer)은 모두 큰 실(main)이고, 파일을 읽는 일만 뒤쪽 실에서 한다.
final class Shelf {
  static let scheme = "oreh", host = "app"

  /// 없는 파일을 달라고 했을 때 (점검표에 적는다)
  var missing: ((String) -> Void)?
  /// 놀던 기록(Kept). 파일이 아니라, 게임이 /kept 를 물을 때 그 자리에서 만들어 준다(App/bridge.js 의 ⑦)
  var records: (() -> Data)?
  var count: Int { return names.count }
  /// 앱을 켜면 열 쪽: 대문이 들어 있으면 hub, 게임 하나만 담은 앱(build.mjs --only)이면 그 게임(g1, g2, g3). files.txt 에 무엇이 적혔는지 보고 안다
  private(set) var home = "hub"

  private let root: URL?
  private var names: [String: String] = [:]                    // 주소의 이름 → 실제로 담긴 이름(여러 게임에 똑같이 든 파일은 한 벌만 담겨 있다)
  private var live = Set<ObjectIdentifier>()                   // 아직 답하지 않은 요청
  private let reader = DispatchQueue(label: "com.orehoreh.keepers.shelf", qos: .userInitiated, attributes: .concurrent)

  init() {
    root = Bundle.main.resourceURL?.appendingPathComponent("web", isDirectory: true)
    guard let root = root, let d = try? Data(contentsOf: root.appendingPathComponent("files.txt")), let text = String(data: d, encoding: .utf8) else { Log.say("선반: files.txt 를 읽지 못함"); return }
    var m: [String: String] = [:]
    m.reserveCapacity(2048)
    for line in text.split(separator: "\n") {
      if let t = line.firstIndex(of: "\t") { m[String(line[..<t])] = String(line[line.index(after: t)...]) } else { m[String(line)] = String(line) }
    }
    names = m
    home = ["hub", "g1", "g2", "g3"].first { m[$0 + "/index.html"] != nil } ?? "hub"
  }

  // ── 웹 화면이 파일을 달라고 할 때
  func start(_ task: WKURLSchemeTask) {
    let id = ObjectIdentifier(task), request = task.request
    live.insert(id)
    guard let url = request.url else { live.remove(id); task.didFailWithError(URLError(.badURL)); return }
    let path = url.path, head = request.httpMethod == "HEAD", range = request.value(forHTTPHeaderField: "Range")
    if url.host == Shelf.host, path == "/kept", let d = records?() { answer(task, id, url, 200, "application/json; charset=utf-8", d, nil, head, fresh: true); return }
    guard url.host == Shelf.host, let root = root, let name = self.name(path), let real = names[name] else {
      if path != "/favicon.ico" { missing?(path) }
      answer(task, id, url, 404, "text/plain; charset=utf-8", Data(), nil, head)
      return
    }
    let file = root.appendingPathComponent(real, isDirectory: false), type = Shelf.type(name)
    reader.async {
      let body = try? Data(contentsOf: file)
      DispatchQueue.main.async {
        if let body = body { self.answer(task, id, url, 200, type, body, range, head); return }
        self.missing?(path)
        self.answer(task, id, url, 404, "text/plain; charset=utf-8", Data(), nil, head)
      }
    }
  }

  /// 웹 화면이 그만두라고 한 요청. 이 뒤로는 답하면 안 된다(답하면 앱이 죽는다)
  func stop(_ task: WKURLSchemeTask) { live.remove(ObjectIdentifier(task)) }

  private func answer(_ task: WKURLSchemeTask, _ id: ObjectIdentifier, _ url: URL, _ status: Int, _ type: String, _ body: Data, _ range: String?, _ head: Bool, fresh: Bool = false) {
    guard live.remove(id) != nil else { return }
    var h = ["Content-Type": type, "Access-Control-Allow-Origin": "*", "Cache-Control": fresh ? "no-store" : "public, max-age=31536000, immutable", "Accept-Ranges": "bytes"]
    var code = status, out = body
    if status == 200, let r = range, let s = Shelf.span(r, body.count) {      // 영상이나 소리를 조각으로 달라고 할 때
      code = 206; out = body.subdata(in: s.from ..< (s.to + 1)); h["Content-Range"] = "bytes \(s.from)-\(s.to)/\(body.count)"
    }
    h["Content-Length"] = String(out.count)
    guard let response = HTTPURLResponse(url: url, statusCode: code, httpVersion: "HTTP/1.1", headerFields: h) else { task.didFailWithError(URLError(.cannotParseResponse)); return }
    task.didReceive(response)
    if !head && !out.isEmpty { task.didReceive(out) }
    task.didFinish()
  }

  // ── 이름과 종류
  /// 주소의 경로(/g1/js/main.js)를 담긴 이름(g1/js/main.js)으로. 담을 수 없는 이름이면 nil
  func name(_ path: String) -> String? {
    var n = Substring(path)
    while n.hasPrefix("/") { n = n.dropFirst() }
    var s = String(n)
    if s.isEmpty { s = home + "/index.html" } else if s.hasSuffix("/") { s += "index.html" }
    for part in s.split(separator: "/", omittingEmptySubsequences: false) where part.isEmpty || part == "." || part == ".." { return nil }
    return s
  }

  /// "bytes=100-199" 를 (100, 199)로. 모르는 꼴이면 nil (통째로 준다)
  static func span(_ header: String, _ length: Int) -> (from: Int, to: Int)? {
    guard length > 0, header.hasPrefix("bytes="), !header.contains(",") else { return nil }
    let s = header.dropFirst(6)
    guard let dash = s.firstIndex(of: "-") else { return nil }
    let a = s[..<dash], b = s[s.index(after: dash)...]
    if a.isEmpty { guard let n = Int(b), n > 0 else { return nil }; return (max(0, length - n), length - 1) }
    guard let from = Int(a), from >= 0, from < length else { return nil }
    if b.isEmpty { return (from, length - 1) }
    guard let to = Int(b), to >= from else { return nil }
    return (from, min(to, length - 1))
  }

  /// 글로 된 파일에는 글자 묶음(utf-8)을 함께 알린다
  static func type(_ name: String) -> String {
    let m = mime(name)
    return m.hasPrefix("text/") || m == "application/json" || m == "image/svg+xml" ? m + "; charset=utf-8" : m
  }

  static func mime(_ name: String) -> String {
    let file = name.split(separator: "/").last.map { String($0) } ?? ""
    var e = ""
    if let d = file.lastIndex(of: ".") { e = file[file.index(after: d)...].lowercased() }
    switch e {
    case "", "html": return "text/html"                  // 폴더 주소는 그 안의 index.html 이다
    case "js", "mjs": return "text/javascript"           // 이 이름이 아니면 모듈이 열리지 않는다
    case "css": return "text/css"
    case "json": return "application/json"
    case "txt", "csv", "md": return "text/plain"
    case "svg": return "image/svg+xml"
    case "png": return "image/png"
    case "jpg", "jpeg": return "image/jpeg"
    case "webp": return "image/webp"
    case "gif": return "image/gif"
    case "ico": return "image/x-icon"
    case "mp3": return "audio/mpeg"
    case "ogg": return "audio/ogg"
    case "wav": return "audio/wav"
    case "mp4": return "video/mp4"
    case "woff2": return "font/woff2"
    case "woff": return "font/woff"
    case "wasm": return "application/wasm"
    default: return "application/octet-stream"
    }
  }
}
