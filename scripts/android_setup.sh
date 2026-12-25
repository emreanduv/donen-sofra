#!/usr/bin/env bash
# Capacitor Android projesini oyuna göre ayarlar: ikon, dikey ekran, imza, sürüm, ekran uyanık, ses koruyucu.
set -euo pipefail
bash araclar/tanimsiz-denetimi.sh www || { echo "::error::Tanımsız isim var"; exit 1; }
A=android/app; M=$A/src/main
# İkon (her yoğunluk, kare ve yuvarlak)
python3 - <<'PY'
from PIL import Image, ImageDraw
import os,shutil
src=Image.open("resources/icon-1024.png").convert("RGBA")
R="android/app/src/main/res"
shutil.rmtree(f"{R}/mipmap-anydpi-v26",ignore_errors=True)
for d,s in {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}.items():
    os.makedirs(f"{R}/mipmap-{d}",exist_ok=True)
    for f in os.listdir(f"{R}/mipmap-{d}"): os.remove(f"{R}/mipmap-{d}/{f}")
    im=src.resize((s,s),Image.LANCZOS); im.save(f"{R}/mipmap-{d}/ic_launcher.png")
    m=Image.new("L",(s,s),0); ImageDraw.Draw(m).ellipse((0,0,s-1,s-1),fill=255)
    r=im.copy(); r.putalpha(m); r.save(f"{R}/mipmap-{d}/ic_launcher_round.png")
print("✓ ikonlar")
PY
# Dikey ekran
sed -i 's/android:name=".MainActivity"/android:name=".MainActivity"\n            android:screenOrientation="portrait"/' $M/AndroidManifest.xml
grep -q 'allowBackup="true"' $M/AndroidManifest.xml
# İmza + sürüm
python3 - <<'PY'
p="android/app/build.gradle";s=open(p).read()
s=s.replace('versionCode 1','versionCode((System.getenv("VERSION_CODE") ?: "1") as Integer)')
s=s.replace('versionName "1.0"','versionName(System.getenv("VERSION_NAME") ?: "1.0")')
sign='''    signingConfigs {
        release {
            if (System.getenv("ANDROID_KEYSTORE_PATH")) {
                storeFile file(System.getenv("ANDROID_KEYSTORE_PATH"))
                storePassword System.getenv("ANDROID_KEYSTORE_PASSWORD")
                keyAlias System.getenv("ANDROID_KEY_ALIAS")
                keyPassword System.getenv("ANDROID_KEYSTORE_PASSWORD")
            }
        }
    }
    buildTypes {'''
s=s.replace("    buildTypes {",sign,1)
s=s.replace("        release {\n            minifyEnabled false","        release {\n            if (System.getenv(\"ANDROID_KEYSTORE_PATH\")) { signingConfig signingConfigs.release }\n            minifyEnabled false",1)
assert 'VERSION_CODE' in s and 'signingConfig signingConfigs.release' in s, s
open(p,"w").write(s)
PY
# Ekran uyanık + ses koruyucu
J=$(find $M/java -name MainActivity.java)
cat > "$J" <<'JAVA'
package com.anduv.donensofra;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    // Ekran uyanık kalsın (G75)
    @Override
    public void onCreate(android.os.Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        geriTusuKur();
    }

    // GERİ TUŞU (Mr. Anduv! standardı G158, Testers Community Ara 2026): geri tuşu oyunu birden kapatmaz.
    // Oyun window.mrGeri() ile karar verir (menüde geri, oyunda mola, ana ekranda "Çıkılsın mı?"); 'cik' ya da işlev yoksa kapanır.
    private void geriTusuKur() {
        try {
            final android.webkit.WebView w = getBridge().getWebView();
            w.addJavascriptInterface(new Object() {
                @android.webkit.JavascriptInterface public void cik() { runOnUiThread(() -> finish()); }
            }, "MrAndroid");
            getOnBackPressedDispatcher().addCallback(this, new androidx.activity.OnBackPressedCallback(true) {
                @Override public void handleOnBackPressed() {
                    w.evaluateJavascript("(window.mrGeri?window.mrGeri():'cik')", (r) -> { if (r == null || r.contains("cik")) finish(); });
                }
            });
        } catch (Exception e) { }
    }
    // Ses koruyucu (G90): uygulamaya dönünce web sesini uyandır
    @Override
    public void onResume() {
        super.onResume();
        try {
            if (getBridge() != null && getBridge().getWebView() != null) {
                final android.webkit.WebView w = getBridge().getWebView();
                // Dışarıda müzik (Spotify, YouTube) çalıyor mu? Oyun müziği kısılır, karışarak çalar
                final android.media.AudioManager am = (android.media.AudioManager) getSystemService(android.content.Context.AUDIO_SERVICE);
                final String dis = (am != null && am.isMusicActive()) ? "true" : "false";
                w.postDelayed(() -> w.evaluateJavascript("window.sesKurtarDisSes&&window.sesKurtarDisSes(" + dis + ")", null), 300);
                w.onResume();
                w.resumeTimers();
                w.postDelayed(() -> w.evaluateJavascript("window.sesKurtar&&window.sesKurtar()", null), 250);
                w.postDelayed(() -> w.evaluateJavascript("window.sesKurtar&&window.sesKurtar()", null), 1000);
            }
        } catch (Exception e) { }
    }
}
JAVA
grep -q 'window.sesKurtar' "$J" && grep -q FLAG_KEEP_SCREEN_ON "$J" || { echo "::error::Ses koruyucu / ekran uyanık eksik"; exit 1; }
# Google Play otomatik koruma en az SDK 24 ister
sed -i -E 's/minSdkVersion *= *[0-9]+/minSdkVersion = 24/' android/variables.gradle
grep -q 'minSdkVersion = 24' android/variables.gradle || { echo "::error::minSdkVersion 24 yapılamadı"; exit 1; }
# Google Play en düşük hedef API 36 ister (Capacitor 7 varsayılanı 35); iOS'a dokunmadan yalnız Android yükseltilir
sed -i -E 's/compileSdkVersion *= *[0-9]+/compileSdkVersion = 36/; s/targetSdkVersion *= *[0-9]+/targetSdkVersion = 36/' android/variables.gradle
sed -i -E "s#com.android.tools.build:gradle:[0-9.]+#com.android.tools.build:gradle:8.13.0#" android/build.gradle
sed -i -E 's#distributionUrl=.*#distributionUrl=https\\://services.gradle.org/distributions/gradle-8.13-all.zip#' android/gradle/wrapper/gradle-wrapper.properties
grep -q 'targetSdkVersion = 36' android/variables.gradle && grep -q 'gradle:8.13.0' android/build.gradle || { echo "::error::SDK 36 / AGP 8.13 yapılamadı"; exit 1; }
echo "✓ Android ayarlandı"
