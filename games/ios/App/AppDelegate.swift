import UIKit
import os

/// 「지켜낸 사람들」 아이폰 앱. 대문과 세 게임, 또는 게임 하나(build.mjs --only)가 앱 안에 모두 들어 있어, 설치한 뒤에는 더 받는 것이 없다.
/// 안드로이드 시험 앱(android/)과 같은 일을 한다. 하는 일은 GameViewController.swift 의 머리말에 적었다.
@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
  func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
    Log.say("앱 켜짐 " + Phone.version() + " · iOS " + UIDevice.current.systemVersion + " · " + Phone.machine())
    return true
  }

  // 창을 어떻게 만들지는 설명서(Info.plist 의 UIApplicationSceneManifest)에만 적는다. 거기에는 전화기나 아이패드 화면의 창만 있다.
  // 텔레비전이나 모니터를 이었을 때 아이폰이 그 화면의 창도 만들겠느냐고 묻는데, 여기서 답하면 게임이 두 벌 돈다. 답하지 않으면 아이폰이 앱의 화면을 그대로 비춰 준다
}

/// 앱이 스스로 남기는 기록. 전화기 안의 기록(os_log)과 표준 오류에 적는다. 밖으로 보내는 것은 없다.
/// GitHub 의 시험기에서는 이 줄들을 읽어 로그에 찍는다(ios/ci/smoke.sh).
enum Log {
  private static let log = OSLog(subsystem: "com.orehoreh.keepers", category: "app")
  static func say(_ line: String) {
    os_log("%{public}@", log: log, type: .default, line)
    fputs("[oreh] " + line + "\n", stderr)
  }
  /// 지금 몇 시 몇 분 몇 초인지. 과정이 죽은 때를 적어 두면, 시험할 때 맥이 멈춰 있던 탓인지 견줄 수 있다(ios/ci/read.py 의 lost)
  static func clock() -> String {
    let f = DateFormatter()
    f.locale = Locale(identifier: "en_US_POSIX")
    f.dateFormat = "HH:mm:ss"
    return f.string(from: Date())
  }
}
