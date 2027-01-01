package com.orehoreh.keepers;

import android.app.ActivityManager;
import android.app.ApplicationExitInfo;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.SharedPreferences;
import android.os.BatteryManager;
import android.os.Build;
import android.os.Debug;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.PowerManager;
import android.os.VibrationAttributes;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.os.VibratorManager;
import android.os.Process;
import android.webkit.JavascriptInterface;
import java.util.List;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * 전화기의 사정(온도, 배터리, 남은 메모리)을 게임에 알려 주는 다리. 게임 쪽에서는 window.OrehPhone 이다.
 * 게임의 shared/pace.js 가 5초마다 status() 를 읽어 뜨거워지면 그리는 양을 줄이고, shared/check.js 가 '발열 점검'의 표를 만든다.
 * 재는 일은 뒤쪽 실에서 10초에 한 번만 하고, 게임이 물으면 마지막으로 잰 것을 바로 준다. 밖으로 보내는 것은 없다.
 */
class Phone {
  private static final int MB = 1048576;
  final MainActivity app; private final Handler back; private final ActivityManager am; private final PowerManager pm;
  private volatile String now = "{}"; private volatile boolean on; private volatile boolean checking;
  private int errors; private final java.util.ArrayDeque<String> notes = new java.util.ArrayDeque<>(); private JSONObject last;
  private final Vibrator vib; private final SharedPreferences kept;

  Phone(MainActivity app) {
    this.app = app; am = (ActivityManager) app.getSystemService(Context.ACTIVITY_SERVICE); pm = (PowerManager) app.getSystemService(Context.POWER_SERVICE);
    HandlerThread t = new HandlerThread("phone", Process.THREAD_PRIORITY_BACKGROUND); t.start(); back = new Handler(t.getLooper());
    vib = motor(app); kept = app.getSharedPreferences("kept", Context.MODE_PRIVATE);
  }

  @SuppressWarnings("deprecation")
  private static Vibrator motor(Context c) {
    try {
      if (Build.VERSION.SDK_INT >= 31) { VibratorManager m = (VibratorManager) c.getSystemService(Context.VIBRATOR_MANAGER_SERVICE); return m == null ? null : m.getDefaultVibrator(); }
      return (Vibrator) c.getSystemService(Context.VIBRATOR_SERVICE);
    } catch (RuntimeException e) { return null; }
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
    // 웹 화면을 그리던 과정의 끝도 이 앱의 이름으로 적힌다. 앱이 꺼지면 그 과정이 조금 더 늦게 닫혀 맨 앞에 오므로, 앱 과정의 것만 골라 본다
    ApplicationExitInfo e = null; for (ApplicationExitInfo x : am.getHistoricalProcessExitReasons(null, 0, 0)) if (app.getPackageName().equals(x.getProcessName())) { e = x; break; }
    if (e == null) return o; int r = e.getReason(); String why = r == ApplicationExitInfo.REASON_LOW_MEMORY ? "메모리 부족" : r == ApplicationExitInfo.REASON_CRASH || r == ApplicationExitInfo.REASON_CRASH_NATIVE ? "앱 오류"
        : r == ApplicationExitInfo.REASON_ANR ? "응답 없음" : r == ApplicationExitInfo.REASON_EXCESSIVE_RESOURCE_USAGE ? "자원을 너무 씀" : r == ApplicationExitInfo.REASON_SIGNALED ? "시스템이 닫음" : null;
    if (why == null) return o;                                                                       // 손으로 닫은 것은 적지 않는다
    o.put("why", why); o.put("code", r); o.put("status", e.getStatus()); o.put("front", e.getImportance() <= ActivityManager.RunningAppProcessInfo.IMPORTANCE_VISIBLE); o.put("rss", e.getRss() / 1024); o.put("at", e.getTimestamp());
    String d = e.getDescription(); if (d != null) o.put("desc", d.length() > 120 ? d.substring(0, 120) : d); return o;
  }

