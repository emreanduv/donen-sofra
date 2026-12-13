# Dönen Sofra — ChatGPT ve Claude için çalışma notu

Bu depo **Mr. Anduv! Studio ortak çalışma protokolüne** bağlıdır: ChatGPT ve Claude ortak geliştirme ekibidir, GitHub ortak hafızadır. Tam protokol: emreanduv/mranduv-studio `AGENTS.md` (özel depo). Erişemiyorsan aşağıdaki özet bağlayıcıdır.

## Kural sırası
1. Emre'nin açık talimatı.
2. Evren ve kurallar: emreanduv/emreanduv-tamga-yolu `evren/` (EVREN, HUKUK, GELISIM, PAZARLAMA, KAYNAKLAR, MAGAZA-DURUM).
3. Bu deponun `CLAUDE.md`: adı "CLAUDE" olsa da **ChatGPT için de bağlayıcıdır** (evren, hukuk, kaynak, kalite, marka, ses, mola, fiyat, yayın ve mağaza kuralları).
4. Bu not ve ortak protokol.

## Başlamadan önce
- `main`'i, ilgili dalları, **açık PR'ları ve Issue'ları**, son PR yorumlarını oku; öbür ajanın son geliştirmelerine bak.
- Aynı dosyaya dokunan açık bir PR varsa önce onu incele; çakışacaksan PR'a yorum yaz.

## Çalışma
- Görev Issue'da yaşar: işi alan ajan yorumla sahiplenir (`Sorumlu: ChatGPT` / `Sorumlu: Claude`, kapsam, dal).
- Dal: `chatgpt/<konu>` ya da `claude/<konu>`, güncel `main`'den. `main`'e doğrudan kod gönderilmez, `--force` kullanılmaz.
- Öbür ajanın kodu sessizce ezilmez: hatası bulunursa düzeltme ayrı commit olarak eklenir ve PR'a yazılır.
- PR açıklaması: amaç, dosyalar, commit, test kanıtı (denetim çıktısı), lisans, kalan işler, sonraki adım. Test yapılmadıysa "Yapılmadı" yazılır.
- **`main` yalnız Claude'dadır (Emre, 13 Aralık 2026: "Şimdilik main sadece sende olsun"):** ChatGPT işini `chatgpt/<konu>` dalında yapar ve PR açar; `main`'e kendisi birleştirmez. Claude PR'ı inceler, denetimleri çalıştırır, hatayı ayrı commit'le düzeltir, `main`'e birleştirir ve PR'ı kapatır. `main`'e her birleştirme TestFlight derlemesini başlatır. Mağaza gönderimi (App Store incelemesi, Play üretim) ayrıca Emre'nin onayıyla. Kural ileride Emre isterse gevşetilir.
- Depo public: sır (anahtar, şifre, .env, service account), kişisel veri ve gerçek isimler girmez.
- Oturum biterken Issue/PR'a durum yazılır: dal, son commit, test, kalan iş, sonraki adım.

## Bu depo
**Dikkat:** `main`'e her gönderim iOS (TestFlight) ve Android derlemesi başlatır (`android.yml`, `ios-testflight.yml`). Bu depoda belge değişikliği dahil her iş dal + PR ile yapılır; birleştirme Claude'un incelemesiyle.

**Denetimler** (inceleme ve PR öncesi çalıştırılır):
- Yayın öncesi kontrol: `bash scripts/yayin-kontrol.sh`
- Tanımsız isim denetimi: `bash araclar/tanimsiz-denetimi.sh www`
- Arka plandan dönüşte ses (G90, kesin kural): emreanduv/kervan-yolu `araclar/testler/ses-donus-denetimi.py www`
- Davranış denetimi: `python3 araclar/testler/pr1-denetimi.py www`
