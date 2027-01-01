import LinkPresentation
import UIKit
import WebKit

/// 「지켜낸 사람들」 아이폰 시험 앱의 하나뿐인 화면. 게임은 웹 화면(WKWebView) 안에서 돌고, 이 화면은 안드로이드 앱(android/…/MainActivity.java)과 같은 일을 맡는다.
///   1. 앱 안의 파일을 꺼내 주기(Shelf). 인터넷으로는 나가지 않는다: 바깥 주소는 규칙으로 막고, 기록의 출처 같은 바깥 링크만 사파리로 넘긴다
///   2. 뜨거워지지 않게: 뒤로 간 앱은 아이폰이 멈춰 세운다(뒤에서 도는 일을 하나도 신청하지 않는다). 10분 동안 손대지 않으면 화면이 꺼지게 두고, 전화기의 열 단계를 게임에 알려 덜 그리게 한다(Phone)
///   3. 꺼지지 않게: 게임을 옮길 때도 게임이 스스로 다시 열 때도 앞의 웹 화면을 통째로 버리고, 화면을 그리는 과정이 죽으면 앱은 산 채로 같은 게임을 가볍게 다시 연다
///   4. 돌려도 싸움이 이어지게: 화면 크기가 바뀌어도 웹 화면을 새로 만들지 않는다
/// 게임 하나만 담은 앱(build.mjs --only)도 이 화면을 그대로 쓴다. 대문이 들어 있지 않으면(Shelf.home) 그 게임의 첫 화면이 대문 노릇을 한다.
/// 웹 화면에 얽힌 일(파일 달라는 요청, 이동 허락, 게임이 보낸 말)은 모두 여기서 받는다.
final class GameViewController: UIViewController, WKNavigationDelegate, WKUIDelegate, WKScriptMessageHandler, WKURLSchemeHandler {
  static let root = Shelf.scheme + "://" + Shelf.host + "/"
  static let night = UIColor(red: 11 / 255, green: 13 / 255, blue: 15 / 255, alpha: 1)
  private static let restAfter: TimeInterval = 600                    // 10분 동안 손대지 않으면 화면이 꺼질 수 있게 한다
  private static let ear = "orehPhone"                                // 게임이 앱에 말을 보내는 길의 이름 (bridge.js)

  private let shelf = Shelf()
  private let phone = Phone()
  private let kept = Kept()                                           // 놀던 기록을 앱 쪽에도 한 벌 더
  private var web: WKWebView?
  private lazy var at: String = self.home
  private var first: String?
  private var started = false, isFront = false, stay = false, reopen = false, closed = false, turning = false
  private var shown = false, bag: String?                             // 지금 웹 화면에 쪽이 한 번이라도 열렸는가 · 앞의 웹 화면이 맡긴 보따리(leave)
  private var touchedAt = Date(), goneAt = Date.distantPast
  private var gone = 0, row = 0                                       // 화면이나 그림을 맡는 과정이 죽은 횟수, 그 가운데 1분 안에 잇따라 죽은 횟수
  private var rules: WKContentRuleList?
  private var timers: [Timer] = []
  private var toast: UIView?, note: UIControl?
  #if DEBUG
  private static let alive = NSHashTable<WKWebView>.weakObjects()     // 시험: 앞 게임의 웹 화면이 정말 버려졌는지 센다
  private static let rooms = NSHashTable<GameViewController>.weakObjects()      // 시험: 창이 닫힌 뒤 이 화면도 버려졌는지 센다
  private var tested = false, heard = 0
  #endif

  // ── 어느 게임인가
  /// 대문이 든 앱인가. 아니면 게임 하나만 담은 앱이다
  private var hub: Bool { return shelf.home == "hub" }
  /// 앱을 켜면 여는 화면: 대문, 또는 하나만 담은 그 게임의 첫 화면
  private var home: String { return GameViewController.index(shelf.home) }
  static func index(_ part: String) -> String { return root + part + "/index.html" }
  /// 주소에서 어느 쪽인지: hub, g1, g2, g3. 알 수 없으면 앱을 켤 때 여는 쪽
  private func part(_ url: String?) -> String {
    guard let url = url, url.hasPrefix(GameViewController.root) else { return shelf.home }
    let p = url.dropFirst(GameViewController.root.count)
    guard let i = p.firstIndex(of: "/") else { return shelf.home }
    return String(p[..<i])
  }
  /// 아이폰이 뒤에 있던 앱을 닫았다가 다시 열 때 돌아갈 곳: 하던 게임의 첫 화면
  var resume: String { return GameViewController.index(part(at)) }
  func restore(_ url: String) { let p = part(url); if ["g1", "g2", "g3"].contains(p) { first = GameViewController.index(p) } }
  /// 그 쪽의 바탕색: 대문은 전화기의 밝기를 따르고, 게임은 밤색이다
  private var base: UIColor { return part(at) == "hub" ? UIColor.systemBackground : GameViewController.night }