  // ── 게임이 부르는 것
  /** 저장: 웹 화면은 localStorage 에 적은 것을 5초에서 1분까지 모았다가 디스크에 적는다. 그 사이에 앱이 닫혀도 남게, 게임이 적는 대로 앱 쪽에도 곧바로 적는다(shared/kept.js). 앱이 뒤로 갈 때 안드로이드가 다 적기를 기다려 준다 */
  @JavascriptInterface public String kept() { return new JSONObject(kept.getAll()).toString(); }
  @JavascriptInterface public void keep(String k, String v) { kept.edit().putString(k, v).apply(); }
  @JavascriptInterface public void drop(String k) { kept.edit().remove(k).apply(); }
  @JavascriptInterface public String status() { return now; }
  /** 점검하는 동안은 손을 대지 않아도 화면이 꺼지지 않는다 */
  @JavascriptInterface public void awake(boolean on) { app.runOnUiThread(() -> app.awake(on)); }
  @JavascriptInterface public void checking(boolean on) { checking = on; back.post(look); }
  /** 점검 결과를 문자나 메신저로 보내는 창 */
  @JavascriptInterface public void share(String text) { app.runOnUiThread(() -> app.share(text)); }
  /**
   * 진동: 게임이 큰 순간(필살기)에 부른다. 무늬는 [[밀리초, 세기 0~255], …], 세기 0 은 쉼. 빈 무늬는 울리던 것을 멈춘다.
   * 한 번에 6초, 64마디까지만 받는다. 전화기의 진동(미디어) 설정을 따르므로 거기서 꺼 두면 울리지 않는다.
   */
  @JavascriptInterface public void buzz(String pattern) {
    try {
      if (vib == null || !vib.hasVibrator()) return;
      JSONArray a = new JSONArray(pattern == null ? "[]" : pattern); int n = Math.min(a.length(), 64); if (n == 0) { vib.cancel(); return; }
      long[] t = new long[n]; int[] s = new int[n]; long sum = 0; boolean any = false;
      for (int i = 0; i < n; i++) { JSONArray q = a.getJSONArray(i); t[i] = Math.max(0, Math.min(1500, q.getLong(0))); s[i] = Math.max(0, Math.min(255, q.getInt(1))); sum += t[i]; any |= s[i] > 0 && t[i] > 0; }
      if (!any || sum > 6000) return;
      VibrationEffect e = vib.hasAmplitudeControl() ? VibrationEffect.createWaveform(t, s, -1) : VibrationEffect.createWaveform(onOff(t, s), -1);
      if (Build.VERSION.SDK_INT >= 33) vib.vibrate(e, VibrationAttributes.createForUsage(VibrationAttributes.USAGE_MEDIA)); else vib.vibrate(e);
    } catch (JSONException | RuntimeException ignored) { }
  }
  /** 세기를 못 주는 전화기: 쉼과 울림을 번갈아 적은 무늬로 바꾼다(맨 앞은 쉼) */
  static long[] onOff(long[] t, int[] s) {
    java.util.ArrayList<Long> v = new java.util.ArrayList<>(); boolean on = false; long run = 0;
    for (int i = 0; i < t.length; i++) { boolean y = s[i] > 0; if (y == on) { run += t[i]; continue; } v.add(run); run = t[i]; on = y; }
    v.add(run); if (!on) v.remove(v.size() - 1);                                                     // 끝의 쉼은 뺀다
    long[] o = new long[v.size()]; for (int i = 0; i < o.length; i++) o[i] = v.get(i); return o;
  }

  /** 대문이 들어 있는 앱의 다리: 게임 고르는 화면으로 가는 길이 하나 더 있다. 게임은 이것이 있을 때만 '게임 고르기'를 띄우므로(shared/app.js), 게임 하나만 담은 앱에는 그 단추가 나오지 않는다 */
  static final class WithHub extends Phone {
    WithHub(MainActivity app) { super(app); }
    @JavascriptInterface public void home() { app.runOnUiThread(app::home); }
  }
}
