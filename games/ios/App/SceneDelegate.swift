import UIKit

/// 창 하나를 만들고, 앱이 앞에 있는지 뒤에 있는지를 화면(GameViewController)에 알려 준다.
final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
  static let activity = (Bundle.main.bundleIdentifier ?? "com.orehoreh.keepers") + ".at"      // 아이폰이 뒤에 있던 앱을 닫았다가 다시 열 때, 어느 게임에 있었는지 적어 두는 이름표. 앱마다 다르다(Info.plist 의 NSUserActivityTypes 와 같아야 한다)
  var window: UIWindow?
  private var game: GameViewController? { return window?.rootViewController as? GameViewController }

  func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
    guard let s = scene as? UIWindowScene else { return }
    let vc = GameViewController()
    if let at = session.stateRestorationActivity?.userInfo?["at"] as? String { vc.restore(at) }
    let w = TouchWindow(windowScene: s)
    w.backgroundColor = GameViewController.night
    w.onTouch = { [weak vc] in vc?.touched() }
    w.rootViewController = vc
    window = w
    w.makeKeyAndVisible()
  }

  // 아이폰이 뒤에 있던 앱을 닫으면(메모리가 모자랄 때) 다음에 열 때 같은 게임의 첫 화면으로 간다. 손으로 밀어 닫으면 대문부터다(게임 하나만 담은 앱은 언제나 그 게임의 첫 화면이다)
  func stateRestorationActivity(for scene: UIScene) -> NSUserActivity? {
    guard let vc = game else { return nil }
    let a = NSUserActivity(activityType: SceneDelegate.activity)
    a.userInfo = ["at": vc.resume]
    return a
  }

  func sceneDidBecomeActive(_ scene: UIScene) { game?.front(true) }
  func sceneWillResignActive(_ scene: UIScene) { game?.front(false) }
  func sceneDidEnterBackground(_ scene: UIScene) { Log.say("뒤로 감") }
  func sceneWillEnterForeground(_ scene: UIScene) { Log.say("앞으로 옴") }
}

/// 손이 닿을 때마다 알려 주는 창. 10분 동안 손대지 않으면 화면이 꺼질 수 있게 하려고 센다
final class TouchWindow: UIWindow {
  var onTouch: (() -> Void)?
  override func sendEvent(_ event: UIEvent) {
    if event.type == .touches, let all = event.allTouches, all.contains(where: { $0.phase == .began }) { onTouch?() }
    super.sendEvent(event)
  }
}
