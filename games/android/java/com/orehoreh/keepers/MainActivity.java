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
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.TextView;
import android.widget.Toast;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

/**
 * 「지켜낸 사람들」 시험 앱. 대문과 세 게임이 모두 앱 안에 들어 있어, 설치한 뒤에는 더 받는 것이 없다.
 * 게임은 웹 화면(WebView) 안에서 돌고, 이 창은 네 가지를 맡는다.
 *   1. 앱 안의 파일을 꺼내 주기(Shelf)
 *   2. 뜨거워지지 않게: 화면을 1초 60번으로 부탁하고, 뒤로 간 앱은 완전히 멈추고, 오래 두면 화면이 꺼지게 한다
 *   3. 꺼지지 않게: 게임을 옮길 때마다 앞 게임의 화면을 통째로 버리고, 화면을 그리는 과정이 죽으면 앱은 산 채로 같은 게임을 가볍게 다시 연다
 *   4. 접고 펴도 싸움이 이어지게: 화면 크기가 바뀌어도 창을 새로 만들지 않는다
 */
public final class MainActivity extends Activity {
  static final String ROOT = "https://" + Shelf.HOST + "/", HUB = ROOT + "hub/index.html";
  private static final int NIGHT = 0xFF0B0D0F; private static final long REST = 10 * 60_000L;       // 10분 동안 손대지 않으면 화면이 꺼질 수 있게 한다

  private final Handler ui = new Handler(Looper.getMainLooper());
  private FrameLayout frame; private WebView web; private Shelf shelf; private Phone phone; private Dialog ask;
  private String at = HUB; private boolean front, awake; private long touched, goneAt; private volatile int gone; private volatile String engine = "";

