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
