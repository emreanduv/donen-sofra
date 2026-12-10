#!/usr/bin/env bash
# Capacitor iOS projesini oyuna göre ayarlar: ikon, dikey ekran, iPhone, şifreleme beyanı.
set -euo pipefail
# Tanımsız isim (10 Aralık 2026; Malazgirt dersi: silinen bir tanım 696 bölümü açılmaz yapmıştı): varsa derleme durur
bash araclar/tanimsiz-denetimi.sh www || { echo "::error::Tanımsız isim var (araclar/tanimsiz-denetimi.sh)"; exit 1; }
PL=ios/App/App/Info.plist
PB=/usr/libexec/PlistBuddy
cp resources/icon-1024.png ios/App/App/Assets.xcassets/AppIcon.appiconset/AppIcon-512@2x.png
$PB -c "Set :CFBundleDisplayName Dönen Sofra" "$PL" 2>/dev/null || $PB -c "Add :CFBundleDisplayName string Dönen Sofra" "$PL"
$PB -c "Delete :UISupportedInterfaceOrientations" "$PL" 2>/dev/null || true
$PB -c "Add :UISupportedInterfaceOrientations array" "$PL"
$PB -c "Add :UISupportedInterfaceOrientations:0 string UIInterfaceOrientationPortrait" "$PL"
$PB -c "Delete :UISupportedInterfaceOrientations~ipad" "$PL" 2>/dev/null || true
$PB -c "Delete :ITSAppUsesNonExemptEncryption" "$PL" 2>/dev/null || true
$PB -c "Add :ITSAppUsesNonExemptEncryption bool false" "$PL"
$PB -c "Delete :UIRequiresFullScreen" "$PL" 2>/dev/null || true
$PB -c "Add :UIRequiresFullScreen bool true" "$PL"
$PB -c "Delete :UIStatusBarHidden" "$PL" 2>/dev/null || true
$PB -c "Add :UIStatusBarHidden bool true" "$PL"
$PB -c "Delete :UIViewControllerBasedStatusBarAppearance" "$PL" 2>/dev/null || true
$PB -c "Add :UIViewControllerBasedStatusBarAppearance bool false" "$PL"

# Mr. Anduv! ses koruyucu (kaynak: emreanduv/kervan-yolu): arka plandan dönünce ses geri gelsin + ekran uyanık
AD=ios/App/App/AppDelegate.swift
if ! grep -q 'SesKoruyucu.shared.baslat' "$AD"; then
  python3 - "$AD" <<'PY'
import sys,re
p=sys.argv[1];s=open(p,encoding='utf-8').read()
i=s.index('didFinishLaunchingWithOptions'); j=s.index('return true',i)
s=s[:j]+'SesKoruyucu.shared.baslat() // ses koruyucu\n        application.isIdleTimerDisabled = true // ekran uyanık\n        '+s[j:]
open(p,'w',encoding='utf-8').write(s)
PY
  cat scripts/SesKoruyucu.swift.part >> "$AD"
fi
# Yayın kontrolü: üç parça da yerinde değilse derleme durur
grep -q 'ses-kurtarici.js' www/index.html && grep -q 'W.sesKurtar = later' www/ses-kurtarici.js && grep -q 'SesKoruyucu.shared.baslat' "$AD" && grep -q 'window.sesKurtar' "$AD" || { echo "::error::Ses koruyucu eksik"; exit 1; }
echo "✓ ses koruyucu (JS + iOS)"
