package com.orehoreh.keepers;

import static org.junit.Assert.*;
import static org.robolectric.Shadows.shadowOf;

import android.app.AlertDialog;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.content.res.Configuration;
import android.net.Uri;
import android.os.Bundle;
import android.os.Looper;
import android.view.WindowManager;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebView;
import java.lang.reflect.Field;
import java.time.Duration;
import java.util.Collections;
import java.util.Map;
import org.json.JSONObject;
import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.Shadows;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.shadows.ShadowDialog;

/**
 * 전화기 없이 앱의 겉(MainActivity, Phone)을 켜고 끄고 접고 죽여 본다. 안드로이드의 진짜 뼈대 코드 위에서 돌고, 화면을 그리는 부품(WebView)만 흉내다.
 * 그래서 '켜자마자 꺼지지 않는지', '게임을 오가고 접고 펴고 뒤로 보냈다 와도 창이 살아 있는지'까지가 이 시험이 보여 주는 것이고, 그림이 잘 나오는지는 tools/try.mjs 가 본다.
 */
@RunWith(RobolectricTestRunner.class)
public class StartTest {
  private ActivityController<MainActivity> c; private MainActivity a;

  private static Object in(Object o, String f) { try { Field x = o.getClass().getDeclaredField(f); x.setAccessible(true); return x.get(o); } catch (ReflectiveOperationException e) { throw new AssertionError(e); } }
  private WebView web() { return (WebView) in(a, "web"); }
  private String at() { return (String) in(a, "at"); }
  private void idle() { shadowOf(Looper.getMainLooper()).idle(); }
  private static WebResourceRequest ask(String url, boolean main) { return new WebResourceRequest() {
    public Uri getUrl() { return Uri.parse(url); } public boolean isForMainFrame() { return main; } public boolean isRedirect() { return false; } public boolean hasGesture() { return true; } public String getMethod() { return "GET"; } public Map<String, String> getRequestHeaders() { return Collections.emptyMap(); } }; }
  private static RenderProcessGoneDetail died(boolean crash) { return new RenderProcessGoneDetail() { public boolean didCrash() { return crash; } public int rendererPriorityAtExit() { return 0; } }; }
  private WebResourceResponse get(String path) { return web().getWebViewClient().shouldInterceptRequest(web(), ask("https://appassets.androidplatform.net/" + path, false)); }
  private void to(String path) { boolean taken = web().getWebViewClient().shouldOverrideUrlLoading(web(), ask("https://appassets.androidplatform.net/" + path, true)); assertTrue("다른 게임으로 갈 때는 화면을 새로 연다", taken); idle(); }

  @Before public void open() { c = Robolectric.buildActivity(MainActivity.class).create().start().postCreate(null).resume().visible(); a = c.get(); idle(); }
  @After public void close() { try { c.pause().stop().destroy(); } catch (IllegalStateException done) { /* 이미 닫은 시험 */ } }

  @Test public void 켜면_대문이_열린다() {
    assertNotNull(web()); assertEquals("https://appassets.androidplatform.net/hub/index.html", shadowOf(web()).getLastLoadedUrl()); assertFalse(a.isFinishing());
    assertTrue("화면을 켜 둔다", (a.getWindow().getAttributes().flags & WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) != 0); assertEquals(60f, a.getWindow().getAttributes().preferredRefreshRate, 0f);
    assertEquals("지켜낸 사람들", a.getApplicationInfo().loadLabel(a.getPackageManager()).toString()); assertNotNull(a.getApplicationInfo().loadIcon(a.getPackageManager()));
  }

  @Test public void 앱_안의_파일로_대답한다() throws Exception {
    for (String p : new String[] {"hub/index.html", "g1/index.html", "g2/index.html", "g3/index.html", "g1/js/main.js", "g3/js/main.js"}) { WebResourceResponse r = get(p); assertEquals(p, 200, r.getStatusCode()); assertTrue(p, r.getData().read() > 0); }
    assertEquals("text/javascript", get("g1/js/main.js").getMimeType()); assertEquals("text/html", get("g1/index.html").getMimeType()); assertEquals("utf-8", get("g1/index.html").getEncoding());
    try (java.util.Scanner s = new java.util.Scanner(a.getAssets().open("same.txt"), "UTF-8")) { String[] one = s.nextLine().split("\t"); assertEquals("한 벌만 담은 파일도 제 이름으로 열린다", 200, get(one[0]).getStatusCode()); }
    assertEquals(404, get("g1/none.js").getStatusCode()); assertEquals(404, get("g1/../../etc/hosts").getStatusCode()); assertEquals(404, web().getWebViewClient().shouldInterceptRequest(web(), ask("https://example.com/a.js", false)).getStatusCode());
  }

