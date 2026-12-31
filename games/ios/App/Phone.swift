import UIKit
import CoreHaptics

/// 전화기의 사정(열 단계, 배터리, 남은 메모리)을 게임에 알려 주는 다리의 앱 쪽 (안드로이드의 Phone.java 와 같은 일).
/// 게임 쪽에서는 window.OrehPhone 이다(App/bridge.js). 게임의 shared/pace.js 가 5초마다 status() 를 읽어 뜨거워지면 그리는 양을 줄이고,
/// shared/check.js 가 '내 전화기로 점검하기'의 표를 만든다. 재는 일은 10초에 한 번만 하고, 밖으로 보내는 것은 없다.
///
/// 안드로이드와 다른 점(아이폰이 알려 주지 않는 것은 지어내지 않고 뺀다):
///   temp, room  아이폰은 온도(도)를 앱에 알려 주지 않는다. 대신 열 단계(thermal 0~3)를 준다. pace.js 는 thermal 만으로도 낮춘다
///   pss, gfx    게임이 쓰는 메모리는 웹 화면의 다른 과정에 있어 앱이 잴 수 없다. 적지 않는다
///   avail       전화기 전체가 아니라 '이 앱이 더 쓸 수 있는 양'(MB)이다. 아이폰이 주는 것이 그것뿐이다
///   exit        아이폰은 지난번에 왜 닫혔는지 알려 주지 않는다. '쓰는 중에 꺼졌다'는 것만 스스로 적어 두었다가 알린다
final class Phone {
  /// 게임에 줄 지금 값(JSON 글)
  private(set) var now = "{}"
  /// 화면을 그리는 과정이 앞에서 죽은 횟수
  var gone = 0
  /// 점검하는 중인가
  var checking = false

  private var errors = 0, notes: [String] = []
  private var lowUntil = Date.distantPast
  private var last: [String: Any]?
  private let model = Phone.machine(), system = UIDevice.current.systemVersion, app = Phone.version()
  private let total = Int(ProcessInfo.processInfo.physicalMemory / 1_048_576)
  private let buzzer = Buzzer()
  private let lastFile = FileManager.default.urls(for: .cachesDirectory, in: .userDomainMask).first?.appendingPathComponent("oreh-last.json")
  private var source: String?

  init() {
    last = before()
    if let x = last { Log.say("지난번에 쓰는 중에 꺼졌음: \(x)") }
    read()
  }

  // ── 재기
  /// 앞에 있는 동안만 배터리를 지켜본다
  func watch(_ on: Bool) { UIDevice.current.isBatteryMonitoringEnabled = on; if on { read() } }

  @discardableResult func read() -> String {
    var o: [String: Any] = [:]
    let d = UIDevice.current
    if d.isBatteryMonitoringEnabled {
      let l = d.batteryLevel
      if l >= 0 { o["level"] = Int((l * 100).rounded()) }
      switch d.batteryState {
      case .charging, .full: o["plug"] = true
      case .unplugged: o["plug"] = false
      default: break
      }
    }
    o["thermal"] = Phone.thermal()
    let m = Phone.memory()
    if m.left > 0 { o["avail"] = m.left }
    o["total"] = total
    o["low"] = lowUntil > Date()
    o["model"] = model; o["os"] = system; o["web"] = system; o["app"] = app
    o["gone"] = gone; o["err"] = errors
    if !notes.isEmpty { o["errs"] = notes }
    if let x = last { o["exit"] = x }
    if let data = try? JSONSerialization.data(withJSONObject: o), let s = String(data: data, encoding: .utf8) { now = s }
    return now
  }

  /// 열 단계: 0 보통, 1 조금 따뜻함, 2 뜨거움, 3 아주 뜨거움. pace.js 는 1부터 해상도를 낮추고 2부터 1초 30장으로 그린다
  static func thermal() -> Int {
    switch ProcessInfo.processInfo.thermalState {
    case .nominal: return 0
    case .fair: return 1
    case .serious: return 2
    case .critical: return 3
    @unknown default: return 0
    }
  }

