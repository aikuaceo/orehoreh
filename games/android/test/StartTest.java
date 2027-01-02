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
import android.view.ViewGroup;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebView;
import android.widget.TextView;
import java.lang.reflect.Field;
import java.time.Duration;
import java.util.Collections;
import java.util.Map;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONObject;
import org.junit.After;
import org.junit.Assume;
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
 * 모두 담은 앱과 게임 하나만 담은 앱(build.mjs --only)을 같은 시험으로 본다. 어느 쪽인지는 앱 이름표(id)로 알고, 해당하지 않는 시험은 까닭을 적고 건너뛴다.
 */
@RunWith(RobolectricTestRunner.class)
public class StartTest {
  private static final String ROOT = "https://appassets.androidplatform.net/", GAMES = "방어선 저격수 무명";
  private ActivityController<MainActivity> c; private MainActivity a; private String one; private boolean test;      // one: 게임 하나만 담은 앱이면 g1, g2, g3 이고, 모두 담은 앱이면 비어 있다(null)

  private static Object in(Object o, String f) { for (Class<?> k = o.getClass(); k != null; k = k.getSuperclass()) try { Field x = k.getDeclaredField(f); x.setAccessible(true); return x.get(o); } catch (NoSuchFieldException up) { /* 바로 위 틀에서 다시 찾는다 */ } catch (IllegalAccessException e) { throw new AssertionError(e); } throw new AssertionError("없는 칸 " + f); }
  private WebView web() { return (WebView) in(a, "web"); }
  private String at() { return (String) in(a, "at"); }
  private void idle() { shadowOf(Looper.getMainLooper()).idle(); }
  private static WebResourceRequest ask(String url, boolean main) { return new WebResourceRequest() {
    public Uri getUrl() { return Uri.parse(url); } public boolean isForMainFrame() { return main; } public boolean isRedirect() { return false; } public boolean hasGesture() { return true; } public String getMethod() { return "GET"; } public Map<String, String> getRequestHeaders() { return Collections.emptyMap(); } }; }
  private static RenderProcessGoneDetail died(boolean crash) { return new RenderProcessGoneDetail() { public boolean didCrash() { return crash; } public int rendererPriorityAtExit() { return 0; } }; }
  private WebResourceResponse get(String path) { return web().getWebViewClient().shouldInterceptRequest(web(), ask("https://appassets.androidplatform.net/" + path, false)); }
  private String last() { return shadowOf(web()).getLastLoadedUrl(); }
  private ViewGroup frame() { return (ViewGroup) in(a, "frame"); }
  private void die(boolean crash) { WebView v = web(); assertTrue(v.getWebViewClient().onRenderProcessGone(v, died(crash))); idle(); assertTrue("죽은 화면을 버렸다", shadowOf(v).wasDestroyCalled()); }
  /** 앱이 게임에게 물은 것에 게임 대신 대답한다 */
  private void answer(String json) { shadowOf(web()).getLastEvaluatedJavascriptCallback().onReceiveValue(json); idle(); }
  private static void skip(boolean when, String why) { if (when) System.out.println("\n건너뜀: " + why); Assume.assumeFalse(why, when); }
  private boolean lit() { return (a.getWindow().getAttributes().flags & WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) != 0; }
  /** 화면이 멈추고 깨어난 자국을 지운다: 다음에 무엇이 불렸는지 다시 보려고 */
  private void forget(WebView v) { try { for (String f : new String[] {"onPauseCalled", "onResumeCalled"}) { Field x = org.robolectric.shadows.ShadowWebView.class.getDeclaredField(f); x.setAccessible(true); x.set(shadowOf(v), false); } } catch (ReflectiveOperationException e) { throw new AssertionError(e); } }
  private AlertDialog pop() { return (AlertDialog) ShadowDialog.getLatestDialog(); }
  private String said() { return String.valueOf(shadowOf(pop()).getMessage()); }
  private void onlyHub(String why) { skip(one != null, why); }
  private void onlyOne(String why) { skip(one == null, why); }
  private void to(String path) { boolean taken = web().getWebViewClient().shouldOverrideUrlLoading(web(), ask("https://appassets.androidplatform.net/" + path, true)); assertTrue("다른 게임으로 갈 때는 화면을 새로 연다", taken); idle(); }