  @Test public void 게임을_오가면_앞_화면을_버린다() {
    WebView hub = web(); to("g1/index.html"); assertNotSame(hub, web()); assertTrue("앞 화면을 버렸다", shadowOf(hub).wasDestroyCalled()); assertTrue(shadowOf(web()).getLastLoadedUrl().endsWith("/g1/index.html"));
    assertEquals(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE, a.getRequestedOrientation()); to("g2/index.html?check=10&next=g3"); assertEquals(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT, a.getRequestedOrientation()); assertTrue(at().endsWith("next=g3"));
    WebView g2 = web(); assertFalse("같은 게임 안에서는 그대로", web().getWebViewClient().shouldOverrideUrlLoading(web(), ask("https://appassets.androidplatform.net/g2/index.html", true))); assertSame(g2, web());
    for (int i = 0; i < 12; i++) to((i % 2 == 0 ? "g3" : "g1") + "/index.html"); assertEquals("화면은 늘 하나뿐", 1, ((android.view.ViewGroup) in(a, "frame")).getChildCount());
  }

  @Test public void 접고_펴도_창이_그대로다() {
    to("g1/index.html"); WebView g1 = web(); Configuration k = new Configuration(a.getResources().getConfiguration());
    for (int i = 0; i < 6; i++) { boolean wide = i % 2 == 0; k.smallestScreenWidthDp = wide ? 752 : 360; k.screenWidthDp = wide ? 835 : 840; k.screenHeightDp = wide ? 752 : 360; k.orientation = Configuration.ORIENTATION_LANDSCAPE; c.configurationChange(k); idle();
      assertSame("창과 화면이 살아 있다", a, c.get()); assertSame(g1, web()); assertEquals(wide ? ActivityInfo.SCREEN_ORIENTATION_USER : ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE, a.getRequestedOrientation()); }
  }

  @Test public void 뒤로_갔다_와도_이어진다() {
    to("g3/index.html"); WebView g3 = web(); for (int i = 0; i < 4; i++) { c.pause(); assertTrue(shadowOf(g3).wasOnPauseCalled()); c.stop(); c.restart().start().resume(); idle(); } assertSame(g3, web());
    Bundle b = new Bundle(); c.saveInstanceState(b); ActivityController<MainActivity> again = Robolectric.buildActivity(MainActivity.class).create(b).start().resume(); assertTrue("전화기가 앱을 닫았다가 열면 같은 게임으로", shadowOf((WebView) in(again.get(), "web")).getLastLoadedUrl().endsWith("/g3/index.html")); again.pause().stop().destroy();
  }

  @Test public void 화면_과정이_죽어도_앱은_산다() {
    to("g2/index.html?check=10&next=g3"); WebView one = web(); assertTrue(one.getWebViewClient().onRenderProcessGone(one, died(true))); idle(); assertNotSame(one, web()); assertTrue(shadowOf(one).wasDestroyCalled());
    String u = shadowOf(web()).getLastLoadedUrl(); assertTrue(u, u.contains("/g2/") && u.contains("q=low") && u.contains("next=g3")); assertEquals(1, a.gone()); WebView two = web(); two.getWebViewClient().onRenderProcessGone(two, died(false)); idle(); assertTrue("1분 안에 또 죽으면 대문으로", shadowOf(web()).getLastLoadedUrl().endsWith("/hub/index.html")); assertFalse(a.isFinishing());
    to("g1/index.html"); c.pause().stop(); WebView bg = web(); bg.getWebViewClient().onRenderProcessGone(bg, died(false)); idle(); String v = shadowOf(web()).getLastLoadedUrl(); assertTrue("뒤에 있을 때 비운 것은 품질을 낮추지 않는다 " + v, v.endsWith("/g1/index.html")); c.restart().start().resume();
  }

