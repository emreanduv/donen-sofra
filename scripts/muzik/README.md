# Dönen Sofra: müzik, efekt ve ses kaydı

- **Arka plan piyanosu** (`www/muzik/piyano.m4a`, 94 sn döngü): `piyano.py` ile tamamen kodla sentezlendi (Claude, 8 Aralık 2026). Sample, kayıt ya da başka bir eser kullanılmadı. Yeniden üretmek için: `python3 scripts/muzik/piyano.py piyano.wav && ffmpeg -i piyano.wav -c:a aac -b:a 112k www/muzik/piyano.m4a`.
- **Ses efektleri** (tabak, para, kapı zili, kazanma/kaybetme): oyunun içinde Web Audio ile üretilir (`sfx()`), dosya yok.
- **Şefin sözleri** (`www/ses/<tr|en>_<ad>.mp3`): ElevenLabs, Eleven v4, geliştiricinin kendi profesyonel ses klonu ("Emre Anduv"), 8 Aralık 2026. Altı söz tek metinde `[long pause]` ile üretildi, ffmpeg sessizlik algısıyla bölündü (loudnorm, 32 kHz mono, 64 kbps). Marka adı söylenmez.

| ad | TR | EN |
|---|---|---|
| hosgeldin | Hoş geldiniz! | Welcome! |
| buyrun | Buyurun, afiyet olsun! | Here you go, enjoy! |
| tesekkur | Teşekkürler, yine bekleriz! | Thank you, come again! |
| kusura | Kusura bakmayın! | So sorry about that! |
| harika | Harika gidiyoruz! | We're doing great! |
| hemen | Hemen geliyor! | Coming right up! |

## Gerçek ses efektleri (8 Aralık 2026)
ElevenLabs Sound Effects (v3), geliştiricinin kendi hesabı. Her istem 4 çeşit üretti; en temizleri seçildi, sessizlikleri kırpıldı, loudnorm ile dengelendi (44,1 kHz mono mp3). Ortam sesi 30 sn, son 2,5 sn başa karıştırılarak döngü yapıldı.

| dosya | istem özeti | oyunda |
|---|---|---|
| tabak1-2 | seramik suşi tabağı ahşap tezgâha konuyor | banda tabak konunca |
| catal1 | yemek yerken çubuk, çatal, bıçak şıkırtısı | misafir yerken |
| para1-2 | bozuk paralar kasa tepsisine düşüyor | ödeme (4 yıldız) |
| kasa1-2 | eski usul yazar kasa çekmecesi ve zil | ödeme (5 yıldız) |
| kapi1 | dükkân kapısı zili | misafir girince |
| mmm1-2 | lezzetli yemeğe memnun "mmm" | memnun misafir |
| ortam | sakin suşi lokantası: uzak, anlaşılmaz sohbet, tabak sesleri | oyun sırasında arka planda |