  @Before public void open() { c = Robolectric.buildActivity(MainActivity.class).create().start().postCreate(null).resume().visible(); a = c.get(); idle();
    Matcher m = Pattern.compile("com\\.orehoreh\\.keepers(?:\\.(g[123]))?(\\.test)?").matcher(a.getPackageName()); assertTrue("모르는 앱 이름표 " + a.getPackageName(), m.matches()); one = m.group(1); test = m.group(2) != null; }
  @After public void close() { try { c.pause().stop().destroy(); } catch (IllegalStateException done) { /* 이미 닫은 시험 */ } }

  /** 켜자마자 그 쪽이 열리고, 홈 화면의 이름이 맞다 */
  private void opened(String part, String label) {
    assertNotNull(web()); assertEquals(ROOT + part + "/index.html", last()); assertFalse(a.isFinishing());
    assertTrue("화면을 켜 둔다", (a.getWindow().getAttributes().flags & WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) != 0); assertEquals(60f, a.getWindow().getAttributes().preferredRefreshRate, 0f);
    assertEquals(label, a.getApplicationInfo().loadLabel(a.getPackageManager()).toString()); assertNotNull(a.getApplicationInfo().loadIcon(a.getPackageManager()));
  }
  /** 게임이 부를 수 있는 것들의 이름 */
  private String bridge() { TreeSet<String> n = new TreeSet<>(); for (java.lang.reflect.Method m : shadowOf(web()).getJavascriptInterface("OrehPhone").getClass().getMethods()) if (m.isAnnotationPresent(JavascriptInterface.class)) n.add(m.getName()); return String.join(" ", n); }

  @Test public void 켜면_대문이_열린다() { onlyHub("대문이 없는 앱이다. 대신 '하나만_켜면_그_게임이_열린다'가 본다"); opened("hub", "지켜낸 사람들"); assertEquals("awake buzz checking drop home keep kept share status", bridge()); }

  @Test public void 하나만_켜면_그_게임이_열린다() throws Exception {
    onlyOne("모두 담은 앱이다. 대신 '켜면_대문이_열린다'가 본다"); opened(one, GAMES.split(" ")[one.charAt(1) - '1'] + (test ? " 시험" : "")); assertEquals("들자마자 그 게임의 방향", one.equals("g2") ? ActivityInfo.SCREEN_ORIENTATION_PORTRAIT : ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE, a.getRequestedOrientation());
    assertEquals("다리에 '게임 고르는 화면으로'가 없어야 게임이 '게임 고르기'를 띄우지 않는다", "awake buzz checking drop keep kept share status", bridge());
    assertEquals("발열 점검 단추는 시험 앱에만", test ? 200 : 404, get(one + "/trial.js").getStatusCode()); try (java.util.Scanner s = new java.util.Scanner(get(one + "/index.html").getData(), "UTF-8").useDelimiter("\\A")) { assertEquals(test, s.next().contains("./trial.js")); }
  }

  @Test public void 하나만_다른_쪽으로는_가지_않는다() {
    onlyOne("모두 담은 앱은 게임을 오가야 한다. 대신 '게임을_오가면_앞_화면을_버린다'가 본다"); WebView v = web(); String was = at();
    for (String p : new String[] {"hub", "g1", "g2", "g3"}) if (!p.equals(one)) for (String q : new String[] {"/index.html", "/", "/index.html?check=10&next=" + one}) { assertTrue(p, v.getWebViewClient().shouldOverrideUrlLoading(v, ask(ROOT + p + q, true))); idle(); assertSame("그대로 있다", v, web()); assertEquals(was, at()); }
    a.home(); idle(); assertNotSame(v, web()); assertEquals(was, last()); Bundle b = new Bundle(); b.putString("at", ROOT + "hub/index.html"); ActivityController<MainActivity> again = Robolectric.buildActivity(MainActivity.class).create(b).start().resume(); assertEquals("대문 주소가 남아 있어도 그 게임으로", was, shadowOf((WebView) in(again.get(), "web")).getLastLoadedUrl()); again.pause().stop().destroy();
  }

