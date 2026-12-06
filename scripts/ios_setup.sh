#!/usr/bin/env bash
# Capacitor iOS projesini oyuna göre ayarlar: ikon, dikey ekran, iPhone, şifreleme beyanı.
set -euo pipefail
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