  // ── 켜기
  override func viewDidLoad() {
    super.viewDidLoad()
    view.backgroundColor = base
    shelf.missing = { [weak self] path in Log.say("없는 파일 " + path); self?.phone.error("없는 파일 " + path) }
    shelf.records = { [weak self] in self?.kept.json() ?? Data("{}".utf8) }
    let n = NotificationCenter.default
    n.addObserver(self, selector: #selector(memoryLow), name: UIApplication.didReceiveMemoryWarningNotification, object: nil)
    n.addObserver(self, selector: #selector(changed), name: ProcessInfo.thermalStateDidChangeNotification, object: nil)
    n.addObserver(self, selector: #selector(changed), name: UIDevice.batteryStateDidChangeNotification, object: nil)
    timers.append(Timer.scheduledTimer(timeInterval: 30, target: self, selector: #selector(rest), userInfo: nil, repeats: true))
    timers.append(Timer.scheduledTimer(timeInterval: 10, target: self, selector: #selector(look), userInfo: nil, repeats: true))
    if hub && traitCollection.userInterfaceIdiom == .phone { turning = true; UIDevice.current.beginGeneratingDeviceOrientationNotifications() }      // 대문으로 돌아올 때 전화기를 어떻게 들고 있는지 본다(turn)
    touched()
    Log.say("선반: 이름 \(shelf.count)개, 켜면 여는 쪽 \(shelf.home), 이름표 \(Bundle.main.bundleIdentifier ?? "?"), 홈 화면 이름 \(Phone.name())")
    Log.say("앱 쪽에 적어 둔 기록 \(kept.count)개")
    #if DEBUG
    GameViewController.rooms.add(self)
    #endif
    prepare()
  }

  /// 창이 닫힐 때(SceneDelegate) 이 화면이 쥔 것을 모두 놓는다. 되풀이하는 시계가 이 화면을 붙잡고 있어서, 시계를 멈추지 않으면 창이 닫힌 뒤에도 게임이 메모리를 쥔 채 남는다
  func close() {
    if closed { return }
    closed = true
    for t in timers { t.invalidate() }
    timers = []
    NotificationCenter.default.removeObserver(self)
    if turning { turning = false; UIDevice.current.endGeneratingDeviceOrientationNotifications() }
    phone.watch(false)
    phone.mark(front: false, part: part(at))
    UIApplication.shared.isIdleTimerDisabled = false
    drop()
  }
  #if DEBUG
  deinit { Log.say("게임 화면이 사라짐") }
  #endif

  /// 바깥 주소(http, https, ws, wss)를 모두 막는 규칙을 먼저 갖추고 나서 첫 화면을 연다. 게임 속 어떤 코드도 인터넷으로 나가지 못한다
  private func prepare() {
    let id = "oreh-no-internet-1"
    let json = "[{\"trigger\":{\"url-filter\":\"^https?://\"},\"action\":{\"type\":\"block\"}},{\"trigger\":{\"url-filter\":\"^wss?://\"},\"action\":{\"type\":\"block\"}}]"
    DispatchQueue.main.asyncAfter(deadline: .now() + 4) { [weak self] in self?.begin("막는 규칙이 늦어 먼저 엶") }
    let maybe: WKContentRuleListStore? = WKContentRuleListStore.default()
    guard let store = maybe else { begin("막는 규칙을 둘 곳이 없음"); return }
    store.lookUpContentRuleList(forIdentifier: id) { [weak self] found, _ in
      if let found = found { self?.ruled(found); return }
      store.compileContentRuleList(forIdentifier: id, encodedContentRuleList: json) { made, error in
        if let made = made { self?.ruled(made) } else { self?.begin("막는 규칙을 만들지 못함: \(String(describing: error))") }
      }
    }
  }
  private func ruled(_ list: WKContentRuleList) {
    rules = list
    if started { web?.configuration.userContentController.add(list) }      // 늦게 왔으면 지금 화면에라도 건다
    begin(nil)
  }
  private func begin(_ why: String?) {
    if started || closed { return }
    started = true
    if let why = why { Log.say(why) }
    Log.say("바깥 주소 막기 " + (rules == nil ? "꺼짐" : "켜짐"))
    #if DEBUG
    let env = ProcessInfo.processInfo.environment
    if env["OREH_PROBE"] == "1" { timers.append(Timer.scheduledTimer(timeInterval: 5, target: self, selector: #selector(probe), userInfo: nil, repeats: true)) }
    if env["OREH_BOX"] == "1" { Log.say("상자 " + GameViewController.box.path); timers.append(Timer.scheduledTimer(timeInterval: 1, target: self, selector: #selector(errand), userInfo: nil, repeats: true)) }
    if let o = env["OREH_OPEN"], !o.isEmpty { go(GameViewController.root + o); return }
    #endif
    go(first ?? home)
  }

  // ── 열고 버리기
  /// 웹 화면을 새로 만들어 그 주소로 간다. 앞의 웹 화면은 통째로 버린다(앞 게임의 그림과 소리가 남지 않는다). carry 는 앞의 웹 화면이 맡긴 보따리
  private func go(_ url: String, _ carry: String? = nil) {
    if closed { return }
    drop()
    shown = false
    bag = carry
    let before = part(at)
    at = hub || part(url) == shelf.home ? url : home                  // 게임 하나만 담은 앱에는 갈 곳이 그 게임뿐이다
    stay = false                                                      // 켜 두라던 부탁은 그 화면과 함께 끝난다. 새 화면이 다시 부탁한다
    touched()
    view.backgroundColor = base
    turn(before)
    phone.gone = gone
    phone.read()
    let c = WKWebViewConfiguration()
    c.setURLSchemeHandler(self, forURLScheme: Shelf.scheme)
    c.allowsInlineMediaPlayback = true
    c.mediaTypesRequiringUserActionForPlayback = []
    c.allowsAirPlayForMediaPlayback = false
    c.allowsPictureInPictureMediaPlayback = false
    c.dataDetectorTypes = []
    c.defaultWebpagePreferences.preferredContentMode = .mobile
    c.preferences.javaScriptCanOpenWindowsAutomatically = false
    let u = c.userContentController
    plant(u)
    u.add(self, name: GameViewController.ear)
    if let r = rules { u.add(r) }
    let v = WKWebView(frame: view.bounds, configuration: c)
    v.customUserAgent = GameViewController.agent(pad: traitCollection.userInterfaceIdiom != .phone)
    v.navigationDelegate = self
    v.uiDelegate = self
    v.isOpaque = false                                                // 첫 그림이 나오기 전에 흰 화면이 번쩍이지 않게
    v.backgroundColor = base
    v.scrollView.backgroundColor = base
    v.scrollView.contentInsetAdjustmentBehavior = .never              // 가장자리(카메라 구멍, 아래 막대)는 게임이 스스로 비운다: env(safe-area-inset-*)
    v.scrollView.bounces = false
    v.scrollView.showsVerticalScrollIndicator = false
    v.scrollView.showsHorizontalScrollIndicator = false
    v.allowsLinkPreview = false
    v.allowsBackForwardNavigationGestures = false
    #if DEBUG
    v.isInspectable = true                                            // 맥의 사파리로 들여다볼 수 있게 (시험용으로 묶은 것만)
    GameViewController.alive.add(v)
    DispatchQueue.main.asyncAfter(deadline: .now() + 4) { Log.say("살아 있는 웹 화면 \(GameViewController.alive.allObjects.count)개, 게임 화면 \(GameViewController.rooms.allObjects.count)개") }
    #endif
    web = v
    view.insertSubview(v, at: 0)
    place()
    phone.mark(front: isFront, part: part(at))
    Log.say("열기 " + at)
    guard let to = URL(string: at) else { lost(at); return }
    v.load(URLRequest(url: to))
  }

  private func drop() {
    note?.removeFromSuperview()
    note = nil
    guard let v = web else { return }
    web = nil
    v.stopLoading()
    v.navigationDelegate = nil
    v.uiDelegate = nil
    let u = v.configuration.userContentController
    u.removeScriptMessageHandler(forName: GameViewController.ear)
    u.removeAllUserScripts()
    u.removeAllContentRuleLists()
    v.removeFromSuperview()
  }

  /// 게임의 어떤 스크립트보다 먼저 돌 글(bridge.js)을 지금 값과 함께 심는다
  private func plant(_ u: WKUserContentController) {
    u.removeAllUserScripts()
    #if DEBUG
    let cap = Int(ProcessInfo.processInfo.environment["OREH_FPS"] ?? "") ?? 0
    u.addUserScript(WKUserScript(source: GameViewController.counter.replacingOccurrences(of: "__CAP__", with: String(cap)), injectionTime: .atDocumentStart, forMainFrameOnly: true))
    #endif
    u.addUserScript(WKUserScript(source: phone.script(home: shelf.home), injectionTime: .atDocumentStart, forMainFrameOnly: true))
    if let b = bag { u.addUserScript(WKUserScript(source: "(function(o){try{for(var k in o)sessionStorage.setItem(k,o[k])}catch(e){}})(JSON.parse(" + Phone.quote(b) + "))", injectionTime: .atDocumentStart, forMainFrameOnly: true)) }
  }

  /// 웹 화면이 스스로를 소개하는 이름표. 아이폰은 iOS 26 부터 여기에 늘 18_7 이라고 적어서, 그대로 두면 점검표에 엉뚱한 iOS 판이 찍힌다. 실제 판을 적어 준다
  private static func agent(pad: Bool) -> String {
    let v = UIDevice.current.systemVersion.replacingOccurrences(of: ".", with: "_")
    return "Mozilla/5.0 (" + (pad ? "iPad; CPU OS " : "iPhone; CPU iPhone OS ") + v + " like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148"
  }

  /// 조금 뒤에 연다: 웹 화면이 우리를 부르고 있는 도중에 그 웹 화면을 버리지 않으려고
  private func soon(_ url: String) { DispatchQueue.main.async { [weak self] in self?.go(url) } }

  /// 게임이 스스로를 다시 열 때(여덟 판마다 쌓인 것을 비우려고, 그리고 점검을 시작하거나 마칠 때)도 같은 웹 화면에서 다시 읽지 않고 웹 화면을 새로 만든다. 다시 읽기만 해서는 비워지지 않을 때가 있다:
  /// 시험기에서 2안은 다시 읽은 첫 화면이 싸우며 쓰던 470MB 를 그대로 쥐고 있었다(갓 켰을 때는 49MB). 새로 만들면 앞의 과정이 통째로 사라진다.
  /// 떠나는 쪽에는 다시 읽을 때처럼 떠난다고 알리고(그때 저장하는 게임이 있다), 이어 갈 자리를 적어 둔 보따리(sessionStorage)를 받아 새 웹 화면에 넘긴다(plant). 2초 안에 답이 없으면 그냥 연다
  private func afresh(_ v: WKWebView, _ url: String) {
    v.evaluateJavaScript(GameViewController.farewell) { [weak self, weak v] r, _ in self?.leave(v, url, r as? String) }
    DispatchQueue.main.asyncAfter(deadline: .now() + 2) { [weak self, weak v] in self?.leave(v, url, nil) }
  }
  private func leave(_ old: WKWebView?, _ url: String, _ carry: String?) {
    DispatchQueue.main.async { [weak self, weak old] in               // soon 과 같은 까닭으로 조금 뒤에
      guard let me = self, let v = old, me.web === v else { return }  // 그 사이에 이미 새로 열었다
      Log.say("게임이 스스로 다시 엶: 웹 화면을 새로 만듦")
      me.go(url, carry)
    }
  }
  private static let farewell = "(function(){try{dispatchEvent(new PageTransitionEvent('pagehide',{persisted:false}))}catch(e){}var o={};try{for(var i=0;i<sessionStorage.length;i++){var k=sessionStorage.key(i);o[k]=sessionStorage.getItem(k)}}catch(e){}return JSON.stringify(o)})()"

  /// 화면 과정이 죽었을 때 가볍게 다시 열 주소: 그림 품질을 낮추라는 표시(q=low)를 붙인다
  static func lighter(_ url: String) -> String {
    guard var c = URLComponents(string: url) else { return url }
    var q = (c.queryItems ?? []).filter { $0.name != "q" }
    q.append(URLQueryItem(name: "q", value: "low"))
    c.queryItems = q
    c.fragment = nil
    return c.string ?? url
  }

  // ── 놓는 자리와 방향
  /// 게임은 화면을 끝까지 쓴다(가장자리는 게임이 비운다). 대문은 그런 준비가 없으므로 안전한 안쪽에만 놓는다
  private func place() {
    guard let v = web else { return }
    let f = part(at) == "hub" ? view.bounds.inset(by: view.safeAreaInsets) : room(view.bounds.size)
    if v.frame != f { v.frame = f }
  }
  /// 게임이 놓일 자리. 전화기에서는 화면 전부다. 아이패드(와 펴는 아이폰)는 들고 있는 대로 따라 도는 큰 화면이라, 게임이 그릴 줄 아는 꼴까지만 준다:
  ///   1안과 3안(가로 게임)은 높이를 너비의 1.25배까지. 더 길쭉하면 게임이 '세워 든 전화기'로 알고 90도 눕혀 그리는데(shared/orient.js), 화면이 따라 도는 아이패드에서는 어떻게 들어도 옆으로 누운 게임이 된다
  ///   2안(세로 게임)은 너비를 높이의 1.4배까지. 더 넓으면 게임이 가운데 절반만 쓴다
  /// 남는 가장자리(세워 든 아이패드의 위아래, 눕혀 든 아이패드의 양옆)는 밤색으로 비운다
  private func room(_ all: CGSize) -> CGRect {
    var s = all
    if traitCollection.userInterfaceIdiom != .phone || min(all.width, all.height) >= 600 {
      if part(at) == "g2" { s.width = min(all.width, (all.height * 1.4).rounded(.down)) } else { s.height = min(all.height, (all.width * 1.25).rounded(.down)) }
    }
    return CGRect(x: ((all.width - s.width) / 2).rounded(), y: ((all.height - s.height) / 2).rounded(), width: s.width, height: s.height)
  }
  override func viewDidLayoutSubviews() { super.viewDidLayoutSubviews(); place() }
  override func viewSafeAreaInsetsDidChange() { super.viewSafeAreaInsetsDidChange(); place() }

  /// 대문의 가장자리는 대문의 바탕색으로 칠한다(밝은 때는 흰색, 어두운 때는 검정). 게임은 밤색이다
  private func tint() {
    var c = base
    if part(at) == "hub" {
      let page: UIColor? = web?.underPageBackgroundColor
      if let page = page, page.cgColor.alpha > 0.99 { c = page }
    }
    if view.backgroundColor != c { view.backgroundColor = c }
  }

  /// 전화기에서 대문은 돌리는 대로, 2안은 세로, 1안과 3안은 가로. 아이패드는 어느 방향이든 바로 선다. 게임이 놓일 자리는 room 이 정한다
  override var supportedInterfaceOrientations: UIInterfaceOrientationMask {
    if traitCollection.userInterfaceIdiom != .phone { return .all }
    switch part(at) {
    case "hub": return .allButUpsideDown
    case "g2": return .portrait
    default: return .landscape
    }
  }
  override var prefersStatusBarHidden: Bool { return true }
  /// 게임에서는 엄지로 가장자리에서 끌 때 한 번은 게임이 받는다(홈으로 나가려면 두 번 민다)
  override var preferredScreenEdgesDeferringSystemGestures: UIRectEdge { return part(at) == "hub" ? [] : .all }

  /// 그 쪽의 방향으로 화면을 돌린다. before 는 바로 앞에 있던 쪽
  private func turn(_ before: String) {
    setNeedsUpdateOfSupportedInterfaceOrientations()
    setNeedsUpdateOfScreenEdgesDeferringSystemGestures()
    guard traitCollection.userInterfaceIdiom == .phone, let scene = view.window?.windowScene else { return }
    let way = part(at) == "hub" && before != "hub" ? held() : supportedInterfaceOrientations
    scene.requestGeometryUpdate(UIWindowScene.GeometryPreferences.iOS(interfaceOrientations: way)) { error in Log.say("화면을 돌리지 못함: " + error.localizedDescription) }
  }
  /// 게임에서 대문으로 돌아올 때는 전화기를 든 대로 세운다. 그냥 두면 가로 게임에서 나온 대문이 가로로 누운 채 남는다. 눕혀 놓았으면 보던 대로, 알 수 없으면 세로
  private func held() -> UIInterfaceOrientationMask {
    switch UIDevice.current.orientation {
    case .landscapeLeft: return .landscapeRight                       // 기기의 왼쪽과 화면의 왼쪽은 서로 반대로 부른다
    case .landscapeRight: return .landscapeLeft
    case .faceUp, .faceDown: return supportedInterfaceOrientations
    default: return .portrait
    }
  }

  // ── 웹 화면이 파일을 달라고 할 때 (WKURLSchemeHandler)
  func webView(_ webView: WKWebView, start urlSchemeTask: WKURLSchemeTask) { shelf.start(urlSchemeTask) }
  func webView(_ webView: WKWebView, stop urlSchemeTask: WKURLSchemeTask) { shelf.stop(urlSchemeTask) }

  // ── 어디로 가도 되는가 (WKNavigationDelegate)
  func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction) async -> WKNavigationActionPolicy {
    guard webView === web, let url = navigationAction.request.url else { return .cancel }
    let whole = navigationAction.targetFrame?.isMainFrame ?? true     // 새 창을 열려는 것도 큰 화면의 일로 본다(새 창은 만들지 않는다)
    let scheme = (url.scheme ?? "").lowercased()
    if scheme == Shelf.scheme {
      if url.host != Shelf.host { return .cancel }
      if !whole { return .allow }
      let to = url.absoluteString, other = part(to) != part(at)
      if other && !hub { Log.say("담기지 않은 쪽으로 가는 링크: 그대로 있음 " + url.path); return .cancel }      // 게임 하나만 담은 앱
      if other || navigationAction.targetFrame == nil { soon(to); return .cancel }      // 다른 게임으로 갈 때는 웹 화면을 새로 연다
      if shown && part(at) != "hub" && (url.fragment == nil || navigationAction.navigationType == .reload) { afresh(webView, to); return .cancel }      // 게임이 스스로를 다시 열 때도. 같은 쪽 안에서 자리만 옮기는 것(#)은 그대로 둔다
      phone.gone = gone
      phone.read()
      plant(webView.configuration.userContentController)             // 새 웹 화면이 처음 읽을 때, 그리고 대문이 다시 읽을 때: 다리에 지금 값을 다시 심는다
      return .allow
    }
    if !whole { return scheme == "about" || scheme == "blob" || scheme == "data" ? .allow : .cancel }
    if scheme == "https" || scheme == "http" { outside(url) }         // 기록의 출처 같은 바깥 주소는 사파리에서
    return .cancel
  }

  func webView(_ webView: WKWebView, decidePolicyFor navigationResponse: WKNavigationResponse) async -> WKNavigationResponsePolicy {
    guard webView === web, navigationResponse.isForMainFrame, let r = navigationResponse.response as? HTTPURLResponse, r.statusCode >= 400 else { return .allow }
    lost(r.url?.absoluteString ?? "?")
    return .cancel
  }

  func webView(_ webView: WKWebView, didCommit navigation: WKNavigation!) {
    guard webView === web, let u = webView.url?.absoluteString, u.hasPrefix(GameViewController.root) else { return }
    at = u
    shown = true
    bag = nil                                                         // 게임이 받았다(문서가 만들어질 때 심어졌다)
    push()
  }

  func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
    guard webView === web else { return }
    Log.say("다 열림 " + (webView.url?.absoluteString ?? "?"))
    push()
    tint()
    #if DEBUG
    if !tested { tested = true; netTest() }
    #endif
  }

  func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) { failed(webView, error) }
  func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) { failed(webView, error) }
  private func failed(_ webView: WKWebView, _ error: Error) {
    guard webView === web else { return }
    let e = error as NSError
    if e.domain == NSURLErrorDomain && e.code == NSURLErrorCancelled { return }
    if e.domain == "WebKitErrorDomain" && e.code == 102 { return }    // 우리가 막은 이동(다른 게임으로, 바깥으로)
    Log.say("열지 못함 \(e.domain) \(e.code) " + e.localizedDescription)
    phone.error("열지 못함 " + e.localizedDescription)
  }

  /// 화면을 그리는 과정이 죽었을 때(메모리 부족이 가장 흔하다): 앱은 꺼지지 않고, 같은 게임을 그림 품질을 낮춰 다시 연다. 1분 안에 또 죽으면 대문으로 간다.
  /// 대문이 없는 앱은 그 게임의 첫 화면을 가볍게 열고, 거기서 또 죽으면 저절로 다시 열지 않고 누르기를 기다린다: 죽고 열기를 되풀이하면 전화기만 뜨거워진다.
  /// 뒤에 가 있는 동안이면 아이폰이 자리를 비운 것이다: 앞으로 올 때 품질을 낮추지 않고 조용히 다시 연다
  func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
    guard webView === web else { return }
    died("화면 과정이 닫힘", behind: !isFront)
  }

  /// 캔버스의 그림을 맡는 과정만 따로 죽었을 때도(bridge.js 가 알아차려 알린다) 똑같이 한다. 웹 화면은 살아 있지만 게임이 담아 둔 그림이 모두 비어서, 그대로 두면 병사가 보이지 않거나 전투가 열리지 않는다
  private func blank(_ webView: WKWebView, _ back: Bool) {
    guard webView === web else { return }
    died("그림 과정이 닫힘", behind: back || !isFront)
  }

  private func died(_ what: String, behind: Bool) {
    drop()
    if behind {
      Log.say("뒤에 있는 동안 " + what + " " + Log.clock())
      if isFront { Log.say("조용히 다시 엶"); go(resume) } else { reopen = true }
      return
    }
    gone += 1
    let now = Date(), again = now.timeIntervalSince(goneAt) < 60, game = part(at) != "hub", low = GameViewController.lighter(home)
    goneAt = now
    row = again ? row + 1 : 1
    phone.error(what)
    Log.say(what + " (\(gone)번째" + (again ? ", 1분 안에 또" : "") + ") " + Log.clock())
    if !hub && row > 2 {
      at = home
      sorry("게임이 자꾸 멈춥니다.\n다른 앱을 닫거나 전화기를 잠시 식힌 뒤 화면을 눌러 주세요. 다시 엽니다.\n지난 싸움까지의 기록은 그대로입니다.") { [weak self] in self?.go(low) }
      return
    }
    go(game && !again ? GameViewController.lighter(resume) : hub ? home : low)      // 그 게임의 첫 화면(resume)을 연다. 주소에 붙어 있던 '점검 시작'까지 다시 열면, 하던 점검은 제 표를 띄우지만(shared/check.js) 막 끝난 점검은 30분짜리를 저절로 새로 시작한다
    say(again ? "게임이 두 번 멈춰 처음 화면으로 왔습니다." : game ? "게임이 멈춰서 그림을 조금 가볍게 하고 다시 열었습니다. 지난 싸움까지의 기록은 그대로입니다." : "화면을 다시 열었습니다.")
  }

  // ── 새 창은 만들지 않는다 (WKUIDelegate)
  func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? { return nil }

  private func outside(_ url: URL) {
    Log.say("바깥 링크를 사파리로 넘김 " + (url.host ?? "?"))
    UIApplication.shared.open(url, options: [:]) { [weak self] ok in if !ok { self?.say("이 링크를 열 앱이 없습니다.") } }
  }

  private func lost(_ url: String) {
    Log.say("없는 화면 " + url)
    phone.error("없는 화면 " + url)
    DispatchQueue.main.async { [weak self] in
      guard let s = self else { return }
      if s.part(url) == "hub" || url.hasPrefix(s.home) { s.sorry("앱 안의 파일을 찾지 못했습니다.\n앱을 지우고 다시 설치해 주세요.", nil) } else { s.go(s.home); s.say("그 화면을 찾지 못해 처음 화면으로 왔습니다.") }
    }
  }

  // ── 게임이 앱에 보낸 말 (WKScriptMessageHandler): bridge.js 의 window.OrehPhone 과 navigator.vibrate, 오류 알림
  func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
    guard message.name == GameViewController.ear, message.webView === web, message.frameInfo.isMainFrame, message.frameInfo.request.url?.scheme == Shelf.scheme,
          let m = message.body as? [String: Any], let t = m["t"] as? String else { return }
    switch t {
    case "awake": let on = (m["v"] as? Bool) ?? false; awake(on); hear("화면 켜 두기 " + (on ? "켬" : "끔"))
    case "checking": phone.checking = (m["v"] as? Bool) ?? false; phone.mark(front: isFront, part: part(at)); look()      // 점검을 시작한 때도 적어 둔다: 점검표는 '쓰는 중에 꺼짐'을 점검이 시작된 뒤의 일일 때만 싣는다(shared/check.js)
    case "share": if let s = m["v"] as? String { share(s) }
    case "home": if hub { soon(home) }
    case "buzz": if let s = m["v"] as? String { phone.buzz(s); hear("진동 " + s) }
    case "keep": if let p = m["v"] as? [String], p.count == 2 { kept.keep(p[0], p[1]) }
    case "drop": if let k = m["v"] as? String { kept.drop(k) }
    case "error": if let s = m["v"] as? String { phone.error(s); Log.say("화면 오류: " + s) }
    case "blank": if let v = message.webView { let back = (m["v"] as? Bool) ?? false; DispatchQueue.main.async { [weak self] in self?.blank(v, back) } }      // 부르고 있는 웹 화면을 그 자리에서 버리지 않으려고 조금 뒤에
    #if DEBUG
    case "warn": if let s = m["v"] as? String { Log.say("화면 경고: " + s) }
    #endif
    default: break
    }
  }

  /// 시험: 게임의 부탁이 앱까지 왔는지 적는다. 시험기에는 진동 장치가 없어 울림은 볼 수 없지만, 어떤 무늬가 왔는지는 볼 수 있다
  private func hear(_ what: String) {
    #if DEBUG
    heard += 1
    if heard <= 60 { Log.say("앱이 받음: " + String(what.prefix(120))) }
    #endif
  }

  /// 전화기의 지금 사정을 게임에 밀어 넣는다. 게임은 window.OrehPhone.status() 로 바로 읽는다
  private func push() {
    guard let v = web else { return }
    v.evaluateJavaScript("window.__orehPhoneState&&window.__orehPhoneState(" + Phone.quote(phone.now) + ")", completionHandler: nil)
  }

  /// 10초마다, 그리고 열 단계나 배터리가 바뀔 때: 다시 재어 게임에 알린다. 앞에 있을 때만 한다
  @objc private func look() {
    guard isFront, started else { return }
    phone.gone = gone
    phone.read()
    push()
    tint()
  }
  @objc private func changed() { DispatchQueue.main.async { [weak self] in self?.look() } }      // 열 단계 알림은 다른 실에서 올 수 있다
  @objc private func memoryLow() { Log.say("아이폰이 메모리가 모자란다고 알림"); phone.low(); look() }

  // ── 앞과 뒤: 뒤로 가면 아이폰이 그림도 셈도 소리도 멈춰 세운다. 앞에 있는지는 파일에도 적어 둔다(쓰는 중에 꺼졌는지 다음에 알 수 있게)
  func front(_ on: Bool) {
    isFront = on
    phone.watch(on)
    phone.mark(front: on, part: part(at))
    Log.say(on ? "앞에 있음" : "앞에서 물러남")
    cover(!on)
    guard on else { return }
    touched()
    if reopen && started { reopen = false; Log.say("조용히 다시 엶"); go(resume) } else { look() }
  }

  /// 알림 센터, 제어 센터, 전화 화면이 위를 덮으면 아이폰은 앱에만 알리고 웹 화면은 그대로 돌린다. 가려진 채로 싸움이 이어지지 않게 게임에도 알린다(App/bridge.js 의 ⑥). 발열 점검은 멈추지 않는다
  private func cover(_ on: Bool) {
    if on && stay { return }
    web?.evaluateJavaScript("window.__orehCover?window.__orehCover(\(on)):null") { r, _ in if on, (r as? Bool) == true { Log.say("덮인 동안 게임을 세움") } }
  }

  // ── 화면 켜 두기: 노는 동안은 켜 두고, 10분 동안 손대지 않으면 전화기 설정대로 꺼지게 둔다. 점검하는 동안은 끝까지 켜 둔다
  func touched() {
    touchedAt = Date()
    if !UIApplication.shared.isIdleTimerDisabled { UIApplication.shared.isIdleTimerDisabled = true }
  }
  @objc private func rest() {
    if !stay && UIApplication.shared.isIdleTimerDisabled && Date().timeIntervalSince(touchedAt) > GameViewController.restAfter { UIApplication.shared.isIdleTimerDisabled = false; Log.say("10분 동안 손대지 않음: 화면이 꺼질 수 있게 둠") }
  }
  private func awake(_ on: Bool) { stay = on; touched() }

  // ── 알림 글과 보내기 창
  /// 점검 결과를 문자나 메신저로 보내는 창
  private func share(_ text: String) {
    if presentedViewController != nil { return }
    let a = UIActivityViewController(activityItems: [Letter(text, "「\(Phone.name())」 점검 결과")], applicationActivities: nil)
    if let p = a.popoverPresentationController { p.sourceView = view; p.sourceRect = CGRect(x: view.bounds.midX, y: view.bounds.midY, width: 1, height: 1); p.permittedArrowDirections = [] }
    present(a, animated: true)
  }

  /// 화면 아래에 잠깐 뜨는 한 줄
  private func say(_ text: String) {
    toast?.removeFromSuperview()
    let box = UIView(), l = UILabel()
    box.backgroundColor = UIColor(white: 0.13, alpha: 0.95); box.layer.cornerRadius = 14; box.isUserInteractionEnabled = false; box.translatesAutoresizingMaskIntoConstraints = false
    l.text = text; l.textColor = UIColor(red: 0.96, green: 0.94, blue: 0.89, alpha: 1); l.font = UIFont.systemFont(ofSize: 15, weight: .semibold); l.numberOfLines = 0; l.textAlignment = .center; l.translatesAutoresizingMaskIntoConstraints = false
    box.addSubview(l)
    view.addSubview(box)
    NSLayoutConstraint.activate([
      l.topAnchor.constraint(equalTo: box.topAnchor, constant: 12), l.bottomAnchor.constraint(equalTo: box.bottomAnchor, constant: -12),
      l.leadingAnchor.constraint(equalTo: box.leadingAnchor, constant: 18), l.trailingAnchor.constraint(equalTo: box.trailingAnchor, constant: -18),
      box.centerXAnchor.constraint(equalTo: view.centerXAnchor), box.bottomAnchor.constraint(equalTo: view.safeAreaLayoutGuide.bottomAnchor, constant: -28),
      box.widthAnchor.constraint(lessThanOrEqualTo: view.safeAreaLayoutGuide.widthAnchor, constant: -32),
    ])
    toast = box
    DispatchQueue.main.asyncAfter(deadline: .now() + 3.5) { [weak box] in
      guard let b = box else { return }
      UIView.animate(withDuration: 0.3, animations: { b.alpha = 0 }, completion: { _ in b.removeFromSuperview() })
    }
  }

  /// 게임 대신 보여 주는 글. 누르면 할 일(tap)이 있으면 화면 어디를 눌러도 된다. 다른 화면을 열면 사라진다(drop)
  private func sorry(_ why: String, _ tap: (() -> Void)?) {
    drop()
    view.backgroundColor = base
    let c = UIControl(frame: view.bounds), l = UILabel()
    c.autoresizingMask = [.flexibleWidth, .flexibleHeight]; c.isAccessibilityElement = true; c.accessibilityLabel = why; c.accessibilityTraits = tap == nil ? .staticText : .button
    l.text = why; l.textColor = part(at) == "hub" ? UIColor.label : UIColor(red: 0.96, green: 0.94, blue: 0.89, alpha: 1); l.font = UIFont.systemFont(ofSize: 17); l.numberOfLines = 0; l.textAlignment = .center; l.translatesAutoresizingMaskIntoConstraints = false
    c.addSubview(l)
    if let tap = tap { c.addAction(UIAction { _ in Log.say("안내 글을 누름"); tap() }, for: .touchUpInside) }
    view.addSubview(c)
    NSLayoutConstraint.activate([l.centerYAnchor.constraint(equalTo: c.centerYAnchor), l.leadingAnchor.constraint(equalTo: c.safeAreaLayoutGuide.leadingAnchor, constant: 32), l.trailingAnchor.constraint(equalTo: c.safeAreaLayoutGuide.trailingAnchor, constant: -32)])
    note = c
    Log.say("안내 글: " + why.replacingOccurrences(of: "\n", with: " "))
  }

  // ── 시험할 때만 (GitHub 의 시험기에서 켜 볼 때 쓴다. 출시용으로 묶을 때는 들어가지 않는다)
  #if DEBUG
  /// 그린 장수(raf 는 아이폰이 '지금 그려라' 하고 부른 횟수, drawn 은 게임이 실제로 그린 장수)와 경고를 세는 글. 게임의 스크립트보다 먼저 돈다.
  /// OREH_FPS 를 주면 1초에 그 장수까지만 그리게 한다: GitHub 의 맥은 셈틀 3개뿐이라, 3D 게임이 마음껏 그리면 맥의 다른 일이 모두 멈춘다(3안의 제목 화면만으로 8분 동안 아무 명령도 돌지 못했다)
  private static let counter = #"""
  (function(){
    var N=window.__orehN={raf:0,drawn:0,warn:0},r=window.requestAnimationFrame.bind(window),c=window.cancelAnimationFrame.bind(window),w=console.warn,H=window.webkit&&window.webkit.messageHandlers&&window.webkit.messageHandlers.orehPhone;
    var CAP=__CAP__,now=-1,last=-1e9,late={};
    window.requestAnimationFrame=function(f){
      var id=r(go);
      function go(t){if(CAP&&t!==now&&t-last<1000/CAP-3){late[id]=r(go);return}delete late[id];if(t!==now)last=now=t;N.raf++;return f(t)}
      return id;
    };
    window.cancelAnimationFrame=function(i){c(i);if(late[i]){c(late[i]);delete late[i]}};
    setInterval(function(){var p=window.__pace;if(p&&!document.hidden)N.drawn+=p.fps||0},1000);
    var words=function(a){try{if(a instanceof Error)return a.name+': '+a.message;if(typeof a==='object'&&a)return JSON.stringify(a)}catch(e){}return String(a)};
    console.warn=function(){try{if(N.warn++<40&&H)H.postMessage({t:'warn',v:Array.prototype.map.call(arguments,words).join(' ').slice(0,300)})}catch(e){}return w.apply(console,arguments)};
  })()
  """#

  /// 이 웹 화면을 그리는 과정의 번호. 시험에서 바로 그 과정만 죽여 보고, 게임을 옮긴 뒤 앞의 것이 정말 사라졌는지 보려고 읽는다(출시용에는 없다)
  private static func processes(_ v: WKWebView) -> [Int] {
    return ["_webProcessIdentifier", "_gpuProcessIdentifier"].map { v.responds(to: NSSelectorFromString($0)) ? (v.value(forKey: $0) as? Int ?? 0) : 0 }
  }

  /// 앱, 웹 화면, 그림 과정이 지금 쥔 메모리(MB). 오래 놀아도 쌓이지 않는지 5초마다 본다. 맥의 시험기에서만 잴 수 있다(실제 아이폰은 남의 과정을 들여다보지 못하게 한다)
  private static func weigh(_ pids: [Int]) -> String {
    typealias Ask = @convention(c) (Int32, Int32, UnsafeMutableRawPointer) -> Int32
    guard let f = dlsym(UnsafeMutableRawPointer(bitPattern: -2), "proc_pid_rusage") else { return "" }
    let ask = unsafeBitCast(f, to: Ask.self)
    return pids.map { pid -> String in
      var b = [UInt64](repeating: 0, count: 64)                       // rusage_info_v0: 열째 칸이 phys_footprint
      let rc = b.withUnsafeMutableBytes { ask(Int32(pid), 0, $0.baseAddress!) }
      return rc == 0 ? String(b[9] / 1_048_576) : "?"
    }.joined(separator: "/")
  }

  /// 5초마다 게임 화면의 사정을 한 줄로 적는다: 어느 주소인지, 다 열렸는지, 어느 화면인지, 몇 장을 그렸는지, 싸움이 어디까지 갔는지, 다리가 주는 값
  @objc private func probe() {
    guard let v = web else { Log.say("살핌: 웹 화면 없음"); return }
    let pids = GameViewController.processes(v), mem = GameViewController.weigh([Int(getpid())] + pids)
    let js = "var __pid='\(pids[0])/\(pids[1])',__mem='\(mem)';" + #"""
    (function(){try{
      var g=window.__game,p=window.__pace,c=Array.prototype.slice.call(document.querySelectorAll('canvas')).sort(function(a,b){return b.width*b.height-a.width*a.height})[0],oc=document.querySelector('#oc h2')||document.querySelector('#oc .pill span'),S=g&&g.state||{},st,q=null;
      var obj=function(o){return !!o&&typeof o==='object'},pick=function(o,k){var r={};if(!obj(o))return r;k.forEach(function(x){var y=o[x];if(typeof y==='number')r[x]=Math.round(y*100)/100;else if(typeof y==='string'||typeof y==='boolean'||Array.isArray(y)&&y.length<4&&!obj(y[0]))r[x]=y});return r};
      try{st=JSON.parse(window.OrehPhone.status())}catch(e){st='status '+e}
      try{q=pick(g&&g.stats?g.stats():null,['fps','drawCalls','calls','tris','sprites','alive','drawn','quality','dpr','scale','res','cpuMs','simMs','drawMs'])}catch(e){q='stats '+e}
      var f=pick(obj(S.battle)?S.battle:obj(S.field)?S.field:S,['t','timeLeft','phase','wave','enemy','ours','kills','alive','health','targets','ended','paused']);
      var d=document.createElement('div');d.style.cssText='position:fixed;visibility:hidden;top:env(safe-area-inset-top);right:env(safe-area-inset-right);bottom:env(safe-area-inset-bottom);left:env(safe-area-inset-left)';
      document.documentElement.appendChild(d);var cs=getComputedStyle(d),safe=[cs.top,cs.right,cs.bottom,cs.left].join(' ');d.remove();
      if(!window.__orehGL){try{var k=document.createElement('canvas'),gl=k.getContext('webgl2'),x=gl&&gl.getExtension('WEBGL_debug_renderer_info'),z=gl&&gl.getExtension('WEBGL_lose_context');window.__orehGL=gl?(x?gl.getParameter(x.UNMASKED_RENDERER_WEBGL):'webgl2')+' max'+gl.getParameter(gl.MAX_TEXTURE_SIZE):'none';if(z)z.loseContext()}catch(e){window.__orehGL='error '+e}}
      return JSON.stringify({href:location.href,ready:!!(g&&g.ready),screen:S.screen||null,fps:p?p.fps:null,n:window.__orehN||null,fight:f,stats:q,heat:p?p.heat:null,vis:document.visibilityState,size:innerWidth+'x'+innerHeight,dpr:devicePixelRatio,canvas:c?c.width+'x'+c.height:null,pid:__pid,mem:__mem,
        rot:(document.getElementById('stage')||{dataset:{}}).dataset.rot||null,safe:safe,gl:window.__orehGL,secure:window.isSecureContext,vibrate:typeof navigator.vibrate,keys:Object.keys(localStorage).length,oc:oc?oc.textContent:null,
        text:(document.body&&document.body.innerText||'').replace(/\s+/g,' ').slice(0,100),phone:st});
    }catch(e){return 'probe '+e}})()
    """#
    v.evaluateJavaScript(js) { r, e in Log.say("살핌 " + ((r as? String) ?? "오류 \(String(describing: e))")) }
  }

  /// 바깥 주소가 정말 막히는지(OREH_NETTEST=1): 막혔으면 blocked 가 찍힌다
  private func netTest() {
    guard ProcessInfo.processInfo.environment["OREH_NETTEST"] == "1", let v = web else { return }
    let body = "try { const r = await fetch('https://example.com/', {mode: 'no-cors', cache: 'no-store'}); return 'reached ' + r.type } catch (e) { return 'blocked ' + e }"
    v.callAsyncJavaScript(body, arguments: [:], in: nil, in: .page) { result in
      switch result {
      case .success(let x): Log.say("바깥 주소 시험: \(x)")
      case .failure(let e): Log.say("바깥 주소 시험 오류: \(e)")
      }
    }
  }

  /// 손으로 누를 수 없는 시험기에서 게임 화면에 시킬 일을 받는 상자(OREH_BOX=1). 시험(ci/smoke.sh)이 이 자리에 자바스크립트를 놓으면 1초 안에 집어, 지금 화면에서 돌리고 답을 적는다. 게임 대신 안내 글이 떠 있으면 그 글을 누른 것으로 한다. '#window' 라고만 적혀 있으면 창이 닫혔다가 다시 열린 것으로 한다. '#cover 12' 는 12초 동안 알림 센터가 덮은 것으로, '#die <자바스크립트>' 는 그것을 돌리자마자 앱을 죽이는 것으로 한다.
  /// 시간을 정해 두고 시키지 않는 까닭: 빌린 맥이 느릴 때는 화면을 찍기도 전에 다음 일로 넘어가 버린다
  private static let box = URL(fileURLWithPath: NSTemporaryDirectory()).appendingPathComponent("oreh-do.js")
  @objc private func errand() {
    guard let js = try? String(contentsOf: GameViewController.box, encoding: .utf8) else { return }
    try? FileManager.default.removeItem(at: GameViewController.box)
    if js == "#window" { Log.say("시킨 일: 창을 닫았다가 다시 열기"); (view.window?.windowScene?.delegate as? SceneDelegate)?.reconnect(); return }
    if js.hasPrefix("#cover "), let sec = Double(js.dropFirst(7)), let s = view.window?.windowScene, let d = s.delegate as? SceneDelegate {      // 시험기에서는 알림 센터를 내릴 길이 없다. 아이폰이 그때 앱에 하는 말을 그대로 한다
      Log.say("시킨 일: 덮였다가 \(sec)초 뒤에 벗겨짐"); d.sceneWillResignActive(s)
      DispatchQueue.main.asyncAfter(deadline: .now() + sec) { d.sceneDidBecomeActive(s) }
      return
    }
    if js.hasPrefix("#die ") { Log.say("시킨 일: 시키자마자 앱을 죽임"); web?.evaluateJavaScript(String(js.dropFirst(5))) { _, _ in kill(getpid(), SIGKILL) }; return }
    guard let v = web else { Log.say("시킨 일: 웹 화면 없음, 안내 글 " + (note == nil ? "없음" : "있음")); note?.sendActions(for: .touchUpInside); return }
    Log.say("시킨 일: " + String(js.prefix(90)))
    v.evaluateJavaScript(js) { r, e in Log.say("시킨 일의 답: " + (r.map { String(describing: $0) } ?? "-") + (e.map { " 오류 " + String(describing: $0) } ?? "")) }
  }
  #endif
}

/// 보내기 창에 넘기는 글. 메일로 보낼 때는 제목도 함께 준다. 창의 머리에는 앱의 그림과 제목을 보인다(주지 않으면 빈 모눈 그림이 뜬다)
final class Letter: NSObject, UIActivityItemSource {
  private let text: String, subject: String
  init(_ text: String, _ subject: String) { self.text = text; self.subject = subject; super.init() }
  func activityViewControllerPlaceholderItem(_ activityViewController: UIActivityViewController) -> Any { return text }
  func activityViewController(_ activityViewController: UIActivityViewController, itemForActivityType activityType: UIActivity.ActivityType?) -> Any? { return text }
  func activityViewController(_ activityViewController: UIActivityViewController, subjectForActivityType activityType: UIActivity.ActivityType?) -> String { return subject }
  func activityViewControllerLinkMetadata(_ activityViewController: UIActivityViewController) -> LPLinkMetadata? {
    let m = LPLinkMetadata()
    m.title = subject
    let icons = (Bundle.main.object(forInfoDictionaryKey: "CFBundleIcons") as? [String: Any])?["CFBundlePrimaryIcon"] as? [String: Any]      // 아이콘의 이름은 앱마다 다르다. Xcode 가 설명서에 적어 둔 것을 읽는다
    if let n = (icons?["CFBundleIconFiles"] as? [String])?.last, let icon = UIImage(named: n) { m.iconProvider = NSItemProvider(object: icon) }
    return m
  }
}