  /// 이 앱이 쓰는 메모리와 더 쓸 수 있는 메모리(MB). 웹 화면의 과정이 쓰는 것은 들어 있지 않다
  static func memory() -> (used: Int, left: Int) {
    var info = task_vm_info_data_t()
    var count = mach_msg_type_number_t(MemoryLayout<task_vm_info_data_t>.size / MemoryLayout<integer_t>.size)
    let r: kern_return_t = withUnsafeMutablePointer(to: &info) { p in
      p.withMemoryRebound(to: integer_t.self, capacity: Int(count)) { q in task_info(mach_task_self_, task_flavor_t(TASK_VM_INFO), q, &count) }
    }
    if r != KERN_SUCCESS { return (0, 0) }
    return (Int(info.phys_footprint / 1_048_576), Int(info.limit_bytes_remaining / 1_048_576))
  }

  /// 기기 이름표 (iPhone15,2 같은 것)
  static func machine() -> String {
    #if targetEnvironment(simulator)
    return (ProcessInfo.processInfo.environment["SIMULATOR_MODEL_IDENTIFIER"] ?? "?") + " (시험기)"
    #else
    var u = utsname()
    uname(&u)
    var s = ""
    for c in Mirror(reflecting: u.machine).children {
      guard let v = c.value as? Int8, v > 0 else { break }
      s.append(Character(UnicodeScalar(UInt8(v))))
    }
    return s
    #endif
  }

  /// 홈 화면에 보이는 이름 (지켜낸 사람들, 방어선 시험 …)
  static func name() -> String { return Bundle.main.object(forInfoDictionaryKey: "CFBundleDisplayName") as? String ?? "지켜낸 사람들" }

  static func version() -> String {
    let i = Bundle.main.infoDictionary ?? [:]
    return "\(i["CFBundleShortVersionString"] as? String ?? "?")(\(i["CFBundleVersion"] as? String ?? "?"))"
  }

  // ── 적어 두기
  /// 화면 안에서 난 오류. 점검 결과에 몇 개였는지와 마지막 몇 줄을 함께 적는다
  func error(_ line: String) { errors += 1; if notes.count >= 4 { notes.removeFirst() }; notes.append(String(line.prefix(180))) }

  /// 아이폰이 메모리가 모자란다고 알렸다. 두 분 동안 게임에 low 로 알린다(pace.js 가 쉬는 때에 화면을 새로 열어 비운다)
  func low() { lowUntil = Date().addingTimeInterval(120) }

  /// 앞에 있는지를 파일에 적어 둔다. 앞에 있다고 적힌 채로 다음에 켜지면, 지난번에는 쓰는 중에 꺼진 것이다
  func mark(front: Bool, part: String) {
    guard let f = lastFile else { return }
    let o: [String: Any] = ["front": front, "part": part, "t": Int(Date().timeIntervalSince1970 * 1000), "rss": Phone.memory().used]
    if let d = try? JSONSerialization.data(withJSONObject: o) { try? d.write(to: f, options: .atomic) }
  }

  private func before() -> [String: Any]? {
    guard let f = lastFile, let d = try? Data(contentsOf: f), let o = (try? JSONSerialization.jsonObject(with: d)) as? [String: Any], (o["front"] as? Bool) == true else { return nil }
    return ["why": "쓰는 중에 꺼짐", "code": 0, "status": 0, "front": true, "rss": (o["rss"] as? Int) ?? 0, "at": (o["t"] as? Int) ?? 0,
            "desc": "\((o["part"] as? String) ?? "?") 에서. 까닭은 아이폰이 알려 주지 않음"]
  }