  @Override protected void onCreate(Bundle old) {
    super.onCreate(old);
    setVolumeControlStream(AudioManager.STREAM_MUSIC);
    Window w = getWindow(); WindowManager.LayoutParams a = w.getAttributes();
    a.preferredRefreshRate = 60f;                                                                 // 1초 120번 바뀌는 화면이면 60번으로: 게임은 60장만 그리므로 나머지는 열일 뿐이다
    if (Build.VERSION.SDK_INT >= 28) a.layoutInDisplayCutoutMode = Build.VERSION.SDK_INT >= 30 ? WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS : WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
    w.setAttributes(a);
    frame = new FrameLayout(this) {
      @Override public boolean dispatchTouchEvent(MotionEvent e) { if (e.getActionMasked() == MotionEvent.ACTION_DOWN) touch(); return super.dispatchTouchEvent(e); }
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
    final AssetManager am = getAssets(); shelf = new Shelf(n -> am.open(n, AssetManager.ACCESS_STREAMING)); phone = new Phone(this);
    String before = old == null ? null : old.getString("at"); go(before == null ? HUB : before); touch(); ui.postDelayed(rest, 30_000);
  }

  // ── 어느 게임인가, 어떻게 드는가
  /** 주소에서 어느 쪽인지: hub, g1, g2, g3 */
  static String part(String url) { if (url == null || !url.startsWith(ROOT)) return "hub"; String p = url.substring(ROOT.length()); int i = p.indexOf('/'); return i < 0 ? "hub" : p.substring(0, i); }

  private void turn() {
    String p = part(at); boolean wide = getResources().getConfiguration().smallestScreenWidthDp >= 600;   // 펼친 안쪽 화면
    int o = wide || p.equals("hub") ? ActivityInfo.SCREEN_ORIENTATION_USER : p.equals("g2") ? ActivityInfo.SCREEN_ORIENTATION_PORTRAIT : ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE;      // 펼친 화면에서 방향을 묶으면 안드로이드가 게임을 작은 띠로 줄여 보여 줄 수 있다. 세 게임 모두 거의 네모인 화면을 그대로 채운다
    if (getRequestedOrientation() != o) setRequestedOrientation(o);
  }

  /** 화면을 새로 열어 그 주소로 간다. 앞의 화면은 통째로 버린다(앞 게임의 그림과 소리가 남지 않는다) */
  private void go(String url) {
    drop(); at = url; turn(); WebView v;
    try { v = new WebView(this); } catch (RuntimeException e) { sorry(); return; }
    web = v; v.setBackgroundColor(NIGHT); v.setOverScrollMode(View.OVER_SCROLL_NEVER); v.setHapticFeedbackEnabled(false); v.setOnLongClickListener(x -> true); v.setHorizontalScrollBarEnabled(false); v.setVerticalScrollBarEnabled(false);
    if (engine.isEmpty()) { PackageInfo i = WebView.getCurrentWebViewPackage(); engine = i == null ? "?" : i.versionName; }
    WebSettings s = v.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false);
    s.setUseWideViewPort(true); s.setLoadWithOverviewMode(true); s.setTextZoom(100); s.setSupportZoom(false); s.setBuiltInZoomControls(false); s.setDisplayZoomControls(false);
    s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setGeolocationEnabled(false); s.setSupportMultipleWindows(false); s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
    try { ServiceWorkerController.getInstance().setServiceWorkerClient(new ServiceWorkerClient() { @Override public WebResourceResponse shouldInterceptRequest(WebResourceRequest r) { return answer(r.getUrl()); } }); } catch (RuntimeException without) { /* 지금 게임들은 뒤쪽 일꾼을 쓰지 않으므로 없어도 된다 */ }
    v.setWebViewClient(new Inside()); v.setWebChromeClient(new Around()); v.addJavascriptInterface(phone, "OrehPhone");
    frame.addView(v, new FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT)); v.loadUrl(url); v.requestFocus();
  }
  private void drop() { WebView v = web; web = null; if (v == null) return; v.stopLoading(); v.onPause(); frame.removeView(v); v.removeJavascriptInterface("OrehPhone"); v.destroy(); }
  private void sorry() { TextView t = new TextView(this); t.setText("화면을 여는 부품을 찾지 못했습니다.\nPlay 스토어에서 ‘Android System WebView’와 ‘Chrome’을 업데이트한 뒤 다시 열어 주세요."); t.setTextColor(0xFFF4EFE2); t.setTextSize(17); t.setGravity(Gravity.CENTER); t.setPadding(60, 60, 60, 60); frame.addView(t); }

  /** 앱 안의 파일로 대답한다. 여기에 없는 주소는 '없음'이고, 바깥으로는 나가지 않는다 */
  private WebResourceResponse answer(Uri u) {
    if (u == null || "blob".equals(u.getScheme()) || "data".equals(u.getScheme())) return null;
    Map<String, String> h = new HashMap<>(); h.put("Access-Control-Allow-Origin", "*"); h.put("Cache-Control", "public, max-age=31536000, immutable"); String p = u.getPath();
    if (Shelf.HOST.equals(u.getHost())) try { String m = Shelf.mime(p == null ? "" : p); return new WebResourceResponse(m, Shelf.text(m) ? "utf-8" : null, 200, "OK", h, shelf.open(p)); }
    catch (IOException none) { if (p != null && !p.equals("/favicon.ico")) phone.error("없는 파일 " + p); }
    return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", h, new ByteArrayInputStream(new byte[0]));
  }

  private final class Inside extends WebViewClient {
    @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return answer(r.getUrl()); }
    @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
      Uri u = r.getUrl(); String to = u.toString();
      if (Shelf.HOST.equals(u.getHost())) { if (!r.isForMainFrame() || part(to).equals(part(at))) return false; ui.post(() -> go(to)); return true; }   // 다른 게임으로 갈 때는 화면을 새로 연다
      if ("https".equals(u.getScheme())) try { startActivity(new Intent(Intent.ACTION_VIEW, u).addCategory(Intent.CATEGORY_BROWSABLE)); } catch (ActivityNotFoundException none) { say("이 링크를 열 앱이 없습니다."); }   // 기록의 출처 같은 바깥 주소는 인터넷 앱에서
      return true;
    }
    @Override public void onPageStarted(WebView v, String url, Bitmap icon) { if (v == web && url != null && url.startsWith(ROOT)) { at = url; turn(); } }
    /** 화면을 그리는 과정이 죽었을 때(메모리 부족이 가장 흔하다): 앱은 꺼지지 않고, 같은 게임을 그림 품질을 낮춰 다시 연다. 1분 안에 또 죽으면 대문으로 간다 */
    @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
      boolean mine = v == web; if (mine) web = null; frame.removeView(v); v.destroy(); if (!mine) return true;                        // 죽은 화면에는 다른 일을 시키지 않고 바로 버린다
      if (!front && !d.didCrash()) { go(part(at).equals("hub") ? HUB : ROOT + part(at) + "/index.html"); return true; }                 // 뒤로 가 있는 동안 전화기가 자리를 비운 것이다: 품질을 낮추지 않고 조용히 다시 연다
      gone++; long t = SystemClock.elapsedRealtime(); boolean again = goneAt > 0 && t - goneAt < 60_000; goneAt = t; phone.error(d.didCrash() ? "화면 과정이 오류로 죽음" : "화면 과정이 메모리 때문에 닫힘");
      go(again || part(at).equals("hub") ? HUB : lighter(at)); say(again ? "게임이 두 번 멈춰 처음 화면으로 왔습니다." : "게임을 가볍게 다시 열었습니다. 지난 싸움까지의 기록은 그대로입니다."); return true;
    }
  }
  static String lighter(String url) { Uri u = Uri.parse(url); Uri.Builder b = u.buildUpon().clearQuery().fragment(null); for (String k : u.getQueryParameterNames()) if (!k.equals("q")) b.appendQueryParameter(k, u.getQueryParameter(k)); return b.appendQueryParameter("q", "low").toString(); }

  private final class Around extends WebChromeClient {
    @Override public boolean onConsoleMessage(ConsoleMessage m) { if (m.messageLevel() == ConsoleMessage.MessageLevel.ERROR) phone.error(m.message() + " (" + Uri.parse(String.valueOf(m.sourceId())).getPath() + ":" + m.lineNumber() + ")"); return false; }
    @Override public Bitmap getDefaultVideoPoster() { return Bitmap.createBitmap(1, 1, Bitmap.Config.ARGB_8888); }
  }

  // ── 멈추고 잇기: 앱이 뒤로 가면 그림도 셈도 소리도 모두 멈춘다
  @Override protected void onStart() { super.onStart(); if (web != null) web.resumeTimers(); }
  @Override protected void onResume() { super.onResume(); front = true; touch(); if (web != null) { web.resumeTimers(); if (ask == null) web.onResume(); } phone.watch(true); bars(); }
  @Override protected void onPause() { front = false; phone.watch(false); if (web != null) web.onPause(); super.onPause(); }
  @Override protected void onStop() { if (web != null) web.pauseTimers(); super.onStop(); }
  @Override protected void onDestroy() { ui.removeCallbacksAndMessages(null); if (ask != null) ask.dismiss(); if (web != null) web.resumeTimers(); drop(); phone.close(); super.onDestroy(); }
  @Override protected void onSaveInstanceState(Bundle out) { super.onSaveInstanceState(out); out.putString("at", part(at).equals("hub") ? HUB : ROOT + part(at) + "/index.html"); }

  // ── 접고 펴기, 돌리기: 창을 새로 만들지 않고 크기만 바뀐다(AndroidManifest 의 configChanges)
  @Override public void onConfigurationChanged(Configuration c) { super.onConfigurationChanged(c); turn(); bars(); }
  @Override public void onWindowFocusChanged(boolean on) { super.onWindowFocusChanged(on); if (on) bars(); }
  @SuppressWarnings("deprecation") private void bars() {
    Window w = getWindow();
    if (Build.VERSION.SDK_INT >= 30) { w.setDecorFitsSystemWindows(false); WindowInsetsController c = w.getInsetsController(); if (c != null) { c.hide(WindowInsets.Type.systemBars()); c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); } }
    else w.getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
  }

  // ── 화면 켜 두기: 노는 동안은 켜 두고, 10분 동안 손대지 않으면 전화기 설정대로 꺼지게 둔다. 점검하는 동안은 끝까지 켜 둔다
  private void touch() { touched = SystemClock.elapsedRealtime(); getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); }
  private final Runnable rest = new Runnable() { @Override public void run() { if (!awake && SystemClock.elapsedRealtime() - touched > REST) getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); ui.postDelayed(this, 30_000); } };
  void awake(boolean on) { awake = on; touch(); }

  // ── 뒤로 가기
  @SuppressWarnings("deprecation") @Override public void onBackPressed() {
    if (web == null) { finish(); return; } if (!part(at).equals("hub")) { stopHere(); return; }
    web.evaluateJavascript("!!(window.__back&&window.__back())", r -> { if (!"true".equals(r)) moveTaskToBack(true); });        // 대문에서 열어 둔 기록관이 있으면 그것부터 닫는다
  }
  private void stopHere() {
    if (ask != null) return; if (web != null) web.onPause();
    ask = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert).setTitle("잠시 멈췄습니다").setMessage("지난 싸움까지의 기록은 저장되어 있습니다.\n지금 하던 싸움은 처음부터 다시 하게 됩니다.")
        .setPositiveButton("계속하기", null).setNeutralButton("게임 고르기", (d, i) -> home()).setNegativeButton("끝내기", (d, i) -> finishAndRemoveTask()).create();
    ask.setOnDismissListener(d -> { ask = null; if (front && web != null) web.onResume(); bars(); }); ask.show();
  }

  // ── 다리(Phone)가 부르는 것
  void home() { go(HUB); }
  void share(String text) { try { startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_SUBJECT, "「지켜낸 사람들」 점검 결과").putExtra(Intent.EXTRA_TEXT, text), "점검 결과 보내기")); } catch (ActivityNotFoundException none) { say("보낼 앱이 없습니다."); } }
  int gone() { return gone; }
  String engine() { return engine; }
  private void say(String t) { Toast.makeText(this, t, Toast.LENGTH_LONG).show(); }
}