  @Test public void 앱_안의_파일로_대답한다() throws Exception {
    String g = one == null ? "g1" : one;
    for (String p : one == null ? new String[] {"hub/index.html", "g1/index.html", "g2/index.html", "g3/index.html", "g1/js/main.js", "g3/js/main.js"} : new String[] {g + "/index.html", g + "/js/main.js"}) { WebResourceResponse r = get(p); assertEquals(p, 200, r.getStatusCode()); assertTrue(p, r.getData().read() > 0); }
    assertEquals("text/javascript", get(g + "/js/main.js").getMimeType()); assertEquals("text/html", get(g + "/index.html").getMimeType()); assertEquals("utf-8", get(g + "/index.html").getEncoding());
    try (java.util.Scanner s = new java.util.Scanner(a.getAssets().open("same.txt"), "UTF-8")) { String l = s.hasNextLine() ? s.nextLine() : ""; if (l.isEmpty() && one != null) System.out.println("\n건너뜀: '한 벌만 담은 파일도 제 이름으로 열린다'는 보지 않는다. 이 게임 안에는 똑같은 파일이 없어 한 벌만 담은 것이 없다"); else assertEquals("한 벌만 담은 파일도 제 이름으로 열린다", 200, get(l.split("\t")[0]).getStatusCode()); }
    if (one != null) for (String p : new String[] {"hub", "g1", "g2", "g3"}) if (!p.equals(one)) { assertEquals("다른 쪽은 담기지 않았다 " + p, 404, get(p + "/index.html").getStatusCode()); assertEquals(404, get(p + "/js/main.js").getStatusCode()); }
    assertEquals(404, get(g + "/none.js").getStatusCode()); assertEquals(404, get(g + "/../../etc/hosts").getStatusCode()); assertEquals(404, web().getWebViewClient().shouldInterceptRequest(web(), ask("https://example.com/a.js", false)).getStatusCode());
  }

  @Test public void 게임을_오가면_앞_화면을_버린다() {
    onlyHub("오갈 다른 게임이 없는 앱이다. 대신 '하나만_다른_쪽으로는_가지_않는다'가 본다"); WebView hub = web(); to("g1/index.html"); assertNotSame(hub, web()); assertTrue("앞 화면을 버렸다", shadowOf(hub).wasDestroyCalled()); assertTrue(shadowOf(web()).getLastLoadedUrl().endsWith("/g1/index.html"));
    assertEquals(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE, a.getRequestedOrientation()); to("g2/index.html?check=10&next=g3"); assertEquals(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT, a.getRequestedOrientation()); assertTrue(at().endsWith("next=g3"));
    for (int i = 0; i < 12; i++) to((i % 2 == 0 ? "g3" : "g1") + "/index.html"); assertEquals("화면은 늘 하나뿐", 1, ((android.view.ViewGroup) in(a, "frame")).getChildCount());
  }