  // ── 게임 화면에 심을 글
  /// App/bridge.js 에 지금 값과 켜면 여는 쪽(hub, g1, g2, g3)을 넣은 것. 웹 화면을 새로 만들 때마다 심는다
  func script(home: String) -> String {
    if source == nil, let u = Bundle.main.url(forResource: "bridge", withExtension: "js") { source = try? String(contentsOf: u, encoding: .utf8) }
    guard let s = source else { Log.say("bridge.js 를 읽지 못함"); return "" }
    return s.replacingOccurrences(of: "__OREH_HOME__", with: home).replacingOccurrences(of: "\"__OREH_STATE__\"", with: Phone.quote(now))
  }

  /// 글을 자바스크립트의 글 값으로 ("…")
  static func quote(_ s: String) -> String {
    if let d = try? JSONSerialization.data(withJSONObject: [s]), let t = String(data: d, encoding: .utf8), t.count >= 2 { return String(t.dropFirst().dropLast()) }
    return "\"{}\""
  }

  // ── 진동
  /// 무늬는 [[밀리초, 세기 0~255], …], 세기 0 은 쉼. 빈 무늬는 울리던 것을 멈춘다. 한 번에 6초, 64마디까지만 받는다(안드로이드와 같다)
  func buzz(_ pattern: String) { buzzer.play(pattern) }
}

/// 진동(Core Haptics). 진동 장치가 없는 기기(아이패드, 시험기)에서는 아무 일도 하지 않는다.
/// 장치는 처음 울릴 때 켜고, 쓰지 않으면 아이폰이 스스로 끈다. 일은 모두 뒤쪽 실 하나에서 한다.
final class Buzzer {
  private let can = CHHapticEngine.capabilitiesForHardware().supportsHaptics
  private let queue = DispatchQueue(label: "com.orehoreh.keepers.buzz", qos: .userInitiated)
  private var engine: CHHapticEngine?
  private var player: CHHapticPatternPlayer?

  func play(_ pattern: String) {
    guard can, let d = pattern.data(using: .utf8), let a = (try? JSONSerialization.jsonObject(with: d)) as? [Any] else { return }
    if a.isEmpty { queue.async { self.run([]) }; return }             // 빈 무늬: 울리던 것을 멈춘다
    var events: [CHHapticEvent] = [], t = 0.0, sum = 0.0
    for q in a.prefix(64) {
      guard let p = q as? [Any], p.count >= 2, let m = p[0] as? NSNumber, let k = p[1] as? NSNumber else { return }
      let ms = max(0, min(1500, m.doubleValue)), s = Float(max(0, min(255, k.doubleValue)) / 255)
      if s > 0 && ms > 0 {
        let strength = CHHapticEventParameter(parameterID: .hapticIntensity, value: s)
        if ms <= 35 { events.append(CHHapticEvent(eventType: .hapticTransient, parameters: [strength, CHHapticEventParameter(parameterID: .hapticSharpness, value: 0.6)], relativeTime: t)) }
        else { events.append(CHHapticEvent(eventType: .hapticContinuous, parameters: [strength, CHHapticEventParameter(parameterID: .hapticSharpness, value: 0.4)], relativeTime: t, duration: ms / 1000)) }
      }
      t += ms / 1000; sum += ms
    }
    if events.isEmpty || sum > 6000 { return }
    queue.async { self.run(events) }
  }

  private func run(_ events: [CHHapticEvent]) {
    try? player?.stop(atTime: CHHapticTimeImmediate)
    player = nil
    if events.isEmpty { return }
    do {
      if engine == nil {
        let e = try CHHapticEngine()
        e.playsHapticsOnly = true
        e.isAutoShutdownEnabled = true
        e.resetHandler = { [weak self] in self?.queue.async { self?.engine = nil; self?.player = nil } }      // 아이폰이 진동 장치를 다시 세웠다: 다음에 울릴 때 새로 만든다
        engine = e
      }
      guard let e = engine else { return }
      try e.start()
      let p = try e.makePlayer(with: CHHapticPattern(events: events, parameters: []))
      try p.start(atTime: CHHapticTimeImmediate)
      player = p
    } catch {
      engine = nil; player = nil
    }
  }
}
