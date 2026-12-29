package com.orehoreh.keepers;

import android.app.ActivityManager;
import android.app.ApplicationExitInfo;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.os.BatteryManager;
import android.os.Build;
import android.os.Debug;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.PowerManager;
import android.os.Process;
import android.webkit.JavascriptInterface;
import java.util.List;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * 전화기의 사정(온도, 배터리, 남은 메모리)을 게임에 알려 주는 다리. 게임 쪽에서는 window.OrehPhone 이다.
 * 게임의 shared/pace.js 가 5초마다 status() 를 읽어 뜨거워지면 그리는 양을 줄이고, shared/check.js 가 '내 전화기로 점검하기'의 표를 만든다.
 * 재는 일은 뒤쪽 실에서 10초에 한 번만 하고, 게임이 물으면 마지막으로 잰 것을 바로 준다. 밖으로 보내는 것은 없다.
 */
final class Phone {
  private static final int MB = 1048576;
  private final MainActivity app; private final Handler back; private final ActivityManager am; private final PowerManager pm;
  private volatile String now = "{}"; private volatile boolean on; private volatile boolean checking;
  private int errors; private final java.util.ArrayDeque<String> notes = new java.util.ArrayDeque<>(); private JSONObject last;

  Phone(MainActivity app) {
    this.app = app; am = (ActivityManager) app.getSystemService(Context.ACTIVITY_SERVICE); pm = (PowerManager) app.getSystemService(Context.POWER_SERVICE);
    HandlerThread t = new HandlerThread("phone", Process.THREAD_PRIORITY_BACKGROUND); t.start(); back = new Handler(t.getLooper());
  }

  private final Runnable look = new Runnable() { @Override public void run() { back.removeCallbacks(this); now = read(); if (on) back.postDelayed(this, 10_000); } };
  void watch(boolean on) { this.on = on; back.removeCallbacks(look); if (on) back.post(look); }
  void close() { on = false; back.removeCallbacks(look); back.getLooper().quitSafely(); }
  boolean busy() { return checking; }

  /** 화면 안에서 난 오류. 점검 결과에 몇 개였는지와 마지막 몇 줄을 함께 적는다 */
  synchronized void error(String line) { errors++; if (notes.size() >= 4) notes.removeFirst(); notes.addLast(line.length() > 180 ? line.substring(0, 180) : line); }

  private String read() {
    JSONObject o = new JSONObject();
    try {
      Intent b = app.registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
      if (b != null) {
        int t = b.getIntExtra(BatteryManager.EXTRA_TEMPERATURE, 0), l = b.getIntExtra(BatteryManager.EXTRA_LEVEL, 0), s = b.getIntExtra(BatteryManager.EXTRA_SCALE, 100);
        o.put("temp", t / 10.0); o.put("level", s > 0 ? Math.round(l * 100f / s) : l); o.put("plug", b.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) != 0);
      }
      if (Build.VERSION.SDK_INT >= 29) o.put("thermal", pm.getCurrentThermalStatus());
      if (Build.VERSION.SDK_INT >= 30) { float h = pm.getThermalHeadroom(10); if (!Float.isNaN(h) && !Float.isInfinite(h)) o.put("room", Math.round(h * 100) / 100.0); }
      ActivityManager.MemoryInfo m = new ActivityManager.MemoryInfo(); am.getMemoryInfo(m); o.put("avail", m.availMem / MB); o.put("total", m.totalMem / MB); o.put("low", m.lowMemory);
      Debug.MemoryInfo d = new Debug.MemoryInfo(); Debug.getMemoryInfo(d); o.put("pss", d.getTotalPss() / 1024); o.put("gfx", kb(d.getMemoryStat("summary.graphics")) / 1024);
      o.put("model", Build.MODEL); o.put("sdk", Build.VERSION.SDK_INT); o.put("web", app.engine()); o.put("gone", app.gone());
      synchronized (this) { o.put("err", errors); if (!notes.isEmpty()) o.put("errs", new JSONArray(notes)); }
      if (last == null) last = before(); if (last.length() > 0) o.put("exit", last);
    } catch (JSONException | RuntimeException e) { try { o.put("oops", String.valueOf(e)); } catch (JSONException ignored) { } }
    return o.toString();
  }
  private static int kb(String s) { try { return s == null ? 0 : Integer.parseInt(s); } catch (NumberFormatException e) { return 0; } }

  /** 지난번에 앱이 왜 닫혔는가. 메모리가 모자라 꺼졌다면 여기에 남는다(안드로이드 11부터) */
  private JSONObject before() throws JSONException {
    JSONObject o = new JSONObject(); if (Build.VERSION.SDK_INT < 30) return o;
    List<ApplicationExitInfo> all = am.getHistoricalProcessExitReasons(null, 0, 1); if (all.isEmpty()) return o;
    ApplicationExitInfo e = all.get(0); int r = e.getReason(); String why = r == ApplicationExitInfo.REASON_LOW_MEMORY ? "메모리 부족" : r == ApplicationExitInfo.REASON_CRASH || r == ApplicationExitInfo.REASON_CRASH_NATIVE ? "앱 오류"
        : r == ApplicationExitInfo.REASON_ANR ? "응답 없음" : r == ApplicationExitInfo.REASON_EXCESSIVE_RESOURCE_USAGE ? "자원을 너무 씀" : r == ApplicationExitInfo.REASON_SIGNALED ? "시스템이 닫음" : null;
    if (why == null) return o;                                                                       // 손으로 닫은 것은 적지 않는다
    o.put("why", why); o.put("code", r); o.put("status", e.getStatus()); o.put("front", e.getImportance() <= ActivityManager.RunningAppProcessInfo.IMPORTANCE_VISIBLE); o.put("rss", e.getRss() / 1024); o.put("at", e.getTimestamp());
    String d = e.getDescription(); if (d != null) o.put("desc", d.length() > 120 ? d.substring(0, 120) : d); return o;
  }

  // ── 게임이 부르는 것
  @JavascriptInterface public String status() { return now; }
  /** 점검하는 동안은 손을 대지 않아도 화면이 꺼지지 않는다 */
  @JavascriptInterface public void awake(boolean on) { app.runOnUiThread(() -> app.awake(on)); }
  @JavascriptInterface public void checking(boolean on) { checking = on; back.post(look); }
  /** 점검 결과를 문자나 메신저로 보내는 창 */
  @JavascriptInterface public void share(String text) { app.runOnUiThread(() -> app.share(text)); }
  /** 게임 고르는 화면으로 */
  @JavascriptInterface public void home() { app.runOnUiThread(app::home); }
}
