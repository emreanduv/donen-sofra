#!/usr/bin/env bash
# Yayın öncesi kontrol (Dönen Sofra): dal, standart özellikler, imza, sürüm numarası. Biri tutmazsa durur.
set -u; H=0; W=www/index.html
ok(){ echo "✓ $1"; }; no(){ echo "✗ $1"; H=1; }
D=${GITHUB_REF_NAME:-$(git rev-parse --abbrev-ref HEAD)}; [ "$D" = main ] && ok "dal main" || no "dal main değil ($D)"
grep -q "Bir Mr. Anduv! yapımıdır" $W && ok "imza ana ekranda" || no "imza yok"
for k in "id=\"pau\"" "visibilitychange" "ses-kurtarici.js" "id=\"bVox\"" "id=\"bMus\"" "id=\"bSfx\"" "tamsurum" "1923" "id=\"coach\"" "id=\"cSkip\"" "id=\"help\"" "id=\"hlReset\"" "id=\"sRate\"" "InAppReview" "id=\"bShare\"" "id=\"sFeed\"" "id=\"bDel\"" "prefers-color-scheme" "id=\"zHelp\"" "id=\"zSet\"" "geri-tusu.js" "GeriTusu.kur"; do
  grep -rq "$k" www && ok "$k" || no "eksik: $k"; done
for k in "@capacitor/share" "@capacitor-community/in-app-review"; do grep -q "$k" package.json && ok "$k" || no "eksik eklenti: $k"; done
grep -q "geriTusuKur();" scripts/android_setup.sh && ok "Android geri tuşu (G158)" || no "Android geri tuşu (G158)"
V=$(cat store/SURUM); S=$(cat store/SON-SURUM)
[ "$(printf '%s\n%s\n' "$S" "$V" | sort -V | tail -1)" = "$V" ] && [ "$V" != "$S" ] && ok "sürüm $V > $S" || no "sürüm $V son yayınlanandan ($S) büyük değil"
# Marka denetimi (HUKUK 6, G162): başka oyun/marka adı ve "X hissi" yok; bulgu ya da araç hatası durdurur
python3 araclar/marka-denetimi.py --liste araclar/YASAK-ADLAR.txt . >/tmp/marka-denetimi.txt 2>&1 && ok "marka denetimi (G162)" || { tail -25 /tmp/marka-denetimi.txt; no "başka oyun/marka adı var ya da denetim çalışmadı (araclar/marka-denetimi.py)"; }
exit $H
