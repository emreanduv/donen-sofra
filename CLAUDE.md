# Dönen Sofra — çalışma kuralları

Bu repo Mr. Anduv! evreninin ortak standartlarına uyar. **Kaynak: emreanduv/kervan-yolu `CLAUDE.md`** — yeni iş başlamadan oradaki ortak kurallar okunur; ortak dosyalar oradan birebir kopyalanır.

## Ses koruyucu (bütün oyun ve uygulamalar)
- `www/ses-kurtarici.js` (v3, kervan-yolu'dan birebir) `index.html` `<head>`'inde bütün betiklerden önce.
- iOS: `ios/` CI'da üretilir; `scripts/ios_setup.sh`, `scripts/ios/SesKoruyucu.swift.part`'ı AppDelegate'e ekler ve `SesKoruyucu.shared.baslat()` çağrısını koyar. Üç parçadan biri eksikse derleme durur.
- Oyunun kendi ses motoru `SesKurtarici.yenidenKur(()=>{AC=null})` ile bağlıdır.

## Mağaza
- 1.0.0 Apple incelemesindeyken mağaza kaydına dokunulmaz; `store.yml` yalnız onaydan sonra elle çalıştırılır.
- Repo herkese açık (public) kalır.
