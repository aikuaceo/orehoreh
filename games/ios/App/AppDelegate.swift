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

  func application(_ application: UIApplication, configurationForConnecting connectingSceneSession: UISceneSession, options: UIScene.ConnectionOptions) -> UISceneConfiguration {
    let c = UISceneConfiguration(name: "Default", sessionRole: connectingSceneSession.role)
    c.delegateClass = SceneDelegate.self
    return c
  }
}

/// 앱이 스스로 남기는 기록. 전화기 안의 기록(os_log)과 표준 오류에 적는다. 밖으로 보내는 것은 없다.
/// GitHub 의 시험기에서는 이 줄들을 읽어 로그에 찍는다(ios/ci/smoke.sh).
enum Log {
  private static let log = OSLog(subsystem: "com.orehoreh.keepers", category: "app")
  static func say(_ line: String) {
    os_log("%{public}@", log: log, type: .default, line)
    fputs("[oreh] " + line + "\n", stderr)
  }
}