  /** 게임이 스스로를 다시 여는 것(여덟 판마다, 점검을 시작하거나 마칠 때): 화면을 새로 만들고, 이어 갈 자리를 적은 보따리를 그 화면의 첫 글에 심는다 */
  @Test public void 스스로를_다시_열면_새_화면에서_잇는다() throws Exception {
    if (one == null) to("g1/index.html"); String g = one == null ? "g1" : one, u = ROOT + g + "/index.html?check=30&first=1"; WebView v = web(); java.util.function.Consumer<String> again = x -> { assertTrue("같은 화면에서 다시 읽지 않는다", web().getWebViewClient().shouldOverrideUrlLoading(web(), ask(x, true))); idle(); };
    java.util.function.Supplier<String> first = () -> { WebResourceResponse r = web().getWebViewClient().shouldInterceptRequest(web(), ask(last(), true)); assertEquals(200, r.getStatusCode()); try (java.util.Scanner s = new java.util.Scanner(r.getData(), "UTF-8").useDelimiter("\\A")) { return s.next(); } };
    String plain = first.get(); assertFalse(plain.contains("setItem"));
    again.accept(u); assertSame("떠나는 쪽의 대답을 기다린다", v, web()); answer("{\"oreh.again\":\"{\\\"p\\\":\\\"</script>\\\"}\"}"); assertNotSame(v, web()); assertTrue("앞 화면을 버렸다", shadowOf(v).wasDestroyCalled()); assertEquals("점검 시작 같은 주소의 꼬리도 그대로", u, last()); assertEquals(1, frame().getChildCount());
    String t = first.get(); assertTrue("보따리가 머리의 맨 앞에 있다", t.startsWith("<script>(function(o){", t.indexOf("<head>") + 6)); assertTrue(t.contains("{\"oreh.again\":\"{\\\"p\\\":\\\"\\u003C/script>\\\"}\"}")); assertEquals("보따리 말고는 그대로", plain, t.replaceFirst("<script>\\(function\\(o\\).*?</script>", "")); assertEquals("한 번만 심는다", plain, first.get());
    v = web(); again.accept(u); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(2_100)); assertNotSame("대답이 없어도 2초 뒤에는 연다", v, web()); assertEquals(plain, first.get()); assertEquals("우리가 닫은 것은 죽은 것으로 세지 않는다", 0, a.gone());
    v = web(); again.accept(u); c.pause(); answer("{\"k\":\"v\"}"); assertNull("뒤로 가 있으면 돌아올 때까지 열지 않는다", web()); c.resume(); idle(); assertEquals(u, last()); assertTrue(first.get().contains("{\"k\":\"v\"}"));
    v = web(); again.accept(u); a.home(); idle(); WebView home = web(); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofSeconds(6)); assertSame("그 사이에 첫 화면으로 갔으면 거기 있는다", home, web()); assertEquals(plain, one == null ? plain : first.get());
  }

  @Test public void 접고_펴도_창이_그대로다() {
    if (one == null) to("g1/index.html"); int narrow = "g2".equals(one) ? ActivityInfo.SCREEN_ORIENTATION_PORTRAIT : ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE; WebView g1 = web(); Configuration k = new Configuration(a.getResources().getConfiguration());
    for (int i = 0; i < 6; i++) { boolean wide = i % 2 == 0; k.smallestScreenWidthDp = wide ? 752 : 360; k.screenWidthDp = wide ? 835 : 840; k.screenHeightDp = wide ? 752 : 360; k.orientation = Configuration.ORIENTATION_LANDSCAPE; c.configurationChange(k); idle();
      assertSame("창과 화면이 살아 있다", a, c.get()); assertSame(g1, web()); assertEquals(wide ? ActivityInfo.SCREEN_ORIENTATION_USER : narrow, a.getRequestedOrientation()); }
  }

  @Test public void 뒤로_갔다_와도_이어진다() {
    String g = one == null ? "g3" : one; if (one == null) to("g3/index.html"); WebView g3 = web(); for (int i = 0; i < 4; i++) { c.pause(); assertTrue(shadowOf(g3).wasOnPauseCalled()); c.stop(); c.restart().start().resume(); idle(); } assertSame(g3, web());
    Bundle b = new Bundle(); c.saveInstanceState(b); ActivityController<MainActivity> again = Robolectric.buildActivity(MainActivity.class).create(b).start().resume(); assertTrue("전화기가 앱을 닫았다가 열면 같은 게임으로", shadowOf((WebView) in(again.get(), "web")).getLastLoadedUrl().endsWith("/" + g + "/index.html")); again.pause().stop().destroy();
  }

  @Test public void 화면_과정이_죽어도_앱은_산다() {
    onlyHub("두 번 죽으면 갈 대문이 없는 앱이다. 대신 '하나만_화면_과정이_죽어도_그_게임으로'가 본다"); to("g2/index.html?check=10&next=g3"); WebView one = web(); assertTrue(one.getWebViewClient().onRenderProcessGone(one, died(true))); idle(); assertNotSame(one, web()); assertTrue(shadowOf(one).wasDestroyCalled());
    String u = shadowOf(web()).getLastLoadedUrl(); assertTrue("점검 시작은 다시 하지 않는다 " + u, u.endsWith("/g2/index.html?q=low")); assertEquals(1, a.gone()); WebView two = web(); two.getWebViewClient().onRenderProcessGone(two, died(false)); idle(); assertTrue("1분 안에 또 죽으면 대문으로", shadowOf(web()).getLastLoadedUrl().endsWith("/hub/index.html")); assertFalse(a.isFinishing());
    to("g1/index.html"); c.pause().stop(); WebView bg = web(); bg.getWebViewClient().onRenderProcessGone(bg, died(false)); idle(); assertNull("뒤에 있는 동안에는 다시 열지 않는다", web()); c.restart().start().resume(); idle(); String v = shadowOf(web()).getLastLoadedUrl(); assertTrue("뒤에 있을 때 비운 것은 품질을 낮추지 않는다 " + v, v.endsWith("/g1/index.html"));
  }

  @Test public void 하나만_화면_과정이_죽어도_그_게임으로() {
    onlyOne("모두 담은 앱이다. 대신 '화면_과정이_죽어도_앱은_산다'가 본다"); String first = ROOT + one + "/index.html"; web().getWebViewClient().onPageStarted(web(), first + "?check=30&first=1", null);
    die(true); assertEquals("그 게임을 가볍게 다시 연다. 주소에 남아 있던 점검은 다시 시작하지 않는다", first + "?q=low", last()); assertEquals(1, a.gone());
    die(false); assertEquals("1분 안에 또 죽으면 그 게임의 첫 화면을 가볍게", first + "?q=low", last()); assertEquals(2, a.gone());
    die(false); assertNull("세 번 이어서 죽으면 저절로 다시 열지 않는다", web()); assertEquals("글 한 장만 있다", 1, frame().getChildCount()); assertFalse(a.isFinishing()); TextView t = (TextView) frame().getChildAt(0); assertTrue(t.getText().toString().contains("화면을 눌러 주세요"));
    c.pause().stop(); c.restart().start().resume(); idle(); assertTrue(t.performClick()); idle(); assertEquals("누르면 다시 연다", first + "?q=low", last()); assertEquals(1, frame().getChildCount());
    shadowOf(Looper.getMainLooper()).idleFor(Duration.ofSeconds(61)); die(true); assertEquals("1분이 지나면 처음부터 다시 센다", first + "?q=low", last());
    c.pause().stop(); die(false); assertNull("뒤에 있는 동안에는 다시 열지 않는다", web()); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofHours(1)); assertNull(web()); assertEquals(0, frame().getChildCount()); c.restart().start().resume(); idle(); assertEquals("앞으로 돌아오면 품질을 낮추지 않고 연다", first, last()); assertEquals(1, frame().getChildCount()); assertFalse("새 화면은 깨어 있다", shadowOf(web()).wasOnPauseCalled()); assertEquals(4, a.gone());
    a.awake(true); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMinutes(40)); assertTrue("점검하는 동안에는 화면을 켜 둔다", lit()); die(true); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMinutes(9)); assertTrue(lit()); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMinutes(2)); assertFalse("점검하다 게임이 죽으면 10분 뒤에는 화면이 꺼질 수 있다", lit());
  }

  @SuppressWarnings("deprecation") @Test public void 하나만_뒤로_가기() {
    onlyOne("모두 담은 앱이다. 대신 '뒤로_가기'가 본다"); String first = ROOT + one + "/index.html";
    a.onBackPressed(); idle(); assertEquals(MainActivity.WHERE, shadowOf(web()).getLastEvaluatedJavascript()); answer("\"shut\""); assertNull("제목 위에 열린 것만 닫았다", ShadowDialog.getLatestDialog()); assertFalse(shadowOf(a).isTaskMovedToBack());
    a.onBackPressed(); idle(); answer("\"title\""); assertTrue("제목에서 뒤로 가면 대문에서처럼 앱을 뒤로 보낸다", shadowOf(a).isTaskMovedToBack()); assertNull(ShadowDialog.getLatestDialog()); assertFalse("닫지는 않는다", a.isFinishing()); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofSeconds(2)); assertNull("대답을 들었으면 창이 뒤늦게 뜨지 않는다", ShadowDialog.getLatestDialog());
    forget(web()); a.onBackPressed(); idle(); answer("\"ask\""); assertTrue(pop().isShowing()); assertEquals("싸움이 없으면 싸움 이야기를 하지 않는다", "지난 싸움까지의 기록은 저장되어 있습니다.", said()); assertTrue("창이 떠 있는 동안 게임은 멈춘다", shadowOf(web()).wasOnPauseCalled()); assertFalse(shadowOf(web()).wasOnResumeCalled()); pop().getButton(AlertDialog.BUTTON_POSITIVE).performClick(); idle(); assertTrue("계속하기는 게임을 깨운다", shadowOf(web()).wasOnResumeCalled());
    a.onBackPressed(); idle(); answer("\"check\""); assertEquals("점검하는 중입니다", String.valueOf(shadowOf(pop()).getTitle())); assertTrue(said(), said().contains("그때까지 적은 것만 남습니다") && !said().contains("싸움")); pop().getButton(AlertDialog.BUTTON_POSITIVE).performClick(); idle();
    a.onBackPressed(); idle(); answer("\"play\""); AlertDialog d = pop(); assertTrue(d.isShowing()); assertTrue(said(), said().contains("처음부터 다시 하게 됩니다")); String b = d.getButton(AlertDialog.BUTTON_POSITIVE).getText() + "/" + d.getButton(AlertDialog.BUTTON_NEUTRAL).getText() + "/" + d.getButton(AlertDialog.BUTTON_NEGATIVE).getText(); assertEquals("'게임 고르기'가 없다", "계속하기/첫 화면으로/끝내기", b);
    WebView v = web(); d.getButton(AlertDialog.BUTTON_POSITIVE).performClick(); idle(); assertFalse(d.isShowing()); assertSame(v, web()); a.onBackPressed(); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(700)); d = (AlertDialog) ShadowDialog.getLatestDialog(); assertTrue("게임이 대답하지 못해도 빠져나갈 창이 뜬다", d.isShowing()); answer("\"title\""); assertTrue("늦은 대답은 듣지 않는다", d.isShowing());
    a.awake(true); d.getButton(AlertDialog.BUTTON_NEUTRAL).performClick(); idle(); assertNotSame(v, web()); assertTrue("앞의 화면을 버렸다", shadowOf(v).wasDestroyCalled()); assertEquals(1, frame().getChildCount()); assertEquals("그 게임의 첫 화면을 새로 연다", first, last()); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMinutes(11)); assertFalse("점검하다 첫 화면으로 나오면 10분 뒤에는 화면이 꺼질 수 있다", lit()); a.onBackPressed(); idle(); answer("null"); ((AlertDialog) ShadowDialog.getLatestDialog()).getButton(AlertDialog.BUTTON_NEGATIVE).performClick(); idle(); assertTrue("끝내기", a.isFinishing());
  }

  @SuppressWarnings("deprecation") @Test public void 뒤로_가기() {
    onlyHub("대문이 없는 앱이다. 대신 '하나만_뒤로_가기'가 본다"); to("g1/index.html"); a.onBackPressed(); idle(); AlertDialog d = (AlertDialog) ShadowDialog.getLatestDialog(); assertTrue(d.isShowing()); d.getButton(AlertDialog.BUTTON_POSITIVE).performClick(); idle(); assertFalse(d.isShowing()); assertTrue(at().contains("/g1/"));
    a.onBackPressed(); idle(); d = (AlertDialog) ShadowDialog.getLatestDialog(); d.getButton(AlertDialog.BUTTON_NEUTRAL).performClick(); idle(); assertTrue("게임 고르기", at().endsWith("/hub/index.html")); a.onBackPressed(); idle(); answer("false"); assertTrue(shadowOf(a).isTaskMovedToBack()); assertFalse("대문에서 뒤로 가면 닫지 않고 뒤로 보낸다", a.isFinishing());
    to("g3/index.html"); a.onBackPressed(); idle(); ((AlertDialog) ShadowDialog.getLatestDialog()).getButton(AlertDialog.BUTTON_NEGATIVE).performClick(); idle(); assertTrue("끝내기", a.isFinishing());
  }

  @Test public void 전화기의_사정을_읽는다() throws Exception {
    Phone p = (Phone) in(a, "phone"); android.os.Handler h = (android.os.Handler) in(p, "back"); Intent b = new Intent(Intent.ACTION_BATTERY_CHANGED); b.putExtra("temperature", 384); b.putExtra("level", 77); b.putExtra("scale", 100); a.sendStickyBroadcast(b);
    shadowOf(h.getLooper()).idleFor(Duration.ofSeconds(11)); JSONObject o = new JSONObject(p.status()); assertFalse(o.toString(), o.has("oops")); assertEquals(38.4, o.getDouble("temp"), .01); assertEquals(77, o.getInt("level")); assertTrue(o.has("avail") && o.has("pss") && o.has("gfx") && o.has("thermal")); System.out.println("상태 " + o);
    p.error("시험"); p.awake(true); p.checking(true); idle(); p.share("결과"); idle(); Intent s = shadowOf(a).getNextStartedActivity(); assertEquals(Intent.ACTION_CHOOSER, s.getAction()); assertEquals("「" + a.getApplicationInfo().loadLabel(a.getPackageManager()) + "」 점검 결과", ((Intent) s.getParcelableExtra(Intent.EXTRA_INTENT)).getStringExtra(Intent.EXTRA_SUBJECT));
    if (one == null) { to("g1/index.html"); ((Phone.WithHub) p).home(); idle(); assertTrue(at().endsWith("/hub/index.html")); }
    a.awake(false); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMinutes(11)); assertEquals("10분 동안 손대지 않으면 화면이 꺼질 수 있다", 0, a.getWindow().getAttributes().flags & WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
  }

  /** 저장: 게임이 적은 것은 그 자리에서 앱 쪽에도 남는다. 지운 것은 지워지고, 앱을 통째로 새로 켜도 글자 하나 다르지 않게 읽힌다 */
  @Test public void 기록을_앱_쪽에도_적는다() throws Exception {
    Phone p = (Phone) in(a, "phone"); assertEquals("처음에는 비어 있다", "{}", p.kept()); String v = "{\"이름\":\"가나다\",\"글\":\"첫 줄\\n둘째 \\\"줄\\\" \u2028 </script>\"}";
    p.keep("기록", "옛것"); p.keep("기록", v); p.keep("oreh.kept", "1"); p.keep("지울 것", "x"); p.drop("지울 것"); p.drop("없던 것"); JSONObject o = new JSONObject(p.kept()); assertEquals(o.toString(), 2, o.length()); assertEquals(v, o.getString("기록"));
    c.pause().stop().destroy(); ActivityController<MainActivity> again = Robolectric.buildActivity(MainActivity.class).create().start().resume(); assertEquals("앱을 새로 켜도 남아 있다", v, new JSONObject(((Phone) in(again.get(), "phone")).kept()).getString("기록")); again.pause().stop().destroy();
  }

  /** 알림창 따위가 덮으면 게임을 세운다. 켜고 나서 아직 한 번도 손대지 않았을 때와 점검하는 동안에는 세우지 않는다 */
  @Test public void 덮이면_멈춘다() {
    WebView v = web(); Runnable cover = () -> { c.windowFocusChanged(false); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofSeconds(1)); }; forget(v); cover.run(); assertFalse("처음 켤 때 안드로이드가 띄우는 안내가 덮은 것이면 그대로 읽어 들인다", shadowOf(v).wasOnPauseCalled()); c.windowFocusChanged(true); idle();
    long t = android.os.SystemClock.uptimeMillis(); frame().dispatchTouchEvent(android.view.MotionEvent.obtain(t, t, android.view.MotionEvent.ACTION_DOWN, 5, 5, 0)); forget(v); c.windowFocusChanged(false); idle(); c.windowFocusChanged(true); shadowOf(Looper.getMainLooper()).idleFor(Duration.ofSeconds(1)); assertFalse("스치듯 덮였다 걷히면 세우지 않는다", shadowOf(v).wasOnPauseCalled());
    forget(v); cover.run(); assertTrue("덮이면 선다", shadowOf(v).wasOnPauseCalled()); assertFalse(shadowOf(v).wasOnResumeCalled()); c.windowFocusChanged(true); idle(); assertTrue("걷히면 깬다", shadowOf(v).wasOnResumeCalled());
    a.awake(true); forget(v); cover.run(); assertFalse("점검하는 동안에는 덮여도 세우지 않는다", shadowOf(v).wasOnPauseCalled()); c.windowFocusChanged(true); idle(); a.awake(false);
    forget(v); cover.run(); assertTrue(shadowOf(v).wasOnPauseCalled()); assertFalse(shadowOf(v).wasOnResumeCalled()); a.onMultiWindowModeChanged(true, a.getResources().getConfiguration()); idle(); assertTrue("덮인 채로 화면을 나누면 깬다: 옆 앱을 쓰는 동안에도 이어 간다", shadowOf(v).wasOnResumeCalled()); c.windowFocusChanged(true); idle();
    forget(v); int o = a.getRequestedOrientation(); cover.run(); a.onMultiWindowModeChanged(false, a.getResources().getConfiguration()); idle(); assertFalse("나누기를 그만두는 것만으로는 깨우지 않는다", shadowOf(v).wasOnResumeCalled()); assertEquals(o, a.getRequestedOrientation()); c.windowFocusChanged(true); idle();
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
