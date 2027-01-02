package com.orehoreh.keepers;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.Dialog;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageInfo;
import android.content.res.AssetManager;
import android.content.res.Configuration;
import android.graphics.Bitmap;
import android.graphics.Rect;
import android.media.AudioManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.view.DisplayCutout;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.ConsoleMessage;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ServiceWorkerClient;
import android.webkit.ServiceWorkerController;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.TextView;
import android.widget.Toast;
import android.window.OnBackInvokedDispatcher;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.atomic.AtomicReference;

/**
 * 「지켜낸 사람들」 시험 앱. 대문과 세 게임이 모두 앱 안에 들어 있어, 설치한 뒤에는 더 받는 것이 없다.
 * 게임은 웹 화면(WebView) 안에서 돌고, 이 창은 네 가지를 맡는다.
 *   1. 앱 안의 파일을 꺼내 주기(Shelf)
 *   2. 뜨거워지지 않게: 화면을 1초 60번으로 부탁하고, 뒤로 간 앱은 완전히 멈추고, 오래 두면 화면이 꺼지게 한다
 *   3. 꺼지지 않게: 게임을 옮길 때마다 앞 게임의 화면을 통째로 버리고, 게임이 스스로를 다시 열 때(여덟 판마다)는 그리는 과정까지 새로 띄워 메모리를 비우고, 그 과정이 죽으면 앱은 산 채로 같은 게임을 가볍게 다시 연다
 *   4. 접고 펴도 싸움이 이어지게: 화면 크기가 바뀌어도 창을 새로 만들지 않는다
 * 게임 하나만 담은 앱(build.mjs --only)도 이 창을 그대로 쓴다. 대문이 들어 있지 않으면 그 게임의 첫 화면이 대문 노릇을 한다.
 */
public final class MainActivity extends Activity {
  static final String ROOT = "https://" + Shelf.HOST + "/";
  private static final int NIGHT = 0xFF0B0D0F; private static final long REST = 10 * 60_000L;       // 10분 동안 손대지 않으면 화면이 꺼질 수 있게 한다

  private final Handler ui = new Handler(Looper.getMainLooper());
  private FrameLayout frame; private WebView web; private Shelf shelf; private Phone phone; private Dialog ask;
  private String home, at; private boolean hub, front, awake, later, played; private long touched, goneAt; private int row; private volatile int gone; private volatile String engine = "";
  private String next, carry; private final AtomicReference<String> bag = new AtomicReference<>();      // 게임이 스스로를 다시 여는 동안: 갈 주소와 새 화면에 넘길 보따리(afresh). bag 은 새 화면의 첫 글에 심길 때까지 들고 있는 것이다

