import Foundation

/// 놀던 기록을 앱 쪽에도 한 벌 더 적어 두는 곳 (안드로이드의 Phone.java 가 가진 kept, keep, drop 과 같은 일).
/// 아이폰의 웹 화면은 localStorage 에 적은 것을 0.5초쯤 모았다가 디스크에 적는다. 그 사이에 앱이 죽으면 방금 이긴 기록이 사라진다(시험기에서 적는 바로 그 순간에 앱을 죽이면 가끔 그랬다).
/// 그래서 게임이 적을 때마다(shared/kept.js → App/bridge.js 의 ⑦) 여기에도 곧바로 적고, 켤 때는 여기의 것으로 맞춘다.
/// 이름 하나에 파일 하나다. 적다가 죽어도 앞의 것이 남도록 새 파일에 적고 나서 이름을 바꾼다(.atomic). 부르는 곳은 모두 큰 실(main)이다.
final class Kept {
  /// 여기의 것이 온전하다는 표시. 게임이 처음 한 번 모두 옮겨 적고 나서 남긴다(shared/kept.js 의 MARK).
  /// 하나라도 읽거나 적지 못했으면 이 표시를 지운다. 그러면 다음에 켤 때 게임이 웹 화면의 것을 처음부터 다시 옮겨 적는다: 모자란 것으로 멀쩡한 기록을 덮지 않게
  private static let mark = "oreh.kept"
  private static let plain = CharacterSet(charactersIn: "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")

  private let dir: URL?
  private var all: [String: String] = [:]
  var count: Int { return all.count }

  init() {
    let f = FileManager.default
    dir = f.urls(for: .applicationSupportDirectory, in: .userDomainMask).first?.appendingPathComponent("kept", isDirectory: true)
    guard let dir = dir else { return }
    try? f.createDirectory(at: dir, withIntermediateDirectories: true)
    var whole = true
    for u in (try? f.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil)) ?? [] where u.pathExtension == "txt" {      // 적다 만 새 파일(.txt 가 아니다)은 보지 않는다
      guard let k = u.deletingPathExtension().lastPathComponent.removingPercentEncoding, let d = try? Data(contentsOf: u), let v = String(data: d, encoding: .utf8) else { whole = false; continue }
      all[k] = v
    }
    if !whole { Log.say("앱 쪽의 기록 가운데 읽지 못한 것이 있음: 웹 화면의 것으로 다시 옮겨 적음"); all[Kept.mark] = nil }
  }

  /// 게임이 켜질 때 묻는 것: 적어 둔 것 모두(이름 → 글)
  func json() -> Data { return (try? JSONSerialization.data(withJSONObject: all)) ?? Data("{}".utf8) }

  func keep(_ k: String, _ v: String) {
    if all[k] == v { return }
    all[k] = v
    guard let u = file(k) else { return }
    do { try Data(v.utf8).write(to: u, options: .atomic) } catch {
      Log.say("앱 쪽에 기록을 적지 못함 \(k): \(error.localizedDescription)")
      drop(Kept.mark)
    }
  }

  func drop(_ k: String) {
    all[k] = nil
    if let u = file(k) { try? FileManager.default.removeItem(at: u) }
  }

  private func file(_ k: String) -> URL? {
    guard let n = k.addingPercentEncoding(withAllowedCharacters: Kept.plain), !n.isEmpty, n.utf8.count <= 200 else { return nil }
    return dir?.appendingPathComponent(n + ".txt", isDirectory: false)
  }
}
