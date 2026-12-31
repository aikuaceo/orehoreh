import UIKit

/// 창 하나를 만들고, 앱이 앞에 있는지 뒤에 있는지를 화면(GameViewController)에 알려 준다.
final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
  static let activity = (Bundle.main.bundleIdentifier ?? "com.orehoreh.keepers") + ".at"      // 아이폰이 뒤에 있던 앱을 닫았다가 다시 열 때, 어느 게임에 있었는지 적어 두는 이름표. 앱마다 다르다(Info.plist 의 NSUserActivityTypes 와 같아야 한다)
  var window: UIWindow?
  private var game: GameViewController? { return window?.rootViewController as? GameViewController }

  func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
    guard session.role == .windowApplication, let s = scene as? UIWindowScene else { return }      // 이어 놓은 텔레비전의 창에는 게임을 하나 더 만들지 않는다
    show(s, at: session.stateRestorationActivity?.userInfo?["at"] as? String)
  }

  private func show(_ scene: UIWindowScene, at: String?) {
    let vc = GameViewController()
    if let at = at { vc.restore(at) }
    let w = TouchWindow(windowScene: scene)
    w.backgroundColor = GameViewController.night
    w.onTouch = { [weak vc] in vc?.touched() }
    w.rootViewController = vc
    window = w
    w.makeKeyAndVisible()
  }

  // 창이 닫히면(앱 전환기에서 밀어 없앴거나, 뒤에 오래 있어 아이폰이 거두어 갔을 때) 그 창의 게임도 그 자리에서 버린다. 앱 과정은 남아 있을 수 있어서, 그냥 두면 다음에 창이 열릴 때 게임이 두 벌이 된다
  func sceneDidDisconnect(_ scene: UIScene) {
    guard let vc = game else { return }
    Log.say("창이 닫힘: 게임을 버림")
    vc.close()
    window?.isHidden = true
    window?.rootViewController = nil
    window = nil
  }

  #if DEBUG
  /// 시험: 창이 닫혔다가 다시 열린 것과 똑같이 한다. 시험기에서는 창만 닫을 길이 없다
  func reconnect() {
    guard let s = window?.windowScene else { return }
    sceneWillResignActive(s)
    sceneDidDisconnect(s)
    DispatchQueue.main.asyncAfter(deadline: .now() + 3) { [weak self] in
      self?.show(s, at: nil)
      if s.activationState == .foregroundActive { self?.sceneDidBecomeActive(s) }
    }
  }
  #endif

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