  @SuppressWarnings("deprecation") @Test public void 뒤로_가기() {
    to("g1/index.html"); a.onBackPressed(); idle(); AlertDialog d = (AlertDialog) ShadowDialog.getLatestDialog(); assertTrue(d.isShowing()); d.getButton(AlertDialog.BUTTON_POSITIVE).performClick(); idle(); assertFalse(d.isShowing()); assertTrue(at().contains("/g1/"));
    a.onBackPressed(); idle(); d = (AlertDialog) ShadowDialog.getLatestDialog(); d.getButton(AlertDialog.BUTTON_NEUTRAL).performClick(); idle(); assertTrue("게임 고르기", at().endsWith("/hub/index.html")); a.onBackPressed(); idle(); assertFalse("대문에서 뒤로 가면 닫지 않고 뒤로 보낸다", a.isFinishing());
    to("g3/index.html"); a.onBackPressed(); idle(); ((AlertDialog) ShadowDialog.getLatestDialog()).getButton(AlertDialog.BUTTON_NEGATIVE).performClick(); idle(); assertTrue("끝내기", a.isFinishing());
  }

  @Test public void 전화기의_사정을_읽는다() throws Exception {
    Phone p = (Phone) in(a, "phone"); android.os.Handler h = (android.os.Handler) in(p, "back"); Intent b = new Intent(Intent.ACTION_BATTERY_CHANGED); b.putExtra("temperature", 384); b.putExtra("level", 77); b.putExtra("scale", 100); a.sendStickyBroadcast(b);
    shadowOf(h.getLooper()).idleFor(Duration.ofSeconds(11)); JSONObject o = new JSONObject(p.status()); assertFalse(o.toString(), o.has("oops")); assertEquals(38.4, o.getDouble("temp"), .01); assertEquals(77, o.getInt("level")); assertTrue(o.has("avail") && o.has("pss") && o.has("gfx") && o.has("thermal")); System.out.println("상태 " + o);
    p.error("시험"); p.awake(true); p.checking(true); idle(); p.share("결과"); idle(); Intent s = shadowOf(a).getNextStartedActivity(); assertEquals(Intent.ACTION_CHOOSER, s.getAction()); p.home(); idle(); assertTrue(at().endsWith("/hub/index.html"));
    a.awake(false); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMinutes(11)); assertEquals("10분 동안 손대지 않으면 화면이 꺼질 수 있다", 0, a.getWindow().getAttributes().flags & WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
  }

  /** 필살기 진동: 게임이 준 무늬로 울리고, 빈 무늬에 멈추고, 엉터리 무늬에는 아무 일도 없어야 한다 */
  @Test public void 진동을_울린다() {
    Phone p = (Phone) in(a, "phone"); android.os.Vibrator v = (android.os.Vibrator) in(p, "vib"); assertNotNull("진동 부품", v);
    p.buzz("[[230,255],[50,0],[150,180],[60,0],[110,100]]"); assertTrue("무늬를 주면 울린다", shadowOf(v).isVibrating());
    p.buzz("[]"); assertFalse("빈 무늬는 멈춘다", shadowOf(v).isVibrating());
    p.buzz("엉터리"); p.buzz(null); p.buzz("[[99999,255],[99999,255],[99999,255],[99999,255],[99999,255]]"); p.buzz("[[100,0]]"); p.buzz("[[0,255]]"); p.buzz("[1,2]"); assertFalse("틀리거나 너무 긴 무늬는 받지 않는다", shadowOf(v).isVibrating());
    assertArrayEquals(new long[] {0, 230, 50, 150, 60, 110}, Phone.onOff(new long[] {230, 50, 150, 60, 110}, new int[] {255, 0, 180, 0, 100}));
    assertArrayEquals(new long[] {40, 70, 35, 90}, Phone.onOff(new long[] {40, 70, 35, 90, 30}, new int[] {0, 230, 0, 128, 0}));
    assertArrayEquals(new long[] {0, 300}, Phone.onOff(new long[] {100, 200}, new int[] {9, 255}));
  }
}