  @Override protected void onCreate(Bundle old) {
    super.onCreate(old);
    setVolumeControlStream(AudioManager.STREAM_MUSIC);
    Window w = getWindow(); WindowManager.LayoutParams a = w.getAttributes();
    a.preferredRefreshRate = 60f;                                                                 // 1초 120번 바뀌는 화면이면 60번으로: 게임은 60장만 그리므로 나머지는 열일 뿐이다
    if (Build.VERSION.SDK_INT >= 28) a.layoutInDisplayCutoutMode = Build.VERSION.SDK_INT >= 30 ? WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS : WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
    w.setAttributes(a);
    frame = new FrameLayout(this) {
      @Override public boolean dispatchTouchEvent(MotionEvent e) { if (e.getActionMasked() == MotionEvent.ACTION_DOWN) { played = true; touch(); } return super.dispatchTouchEvent(e); }
      @Override protected void onLayout(boolean changed, int l, int t, int r, int b) {
        super.onLayout(changed, l, t, r, b);
        if (Build.VERSION.SDK_INT >= 29) setSystemGestureExclusionRects(Collections.singletonList(new Rect(0, 0, r - l, b - t)));   // 엄지로 옆에서 끌 때 '뒤로 가기'가 되지 않게
      }
    };
    frame.setBackgroundColor(NIGHT);
    frame.setOnApplyWindowInsetsListener((v, in) -> {                                               // 카메라 구멍 자리는 비워 둔다. 숨겨지지 않고 남은 막대(펼친 화면의 작업 표시줄 같은)가 있으면 그 자리도 비운다: 게임의 맨 아래 단추가 가려지지 않게
      int l = 0, t = 0, r = 0, b = 0;
      if (Build.VERSION.SDK_INT >= 30) { android.graphics.Insets q = in.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout()); l = q.left; t = q.top; r = q.right; b = q.bottom; }   // 숨긴 막대는 0 으로 온다
      else if (Build.VERSION.SDK_INT >= 28) { DisplayCutout c = in.getDisplayCutout(); if (c != null) { l = c.getSafeInsetLeft(); t = c.getSafeInsetTop(); r = c.getSafeInsetRight(); b = c.getSafeInsetBottom(); } }
      v.setPadding(l, t, r, b); return Build.VERSION.SDK_INT >= 30 ? WindowInsets.CONSUMED : in.consumeSystemWindowInsets();
    });
    setContentView(frame); bars();
    if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::onBackPressed);      // 안드로이드 16에 맞춘 앱에는 onBackPressed 가 더는 불리지 않는다. 등록해 두지 않으면 싸우다 뒤로 가기를 누를 때 앱이 그냥 뒤로 간다
    final AssetManager am = getAssets(); shelf = new Shelf(n -> am.open(n, AssetManager.ACCESS_STREAMING)); hub = shelf.home.equals("hub"); home = at = ROOT + shelf.home + "/index.html"; phone = hub ? new Phone.WithHub(this) : new Phone(this);
    String before = old == null ? null : old.getString("at"); go(before == null ? home : before); touch(); ui.postDelayed(rest, 30_000);
  }

  // ── 어느 게임인가, 어떻게 드는가
  /** 주소에서 어느 쪽인지: hub, g1, g2, g3. 알 수 없으면 앱을 켤 때 여는 쪽 */
  private String part(String url) { if (url == null || !url.startsWith(ROOT)) return shelf.home; String p = url.substring(ROOT.length()); int i = p.indexOf('/'); return i < 0 ? shelf.home : p.substring(0, i); }
  /** 지금 있는 쪽의 첫 화면 */
  private String first() { return ROOT + part(at) + "/index.html"; }

  private void turn() {
    String p = part(at); boolean wide = getResources().getConfiguration().smallestScreenWidthDp >= 600 || isInMultiWindowMode();   // 펼친 안쪽 화면. 화면을 둘로 나눠 쓸 때도 방향을 묶지 않는다: 묶으면 안드로이드가 그 칸 안에서 게임을 다시 작은 네모로 줄인다
    int o = wide || p.equals("hub") ? ActivityInfo.SCREEN_ORIENTATION_USER : p.equals("g2") ? ActivityInfo.SCREEN_ORIENTATION_PORTRAIT : ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE;      // 펼친 화면에서 방향을 묶으면 안드로이드가 게임을 작은 띠로 줄여 보여 줄 수 있다. 세 게임 모두 거의 네모인 화면을 그대로 채운다
    if (getRequestedOrientation() != o) setRequestedOrientation(o);
  }

  /** 화면을 새로 열어 그 주소로 간다. 앞의 화면은 통째로 버린다(앞 게임의 그림과 소리가 남지 않는다) */
  private void go(String url) { go(url, null); }
  private void go(String url, String carry) {
    drop(); later = false; next = this.carry = null; ui.removeCallbacks(move); bag.set(carry); if (awake) { awake = false; touch(); }                                      // 점검이 켜 둔 화면은 여기서 놓는다. 점검을 이어 가는 쪽이면 게임이 다시 부탁한다
    at = hub || part(url).equals(shelf.home) ? url : home; turn(); WebView v;                // 게임 하나만 담은 앱에는 갈 곳이 그 게임뿐이다
    try { v = new WebView(this); } catch (RuntimeException e) { sorry("화면을 여는 부품을 찾지 못했습니다.\nPlay 스토어에서 ‘Android System WebView’와 ‘Chrome’을 업데이트한 뒤 다시 열어 주세요.", null); return; }
    web = v; v.setBackgroundColor(NIGHT); v.setOverScrollMode(View.OVER_SCROLL_NEVER); v.setHapticFeedbackEnabled(false); v.setOnLongClickListener(x -> true); v.setHorizontalScrollBarEnabled(false); v.setVerticalScrollBarEnabled(false);
    if (engine.isEmpty()) { PackageInfo i = WebView.getCurrentWebViewPackage(); engine = i == null ? "?" : i.versionName; }
    WebSettings s = v.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false);
    s.setUseWideViewPort(true); s.setLoadWithOverviewMode(true); s.setTextZoom(100); s.setSupportZoom(false); s.setBuiltInZoomControls(false); s.setDisplayZoomControls(false);
    s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setGeolocationEnabled(false); s.setSupportMultipleWindows(false); s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
    try { ServiceWorkerController.getInstance().setServiceWorkerClient(new ServiceWorkerClient() { @Override public WebResourceResponse shouldInterceptRequest(WebResourceRequest r) { return answer(r.getUrl()); } }); } catch (RuntimeException without) { /* 지금 게임들은 뒤쪽 일꾼을 쓰지 않으므로 없어도 된다 */ }
    v.setWebViewClient(new Inside()); v.setWebChromeClient(new Around()); v.addJavascriptInterface(phone, "OrehPhone");
    frame.addView(v, new FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT)); v.loadUrl(at); v.requestFocus();
  }
  private void drop() { WebView v = web; web = null; if (v == null) return; v.stopLoading(); v.onPause(); frame.removeView(v); v.removeJavascriptInterface("OrehPhone"); v.destroy(); }
  /** 게임이 스스로를 다시 여는 것(여덟 판마다, 그리고 점검을 시작하거나 마칠 때). 같은 화면에서 다시 읽기만 하면 그리는 과정이 쓰던 메모리를 다 내놓지 않는다(잰 값은 README). 그래서 그 과정을 닫고 새로 띄운다.
   *  떠나는 쪽에는 다시 읽을 때처럼 떠난다고 알리고(그때 저장하는 게임이 있다), 이어 갈 자리를 적어 둔 보따리를 받아 새 화면에 넘긴다(plant). 2초 안에 답이 없으면 그냥 연다 */
  private void afresh(String to) {
    WebView v = web; if (v == null) return; boolean[] left = {false};
    ValueCallback<String> leave = r -> {
      if (left[0]) return; left[0] = true; if (web != v) return;                                     // 그 사이에 이미 새로 열었다
      next = to; carry = r != null && r.startsWith("{") ? r.replace("<", "\\u003C") : null; if (end(v)) ui.postDelayed(move, 3_000); else move.run();      // 닫혔다는 알림(onRenderProcessGone)이 3초 안에 오지 않으면 기다리지 않는다
    };
    v.evaluateJavascript(FAREWELL, leave); ui.postDelayed(() -> leave.onReceiveValue(null), 2_000);
  }
  /** 그리는 과정을 닫는다. 안드로이드 9까지는 그럴 방법이 없어 화면만 새로 만든다 */
  private static boolean end(WebView v) { if (Build.VERSION.SDK_INT < 29) return false; android.webkit.WebViewRenderProcess p = v.getWebViewRenderProcess(); return p != null && p.terminate(); }
  private final Runnable move = () -> { if (next == null) return; if (front) go(next, carry); else { drop(); later = true; } };      // 그 사이에 앱이 뒤로 갔으면 돌아올 때 연다(reopen)
  /** 떠나는 쪽에 시키는 말. 돌려받는 것은 이번에 켠 동안만 기억하는 것(sessionStorage)이고, 이어 갈 자리가 거기 있다(shared/pace.js 의 renew) */
  static final String FAREWELL = "(function(){try{dispatchEvent(new PageTransitionEvent('pagehide',{persisted:false}))}catch(e){}var o={},i,k;try{for(i=0;i<sessionStorage.length;i++){k=sessionStorage.key(i);o[k]=sessionStorage.getItem(k)}}catch(e){}return o})()";
  /** 새 화면이 읽을 첫 글에 보따리를 심는다: 게임의 코드가 돌기 전에 제자리에 놓인다 */
  private static WebResourceResponse plant(WebResourceResponse a, String bag) {
    try (InputStream in = a.getData()) {
      ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[16384]; for (int n; (n = in.read(b)) > 0; ) o.write(b, 0, n);
      String t = new String(o.toByteArray(), StandardCharsets.UTF_8); int i = t.indexOf("<head>") + 6; if (i > 5) t = t.substring(0, i) + "<script>(function(o){try{for(var k in o)sessionStorage.setItem(k,o[k])}catch(e){}})(" + bag + ")</script>" + t.substring(i);
      a.setData(new ByteArrayInputStream(t.getBytes(StandardCharsets.UTF_8)));
    } catch (IOException none) { a.setData(new ByteArrayInputStream(new byte[0])); }
    return a;
  }
  /** 게임 대신 보여 주는 글. 누르면 할 일이 있으면 화면 어디를 눌러도 된다 */
  private void sorry(String why, Runnable tap) { TextView t = new TextView(this); t.setText(why); t.setTextColor(0xFFF4EFE2); t.setTextSize(17); t.setGravity(Gravity.CENTER); t.setPadding(60, 60, 60, 60); if (tap != null) t.setOnClickListener(v -> { frame.removeView(t); tap.run(); }); frame.addView(t); }

  /** 앱 안의 파일로 대답한다. 여기에 없는 주소는 '없음'이고, 바깥으로는 나가지 않는다 */
  private WebResourceResponse answer(Uri u) {
    if (u == null || "blob".equals(u.getScheme()) || "data".equals(u.getScheme())) return null;
    Map<String, String> h = new HashMap<>(); h.put("Access-Control-Allow-Origin", "*"); h.put("Cache-Control", "public, max-age=31536000, immutable"); String p = u.getPath();
    if (Shelf.HOST.equals(u.getHost())) try { String m = Shelf.mime(p == null ? "" : p); return new WebResourceResponse(m, Shelf.text(m) ? "utf-8" : null, 200, "OK", h, shelf.open(p)); }
    catch (IOException none) { if (p != null && !p.equals("/favicon.ico")) phone.error("없는 파일 " + p); }
    return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", h, new ByteArrayInputStream(new byte[0]));
  }

  private final class Inside extends WebViewClient {
    @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { WebResourceResponse a = answer(r.getUrl()); String b = r.isForMainFrame() && a != null && a.getStatusCode() == 200 ? bag.getAndSet(null) : null; return b == null ? a : plant(a, b); }
    @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
      Uri u = r.getUrl(); String to = u.toString();
      if (Shelf.HOST.equals(u.getHost())) {
        if (!r.isForMainFrame()) return false; if (!part(to).equals(part(at))) { if (hub) ui.post(() -> go(to)); return true; }                  // 다른 게임으로 갈 때는 화면을 새로 연다. 게임 하나만 담은 앱은 그대로 있는다
        if (v != web || part(at).equals("hub")) return false; ui.post(() -> afresh(to)); return true;                                         // 게임이 스스로를 다시 열 때도(shared/pace.js 의 renew, 점검의 시작과 끝)
      }
      if ("https".equals(u.getScheme())) try { startActivity(new Intent(Intent.ACTION_VIEW, u).addCategory(Intent.CATEGORY_BROWSABLE)); } catch (ActivityNotFoundException none) { say("이 링크를 열 앱이 없습니다."); }   // 기록의 출처 같은 바깥 주소는 인터넷 앱에서
      return true;
    }
    @Override public void onPageStarted(WebView v, String url, Bitmap icon) { if (v == web && url != null && url.startsWith(ROOT)) { at = url; turn(); } }
    /** 화면을 그리는 과정이 죽었을 때(메모리 부족이 가장 흔하다): 앱은 꺼지지 않고, 같은 게임을 그림 품질을 낮춰 다시 연다. 1분 안에 또 죽으면 대문으로 간다.
     *  대문이 없는 앱은 그 게임의 첫 화면을 가볍게 열고, 거기서 또 죽으면 저절로 다시 열지 않고 누르기를 기다린다: 죽고 열기를 되풀이하면 전화기만 뜨거워진다 */
    @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
      boolean mine = v == web; if (mine) web = null; frame.removeView(v); v.destroy(); if (!mine) return true;                        // 죽은 화면에는 다른 일을 시키지 않고 바로 버린다
      if (next != null) { move.run(); return true; }                            // 우리가 닫은 것이다(afresh)
      if (!front && !d.didCrash()) { later = true; return true; }                // 뒤로 가 있는 동안 전화기가 자리를 비운 것이다: 지금 다시 열면 모자란 메모리를 또 쓴다. 앞으로 돌아올 때 품질을 낮추지 않고 연다
      gone++; long t = SystemClock.elapsedRealtime(); boolean again = goneAt > 0 && t - goneAt < 60_000; goneAt = t; row = again ? row + 1 : 1; phone.error(d.didCrash() ? "화면 과정이 오류로 죽음" : "화면 과정이 메모리 때문에 닫힘");
      if (!hub && row > 2) { at = home; sorry("게임이 자꾸 멈춥니다.\n다른 앱을 닫거나 전화기를 잠시 식힌 뒤 화면을 눌러 주세요. 다시 엽니다.\n지난 싸움까지의 기록은 그대로입니다.", () -> go(lighter(home))); return true; }
      go(!again && !part(at).equals("hub") ? lighter(first()) : hub ? home : lighter(home)); say(again ? "게임이 두 번 멈춰 처음 화면으로 왔습니다." : "게임이 멈춰서 그림을 조금 가볍게 하고 다시 열었습니다. 지난 싸움까지의 기록은 그대로입니다."); return true;
    }
  }
  /** 가볍게 다시 열 주소. 첫 화면의 주소만 받는다: 붙어 있던 '점검 시작'(check=30)까지 다시 열면, 이미 끝난 점검이 놀던 중에 저절로 또 시작된다. 하던 점검은 게임이 스스로 알고 그때까지의 결과를 보여 준다(shared/check.js 의 boot) */
  static String lighter(String first) { return first + "?q=low"; }

  private final class Around extends WebChromeClient {
    @Override public boolean onConsoleMessage(ConsoleMessage m) { if (m.messageLevel() == ConsoleMessage.MessageLevel.ERROR) phone.error(m.message() + " (" + Uri.parse(String.valueOf(m.sourceId())).getPath() + ":" + m.lineNumber() + ")"); return false; }
    @Override public Bitmap getDefaultVideoPoster() { return Bitmap.createBitmap(1, 1, Bitmap.Config.ARGB_8888); }
  }

  // ── 멈추고 잇기: 앱이 뒤로 가면 그림도 셈도 소리도 모두 멈춘다
  private void reopen() { if (later && web == null) { if (next != null) go(next, carry); else go(first()); } later = false; }
  @Override protected void onStart() { super.onStart(); reopen(); if (web != null) web.resumeTimers(); }
  @Override protected void onResume() { super.onResume(); front = true; reopen(); touch(); if (web != null) { web.resumeTimers(); if (ask == null) web.onResume(); } phone.watch(true); bars(); }
  @Override protected void onPause() { front = false; phone.watch(false); if (web != null) web.onPause(); super.onPause(); }
  @Override protected void onStop() { if (web != null) web.pauseTimers(); super.onStop(); }
  @Override protected void onDestroy() { ui.removeCallbacksAndMessages(null); if (ask != null) ask.dismiss(); if (web != null) web.resumeTimers(); drop(); phone.close(); super.onDestroy(); }
  @Override protected void onSaveInstanceState(Bundle out) { super.onSaveInstanceState(out); out.putString("at", first()); }

  // ── 접고 펴기, 돌리기: 창을 새로 만들지 않고 크기만 바뀐다(AndroidManifest 의 configChanges)
  @Override public void onConfigurationChanged(Configuration c) { super.onConfigurationChanged(c); turn(); bars(); }
  /** 화면을 둘로 나누면 방향을 풀고, 덮여서 세워 두었던 게임을 깨운다(옆 앱이 손을 쥐고 있으면 깨울 기회가 달리 없다). 나누기를 그만둘 때는 곧 onConfigurationChanged 가 새 크기를 들고 온다: 여기서 방향을 정하면 아직 좁은 칸의 크기를 보고 한순간 묶어 버린다 */
  @Override public void onMultiWindowModeChanged(boolean on, Configuration c) { super.onMultiWindowModeChanged(on, c); if (on) { turn(); if (front && ask == null && web != null) web.onResume(); } }
  @Override public void onWindowFocusChanged(boolean on) { super.onWindowFocusChanged(on); ui.removeCallbacks(covered); if (on) { bars(); if (front && ask == null && web != null) web.onResume(); } else ui.postDelayed(covered, 400); }
  /** 알림창 같은 것이 게임을 덮고 있으면 싸움을 세운다: 보이지 않는 동안 지지 않게, 헛되이 뜨거워지지 않게. 화면을 나눠 쓸 때는 옆 앱을 쓰는 동안에도 이어 가고, 점검은 건드리지 않는다.
   *  아직 손을 대지 않았으면(처음 켤 때 안드로이드가 띄우는 '전체 화면' 안내) 게임이 열리는 것을 막지 않는다 */
  private final Runnable covered = () -> { if (played && front && !awake && ask == null && web != null && !hasWindowFocus() && !isInMultiWindowMode()) web.onPause(); };
  @SuppressWarnings("deprecation") private void bars() {
    Window w = getWindow();
    if (Build.VERSION.SDK_INT >= 30) { w.setDecorFitsSystemWindows(false); WindowInsetsController c = w.getInsetsController(); if (c != null) { c.hide(WindowInsets.Type.systemBars()); c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); } }
    else w.getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
  }

  // ── 화면 켜 두기: 노는 동안은 켜 두고, 10분 동안 손대지 않으면 전화기 설정대로 꺼지게 둔다. 점검하는 동안은 끝까지 켜 둔다
  private void touch() { touched = SystemClock.elapsedRealtime(); if ((getWindow().getAttributes().flags & WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) == 0) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); }   // 이미 켜 두었으면 다시 부탁하지 않는다: 부탁할 때마다 안드로이드가 창을 다시 짠다
  private final Runnable rest = new Runnable() { @Override public void run() { if (!awake && SystemClock.elapsedRealtime() - touched > REST) getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); ui.postDelayed(this, 30_000); } };
  void awake(boolean on) { awake = on; touch(); }

  // ── 뒤로 가기
  @SuppressWarnings("deprecation") @Override public void onBackPressed() {
    if (web == null) { finish(); return; } if (!hub) { where(); return; } if (!part(at).equals("hub")) { stopHere("play"); return; }
    web.evaluateJavascript("!!(window.__back&&window.__back())", r -> { if (!"true".equals(r)) moveTaskToBack(true); });        // 대문에서 열어 둔 기록관이 있으면 그것부터 닫는다
  }
  /** 게임 하나만 담은 앱: 뒤로 가기는 게임이 스스로 한 걸음 물러난다(열린 것을 닫고, 싸우는 중이면 게임의 멈춤 창을 연다). 제목이면 앱을 뒤로 보낸다. 물러날 곳이 없거나, 점검하는 중이거나, 게임이 0.6초 안에 대답하지 못하면 '잠시 멈췄습니다' 창을 연다 */
  private void where() {
    boolean[] told = {false}; Runnable late = () -> { if (!told[0]) { told[0] = true; stopHere("play"); } }; ui.postDelayed(late, 600);
    web.evaluateJavascript(WHERE, r -> { String w = r == null ? "" : r.replace("\"", ""); if (told[0]) { if (ask != null && w.equals("shut")) ask.dismiss(); return; } told[0] = true; ui.removeCallbacks(late);      /* 게임이 늦게나마 제 멈춤 창을 열었으면 우리 창은 거둔다: 창 둘을 차례로 닫게 하지 않는다 */
      if (w.equals("title")) moveTaskToBack(true); else if (!w.equals("shut")) stopHere(w); });
  }
  /** 게임에게 묻는 말(게임의 window.__game.back). shut: 방금 열린 것을 닫았거나 한 걸음 물러났다 · title: 제목이고 열린 것이 없거나, 아직 여는 중이다 · ask: 물러날 곳이 없다(이야기, 결과) · check: 점검하는 중이다 · play: 어디인지 알 수 없다 */
  static final String WHERE = "(function(){var g=window.__game,s=g&&g.state&&g.state.screen,q=document.querySelectorAll('#oc .sheet button'),n=function(){return document.getElementsByTagName('*').length},a,r;"
      + "if(window.__back&&window.__back())return 'shut';if(q.length){q[q.length-1].click();return 'shut'}if(document.querySelector('#oc .pill'))return 'check';"
      + "if(g&&g.ready&&g.back&&(r=g.back()))return r;if(s!='title')return s?'play':'title';"
      + "a=n();dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));return n()<a?'shut':'title'})()";
  private void stopHere(String where) {
    boolean check = where.equals("check"); String kept = "지난 싸움까지의 기록은 저장되어 있습니다.";
    if (ask != null) return; if (web != null) web.onPause();
    ask = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert).setTitle(check ? "점검하는 중입니다" : "잠시 멈췄습니다").setMessage(check ? "계속하기를 누르면 점검이 이어집니다.\n지금 나가면 그때까지 적은 것만 남습니다." : where.equals("ask") ? kept : kept + "\n지금 하던 싸움은 처음부터 다시 하게 됩니다.")
        .setPositiveButton("계속하기", null).setNeutralButton(hub ? "게임 고르기" : "첫 화면으로", (d, i) -> home()).setNegativeButton("끝내기", (d, i) -> finishAndRemoveTask()).create();
    ask.setOnDismissListener(d -> { ask = null; if (front && web != null) web.onResume(); bars(); }); ask.show();
  }

  // ── 다리(Phone)가 부르는 것
  void home() { go(home); }
  void share(String text) { try { startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_SUBJECT, "「" + getApplicationInfo().loadLabel(getPackageManager()) + "」 점검 결과").putExtra(Intent.EXTRA_TEXT, text), "점검 결과 보내기")); } catch (ActivityNotFoundException none) { say("보낼 앱이 없습니다."); } }
  int gone() { return gone; }
  String engine() { return engine; }
  private void say(String t) { Toast.makeText(this, t, Toast.LENGTH_LONG).show(); }
}
