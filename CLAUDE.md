# Dönen Sofra — çalışma kuralları

Bu repo Mr. Anduv! evreninin ortak standartlarına uyar. **Kaynak: emreanduv/kervan-yolu `CLAUDE.md`** — yeni iş başlamadan oradaki ortak kurallar okunur; ortak dosyalar oradan birebir kopyalanır.

## Ses koruyucu (bütün oyun ve uygulamalar)
- `www/ses-kurtarici.js` (v3, kervan-yolu'dan birebir) `index.html` `<head>`'inde bütün betiklerden önce.
- **Kesin kural (Emre, 9 Aralık 2026):** Oyunu oynarken durdurup WhatsApp bildirimine bakmak, yanıtlamak, arama açmak ya da kilit ekranına gidip dönmek **müziği, ortam sesini, efektleri ve konuşmaları** hiçbir zaman götürmez. Bu, evrenin pazarlık edilmeyen kurallarındandır: tutmayan derleme mağazaya gitmez. Denetim: emreanduv/kervan-yolu `araclar/testler/ses-donus-denetimi.py <www> [dil] [başlat düğmesi]` (sayfayı gizler, ses motorlarını askıya alır, 8 sn sonra döner; bütün motorlar çalışmalı, duran müzik yeniden çalmalı). Yerel kabuk ayrıca her TestFlight/kapalı test derlemesinde cihazda denenir: oyna → bildirimi aç, yanıtla → oyuna dön → ses var mı. Oyun kendi ses motorunu yeniden kuruyorsa müzik ve ortam döngüleri de yeniden bağlanır (örnek: Dönen Sofra `musik()`/`ortam()` aralıklı yeniden bağlama).
- iOS: `ios/` CI'da üretilir; `scripts/ios_setup.sh`, `scripts/SesKoruyucu.swift.part`'ı AppDelegate'e ekler ve `SesKoruyucu.shared.baslat()` çağrısını koyar. Üç parçadan biri eksikse derleme durur.
- Oyunun kendi ses motoru `SesKurtarici.yenidenKur(()=>{AC=null})` ile bağlıdır.

## Mağaza
- 1.0.0 Apple incelemesindeyken mağaza kaydına dokunulmaz; `store.yml` yalnız onaydan sonra elle çalıştırılır.
- Repo herkese açık (public) kalır.

### Ses ve his katmanı (Emre'nin kuralı, 9 Aralık 2026; bütün oyun ve uygulamalar)
Dönen Sofra'ya tahta, kaşık, tabak, yemek, para sesi ve şefin sesi; Malazgirt Akıncıları'na altın sesi, destan havasında müzik, kılıç çarpışması ve ekran sarsıntısı girince iki oyun "bambaşka bir boyuta" geçti. Ses ve his görselle eşit ağırlıktadır; sonradan eklenen süs değildir, ilk oynanabilir sürümde vardır. Gelişim Defteri G127.
- **Her eyleme dünyasının malzemesinden gerçek kayıt (foley):** sofrada tabak, çatal, kasa; savaşta kılıç, ok, at, kalkan; tırda hava freni, zincir; uygulamada sayfa, kalem, tespih. Sentez bip yalnız yedektir. Her eyleme en az iki kayıt, perde ±%6; aynı ses art arda aynı çalmaz.
- **Ödül sesi:** para, altın, yıldız toplanırken tatmin edici, kısa, parlak bir kayıt; büyük ödülde (kasa, sandık, zafer) daha dolgun bir katman.
- **Ortam sesi:** sahnenin sürekli dokusu (lokanta uğultusu, ordugâh, rüzgâr, liman, kuş) döngüde, yumuşak açılış ve kapanışla. Sessiz sahne bırakılmaz.
- **Müzik:** sahnenin ruhuna göre (destan için kopuz, mehter, orta çağ havası; lokanta için piyano; yol için Mr. Anduv! FM). Emre'nin kendi şarkıları önce, sonra lisansı belli kaynak (CC0, CC BY). Menüde ve oyunda ayrı parça; konuşma çalarken müzik kısılır.
- **Konuşma:** kısa, karakterli replikler (karşılama, teşekkür, uyarı, zafer) Emre'nin kendi ses klonuyla (ElevenLabs), TR ve EN. Seyrek çalar (en az 4–5 sn arayla), marka adı söylenmez.
- **His (oyunlarda):** vuruşta ekran sarsıntısı ve kısa vuruş duraklaması (`his.js`), önemli anda titreşim (`titresim.js`), ödülde küçük parıltı. "Hareketi azalt" ayarına uyar.
- **Ayarlar:** Ses efektleri, Müzik, Konuşmalar ayrı ayrı açılıp kapanır (sürgü ya da aç/kapa); ses koruyucu (G90) ile arka plandan dönüşte hepsi geri gelir.
- **Karışım:** kayıtlar loudnorm ile eşitlenir, iPhone'da çalan biçimde (.m4a/.mp3); aynı anda en çok 14 ses; ortak çekirdek `ortak/ornek-ses.js` (G120).
- **Lisans:** her kaydın kaynağı `sesler/LISANSLAR-SES.md`'de ve Yardım → "Lisanslar ve kaynaklar"da. Kaynaksız ses girmez.
- **Denetim:** yayından önce oyun baştan sona oynanır ve "sessiz kalan eylem" listesi çıkarılır; boş kalan eylem kalmaz. Örnek uygulamalar: emreanduv/donen-sofra `www/index.html` (`sfx`, `ortam`, `vox`, `musik`), emreanduv/malazgirt-akincilari.

### Ses ayarları: Müzik / Ses efektleri / Konuşmalar ayrı ayrı (Emre'nin kuralı, 19 Aralık 2026; bütün oyun ve uygulamalar, mevcut ve yeni)
Emre: "bütün oyun ve uygulamalarımızda ayarlara müzik aç kapa, efekt aç kapa, konuşma aç kapa mutlaka olsun… oyun oynarken Spotify dinlemek isteyen ayarlardan müziği kapatır, arkadan Spotify dinler." Kaynak: Malazgirt güncellemesinden sonra arka fon müziği çalmaz oldu (dış müziği kendiliğinden sezme yanlış "Spotify çalıyor" deyip takılıyordu). Gelişim Defteri G150.
- **Ayarlar'da üç ayrı aç/kapa:** Müzik, Ses efektleri, Konuşmalar (oyunda olmayan satır çıkmaz). Molada da erişilir. Seçim cihazda kalır; "Verilerimi sil" varsayılana (hepsi açık) döndürür.
- **Müzik kapalı = yalnız oyunun müziği susar** (açılış teması, fon müziği, kendiliğinden açılan Mr. Anduv! FM); efektler ve konuşmalar çalmaya devam eder, oyuncu Spotify'ı dinler. Oyuncunun elle açtığı radyo çalar.
- **Tek kaynak:** emreanduv/emreanduv-tamga-yolu `ortak/ses-ayar.js` (`SesAyar.kur({ayarSatiri, konusma, muzik, efekt, dil})`, `SesAyar.muzik()/efekt()/konusma()`), `ses-kurtarici.js`'ten hemen sonra yüklenir; birebir kopyalanır. `ornek-ses.js` v3 ve `mranduv-fm.js` v2.4 kendiliğinden uyar. Oyunun kendi ses motoru müzik notalarını `SesAyar.muzik()`, efektleri `SesAyar.efekt()`, replikleri `SesAyar.konusma()` ile sınar.
- **Dış müziği kendiliğinden sezme varsayılan değil:** `ses-kurtarici.js` v6'da ayar 'el'; iOS yerel kabuğu yalnız `secondaryAudioShouldBeSilencedHint` bildirir. Oyun müziğini yalnız oyuncunun Müzik ayarı susturur.
- **Denetim:** yayın öncesi kontrol `ses-ayar.js`'in yüklendiğini arar; telefonda Ayarlar'da üç satır görünür, Müzik Kapalı'da fon müziği susar, efektler çalar.

### Grafik ayarı: Otomatik / Düşük / Orta / Yüksek (Emre'nin kuralı, 21 Aralık 2026; bütün oyun ve uygulamalar, mevcut ve yeni)
Emre: "nasıl ki müzik aç kapa efekt aç kapa gibi seçenekler eklediysek mevcut ve gelecekteki tüm oyun ve uygulamalarımıza grafik düşük orta yüksek ve otomatik seçeneklerini de eklemeliyiz mutlaka." G150'nin (ses ayarları) görüntü karşılığıdır. Gelişim Defteri G152.
- **Ayarlar'da Grafik satırı:** Otomatik / Düşük / Orta / Yüksek. Varsayılan Otomatik; satırda seçilen kademe de görünür ("Otomatik (Orta)"). Seçim cihazda kalır; "Verilerimi sil" Otomatik'e döndürür.
- **Otomatik:** cihaza bakar (ekran kartı, çekirdek, bellek, telefon/masaüstü: masaüstü Yüksek, iPhone Orta, yazılımla çizim Düşük); oyun sırasında iki kez üst üste 3 sn 40 FPS altına düşerse bir kademe iner (7 gün hatırlanır).
- **Tek kaynak:** emreanduv/emreanduv-tamga-yolu `ortak/grafik-ayar.js` (`GrafikAyar.kur({dil, kendiliginden})`, `seviye()`, `secim()`, `ayarla(v)`, `dongu()`, `etiket()`, `deger()`, `profil()`, `threeBagla(renderer)`, olay `mranduv-grafik`), `ses-ayar.js`'ten hemen sonra yüklenir; birebir kopyalanır, yayma `ortak/grafik-ayar-yay.py`.
- **Kendiliğinden işleyen kollar:** piksel oranı sınırı (Düşük 1,5, Orta 2, Yüksek cihazın kendisi), `<html class="grafik-dusuk|orta|yuksek">` (Düşük'te bulanık cam kapanır), Düşük'te 2B tuvalde gölge ve bulanıklık kapanır. Oyun kendi kollarını `profil()` ile ayarlar (gölge, parçacık, efekt, görüş uzaklığı); 3B oyunlarda gölge haritası ve çözünürlük (Kervan Yolu `www/js/grafik.js`, KM3 `ana.gd` `grafik_uygula`).
- **Satır yeri:** oyunun kendi Ayarlar ekranı varsa satır orada, oyunun çizgisinde (`kendiliginden:false`); yoksa ortak çekirdek satırı ses satırlarının hemen altına kendisi ekler.
- **Denetim:** yayın öncesi kontrol `grafik-ayar.js`'in yüklendiğini arar; telefonda (390×844, 844×390) Ayarlar'da Grafik satırı görünür, dokununca kademe değişir, oyun takılmadan uyar.

### Mola ve ana menüye dönüş (Emre'nin kuralı, 9 Aralık 2026; bütün oyun ve uygulamalar, mevcut ve yeni)
Emre: "pause düğmesiz, ana sayfaya dön düğmesiz piyasaya çıkmayalım." Bu evrenin pazarlık edilmeyen kurallarındandır; eksik olan derleme mağazaya gitmez. Gelişim Defteri G128, evren kitabı 11. bölüm.
- **Mola düğmesi:** oyun sırasında ekranda her zaman görünür (iki dik çubuk CSS ile ya da `❚❚`; iOS emojiye çevirmesin). Klavyede Esc / P, oyun kolunda Start, klasik kumandada MENÜ aynı molayı açar.
- **Molada her şey durur:** oyun zamanı, sayaçlar, düşmanlar, misafir sabrı, bant, araç; dokunuşlar oyuna geçmez. Duvar saatiyle (`performance.now()`) işleyen sayaçlar molada kaydırılır, dönüşte kalan süre eksilmemiş olur.
- **Mola ekranı:** Devam et (öne çıkan), Ana menü (önce kaydedilir; kayıp olacaksa iki dokunuşla onay), Nasıl Oynanır ve Ayarlar, ses düğmeleri (Müzik / Efektler / Konuşmalar). Ana menüde "Kaldığın yerden devam et".
- **Arka plana gidince kendiliğinden mola:** bildirim, arama, kilit ekranı, başka uygulama (`visibilitychange`; Godot'ta `NOTIFICATION_APPLICATION_FOCUS_OUT/PAUSED`). Oyuncu döndüğünde oyunu mola ekranında bulur, kaybetmiş olmaz.
- **Uygulamalarda karşılığı:** her ekrandan tek dokunuşla ana sayfaya dönüş (alt sekme ya da geri düğmesi); ses ya da okuma oynatan ekranda durdur düğmesi.
- **Denetim:** telefon ölçüsünde (390×844 ve 844×390) mola düğmesi görünüyor mu; molada 10 sn bekle, hiçbir sayaç ilerlemiyor mu; `document.hidden` taklidi + `visibilitychange` ile mola ekranı açılıyor mu; Ana menü kaydedip dönüyor mu. Cihazda: oyna, bildirime bak, dön.
- Örnekler: Dönen Sofra `www/index.html` (`mola`, `molaYaz`, `#pau`), Kurt Yolu `src/rehber.js` `mola` + `src/kumanda.js`, Tamga Yolu `src/menuler.js` START → ANA MENÜ.

### Gerçek görsel kuralı: ana ve arka plan görselleri gerçek ya da gerçeğe yakın (Emre'nin kuralı, 21 Aralık 2026; bütün oyun ve uygulamalar, mevcut ve yeni)
Emre: "çizgi film gibi görseller kullanmak yerine kendi gerçek ya da gerçeğe yakın görsellerimizi kullanalım artık." Miditasion'un arka planları ve MrAnduvOS / Gece Ufku (Türkiye Yüzyıl) duvar kâğıtlarıyla görüldü: gerçek görsel ürünü bir anda profesyonel yapar. Gelişim Defteri G153, evren kitabı 16. bölüm, HUKUK 19. madde.
- **Kapsam:** açılış ve ana ekran görselleri, menü ve sahne arka planları, bölüm/kart kapakları, duvar kâğıtları, mağaza ve tanıtım görselleri. Bunlar çizgi film ya da düz çizim olmaz; gerçek fotoğraf ya da gerçeğe yakın (fotoğraf gerçekliğinde 3B çizim / üretim) olur.
- **Karakterler ve yaratıklar da (Emre, 21 Aralık 2026, genişletme: "bundan sonra da çizgi film gibi görseller kullanmayalım; oyunlarımızda, uygulamalarımızda, projelerimizde"):** oynanan karakterler, yaratıklar, araçlar, eşyalar, sahneler ve ara sahneler de çizgi film gibi olmaz; gerçekçi ya da gerçeğe yakın (gerçek dokulu 3B model, fotoğraf gerçekliğinde render, gerçekçi resim) yapılır. Evren kitabındaki ortak karakterler (Dede Korkut, Tulpar, Bozbörü…) aynı ad ve kişilikle, gerçekçi görünüşle yaşar. Yalnız işlev simgeleri (sekme, düğme, ayar ikonları) sade çizgi simge kalabilir; bunlar çizgi film değildir. Yeni ürün ilk sürümden bu kurala göre yapılır; mevcut ürünlerde karakterler büyük sürümlerde sırayla değiştirilir (G153). Kalite tabanı geçerlidir: kaba ya da yer tutucu çizim yok.
- **Kaynak sırası:** (1) kendi çektiğimiz ya da kendi 3B sahnemizden aldığımız görüntü; (2) lisansı belli gerçek fotoğraf: CC0 / kamu malı (Wikimedia Commons CC0-PD, NASA, Poly Haven HDRI ve dokular), CC BY (atıfla); Unsplash / Pexels / Pixabay lisanslı fotoğraf yalnız ürün içinde, ham dosya public repoya girmez (`mranduv-studio/assets/…`); (3) gerçeğe yakın üretim: Blender / Unreal / three.js ile gerçek dokulu sahne ya da yapay zekâ ile fotoğraf gerçekliğinde genel manzara (HUKUK 14). Önce Açık Kaynak Defteri (`evren/KAYNAKLAR.md`).
- **Gerçek yer gerçek fotoğrafla:** adı anılan gerçek bir yer (Kapadokya, Galata, Nemrut…) gösterilecekse o yerin gerçek fotoğrafı ya da ona sadık 3B sahne kullanılır; yapay zekâ ile uydurma "Kapadokya" yapılmaz. Yer seçiminde önce Türkiye, sonra Türk yurtları (evren kitabı 4b).
- **Yasaklar (HUKUK):** tanınır gerçek kişi yüzü, marka/logo/tabela, plaka yok (gerekirse bulanıklaştırılır ya da kırpılır); Türk bayrağı fotoğrafı yalnız kanun ölçüsündeki gerçek bayrak, yapay zekâ bayrağı yok; Kâbe ve Mescid-i Nebevî arka plan yapılmaz; cami ve dinî mekân görseli saygılı ve sakin, üstüne oyun öğesi binmez.
- **Kalite ve okunurluk:** ekranın en az 2 katı çözünürlük (telefonda en az 1170 px genişlik), WebP/JPEG sıkıştırma; Grafik ayarı Düşük'te küçük boy yüklenir (G152). Yazı ve düğme görselin üstüne geliyorsa koyu ya da açık örtü katmanı konur, beyaz yazı açık zeminde kalmaz (19 Aralık dersi). Aydınlık ve Koyu temada ayrı ton.
- **Kayıt:** her görselin kaynağı, lisansı ve çekeni ürünün lisans dosyasına ve Yardım → "Lisanslar ve kaynaklar"a yazılır; yapay zekâ üretimi araç + tarih + istem özetiyle (HUKUK 14). Steam yapay zekâ beyanı Emre'nin son adımıdır.
- **Mevcut ürünler:** Gelişim Defteri G153 sütunundaki `⏳` ürünlerde ana ve arka plan görselleri sırayla değiştirilir; önce mağazadaki ürünler, her ürünün bir sonraki sürümünde. Değişen görsel cihazda (390×844, 844×390) gözle denetlenir.

### Google Play dahili testçi (Emre'nin kuralı, 10 Aralık 2026; bütün oyun ve uygulamalar)
Her oyun/uygulamada Emre (`emreanduvart@gmail.com`) Google Play'de varsayılan **dahili testçi**dir: Play Console → Test edin ve yayınlayın → Dahili test → Test kullanıcıları'nda **"Mr. Anduv! Testçiler"** e-posta listesi (Emre + aile testçileri) işaretli olur ve kaydedilir. Liste hesap düzeyindedir, bütün uygulamalarda ortaktır; yeni uygulama Play Console'da açılınca ilk işte işaretlenir. TestFlight'taki "Mr. Anduv! İç Test" kuralının Play karşılığıdır. (10 Aralık 2026: Play'deki 12 uygulamanın hepsinde işaretli.)

### Mağazada her zaman en son güncel sürüm (Emre'nin kuralı, 10 Aralık 2026; bütün oyun ve uygulamalar)
Emre: "mağazada her zaman en son güncel sürüm olur." Oyuncu App Store'da ve Google Play'de her zaman `main`'deki en son sürümü bulur; repoda bekleyip mağazaya gitmeyen iyileştirme bırakılmaz. Gelişim Defteri G135, evren kitabı 12. bölüm.
- **Biten sürüm iki mağazaya birden gider:** `main`'e sürüm numarasını yükselten her birleştirmeden sonra aynı gün iOS ve Android derlemesi alınır; App Store'a (TestFlight → incelemeye gönder) ve Google Play'e (ürünün en ileri kanalı: üretim varsa üretim, yoksa kapalı/dahili test) gönderilir. Bir mağazaya gidip ötekine gitmeyen sürüm olmaz ("Tek isim, tek gelişim").
- **İncelemedeki sürüme dokunulmaz:** bir mağazada sürüm incelemedeyse oraya yeni sürüm gönderilmez; yeni işler birikir, onay gelince birikmiş en son sürüm hemen gönderilir ("Yayın sırası"). Öbür mağaza beklemez.
- **Reddedilen sürüm:** ret gerekçesi aynı gün okunur, düzeltilir, yeni derleme numarasıyla yeniden gönderilir; ret yüzünden mağazada eski sürüm kalıcı olmaz.
- **Yeni ürün:** App Store'a ilk başvurular tek tek yapılır (4.3 spam kuralı); bu kural yayındaki ve başvurusu yapılmış ürünlerin güncel tutulması içindir.
- **Kayıt:** yayınlanınca `store/SON-SURUM` güncellenir. Bütün ürünlerin repo sürümü ↔ App Store ↔ Google Play durumu tek tabloda: emreanduv/emreanduv-tamga-yolu `evren/MAGAZA-DURUM.md`. Bu üründe işe başlarken o tablodaki satırına bakılır; mağaza geride kalmışsa önce o kapatılır.
- Gönderimi Claude yürütür ("Onaydan sonra Emre'ye iş kalmaz"); yasal beyan (App Privacy, içerik derecelendirme), ödeme, şifre ve kimlik doğrulama kilidi Emre'nindir.

### Önce açık kaynak taraması (Emre'nin kuralı, 13 Aralık 2026; bütün oyun, uygulama ve projeler)
Emre: "Böyle açık kaynaklar varsa bir işe başlamadan önce bunların bir taramasını yap." Bir model, hareket, doku, ses, yazı tipi, ikon ya da veri üretmeden önce Açık Kaynak Defteri okunur: emreanduv/emreanduv-tamga-yolu `evren/KAYNAKLAR.md`. Hazır, lisansı uygun ve kaliteli bir varlık varsa sıfırdan üretilmez; üstüne kendi dokunuşumuz eklenir. Gelişim Defteri G138, HUKUK 16. madde.
- Public repoya ham konabilir: CC0, CC BY (atıfla), OFL, MIT/BSD/ISC, ODbL (atıfla).
- Yalnız ürün içinde kullanılabilen (Mixamo, Sonniss GDC, Pixabay): ham dosya public repoya **konmaz**, `mranduv-studio/assets/...` özel deposunda durur, oyuna derlemede işlenmiş haliyle girer.
- NC (ticari olmayan) ve ND (türetilemez) lisanslar kullanılmaz; lisansı belirsiz varlık girmez.
- Yeni bir kaynak bulununca önce deftere satır olur; kullanılan her varlık ürünün lisans dosyasına ve Yardım → "Lisanslar ve kaynaklar"a yazılır.

### Ortak çalışma: ChatGPT + Claude (Emre'nin kuralı, 13 Aralık 2026; bütün oyun, uygulama ve projeler)
ChatGPT ve Claude, Mr. Anduv! Studio'nun ortak geliştirme ekibidir; GitHub ortak hafıza ve koordinasyon merkezidir. Tam protokol: emreanduv/mranduv-studio `AGENTS.md`; bu deponun kökündeki `AGENTS.md` özetidir ve ChatGPT'nin okuduğu dosyadır.
- Her işe başlamadan önce bu deponun `main`'i, ilgili dalları, açık PR'ları, Issue'ları ve son PR yorumları okunur; ChatGPT'nin son geliştirmeleri kontrol edilir.
- Görev Issue'da sahiplenilir (`Sorumlu: Claude` / `Sorumlu: ChatGPT`); iş `claude/<konu>` ya da `chatgpt/<konu>` dalında, güncel `main`'den yapılır.
- Öbür ajanın kodu sessizce ezilmez; hata bulunursa düzeltme ayrı commit olarak eklenir ve PR'a yazılır. İnceleme bu dosyadaki denetimlerle yapılır, çıktısı PR'a yazılır.
- `main` yalnız Claude'dadır (Emre, 13 Aralık 2026): ChatGPT dal + PR açar, Claude inceler, denetler, birleştirir (TestFlight derlemesi başlar) ve PR'ı kapatır. Mağaza gönderimi ayrıca Emre'nin onayıyla. Oturum biterken Issue/PR'a durum yazılır (dal, commit, test, kalan iş, sonraki adım).
- Bu `CLAUDE.md`'deki bütün kurallar ChatGPT için de bağlayıcıdır.

### 38 kuralı: ilk 38 bölüm ücretsiz (Emre'nin kuralı, 19 Aralık 2026; mevcut ve gelecekteki bütün oyun ve uygulamalar)
Emre, 19 Aralık 2026: aynı gün önce 23 olarak konan sınır 38'e çevrildi. Tam Sürüm kilidinin yeri budur (eski "ilk bölüm sonuna kadar" ve oyuna özel sınırların yerine geçer). Evren kitabı 15. bölüm, Gelişim Defteri G146.
- **Yeni oyuncu:** ilk 38 bölüm (sefer, maç, gece; oyun neyi sayıyorsa) ücretsiz; 38. bölüm bitince bölüm sonunda kibar Tam Sürüm ekranı ("{n} bölüm ücretsizdi, hepsini bitirdin"); ilerleme kayıtlı kalır.
- **38'i geçmiş, satın almamış eski oyuncu:** bulunduğu yerin üstündeki ilk 38 katında durur: 40. bölümdeki 76'da (38 × 2), 80'deki 114'te, 120'deki 152'de. Formül `sinir = 38 * max(1, ceil(h / 38))` (h = ulaşılan en yüksek bölüm); sınır bir kez hesaplanıp kayda yazılır (`sinir38`), sonra büyümez; kısa süre yazılmış eski `sinir23` kaydı kullanılmaz, sınır 38'e göre yeniden hesaplanır.
- Ortak çekirdek: emreanduv/emreanduv-tamga-yolu `ortak/tam-surum.js` → `TamSurum.kilitVar(n, h)` ve `TamSurum.sinir(h)`; kendi kilidi olan oyun aynı formülü kullanır. Mağaza ve oyun içi metinler "ilk 38 bölüm ücretsiz" der. Fiyat değişmez: 1,99 $ (ücretsiz indirme + oyun içinde Tam Sürüm). Yaşam Rehberi ve Nutuk Salonu tamamen ücretsizdir.

### Okunurluk: açık zeminde açık yazı yok (Emre'nin kuralı, 21 Aralık 2026; bütün oyun, uygulama ve projeler, mevcut ve yeni)
Emre: "beyaz arka plana beyaz yazı fontundan vazgeç kankam artık, genel kural olarak da." (Yaşam Rehberi kerahat kartı: açık krem zeminde açık gri yazı okunmuyordu; ilk taramada iki temada 408 okunmayan yazı çıktı.) Gelişim Defteri G154.
- **Her yazı, gerçekte üstünde durduğu zemine göre okunur:** normal yazı en az 4,5:1, büyük/kalın başlık en az 3:1 kontrast (WCAG AA). Açık zeminde (krem, beyaz, altın, açık turuncu) yazı koyu; koyu zeminde açık.
- **Tema değişince yazı da değişir:** gece/koyu temada zemin koyulaşıyorsa o zeminin yazısı açılır; zemini temadan bağımsız açık kalan kart (uyarı kartı, altın şerit) sabit koyu yazı taşır. Zemin rengi olarak tanımlanan değişken (ör. `--band`) yazı rengi olarak kullanılmaz; yazı için ayrı değişken (`--band-text`) tutulur.
- **Fotoğraf ya da görsel üstündeki yazı:** altında koyu ya da açık örtü katmanı vardır (G153); beyaz yazı açık gökyüzüne düşmez.
- **Denetim:** ortak araç emreanduv/emreanduv-tamga-yolu `ortak/kontrast.py` (her sayfa × aydınlık ve koyu tema, her yazı zeminine göre ölçülür; kalan sorun varsa çıkış 1). Yayın öncesi kontrol bunu çalıştırır; tutmayan derleme mağazaya gitmez. Tuval (canvas) ve oyun sahnesi yazıları ekran görüntüsünde gözle denetlenir.

### Akıcılık: oyun telefonda kasmaz (Emre'nin kuralı, 21 Aralık 2026; bütün oyun, uygulama ve projeler, mevcut ve yeni)
Emre: "şu an burada çıkan sorunun diğer tüm oyun ve uygulamalarımızda çıkması da kuvvetle muhtemel; buradan öğrendiklerimizi evrenimize ve kurallarımıza işlemeli ve tüm oyun ve uygulamalarımıza uygulamalıyız." Kaynak: Malazgirt, iPhone ekran kaydı. 45. bölüm, 19 Aralık'ta saniyede 58 kare, 21 Aralık'ta 20 kare. Gelişim Defteri G155.
- **Ortak çekirdek DOM'a boşuna yazmaz:** Ayarlar satırı yazısını tazeleyen kod yazı değişmediyse dokunmaz (`if (el.textContent !== v) el.textContent = v`). Aksi halde kendi MutationObserver'ını tetikler; `ses-ayar.js` + `grafik-ayar.js` birlikte boşta saniyede ~60 tur dönüyordu. Düzeltme: `ortak/gozcu-duzelt.py <repo>`. Yeni bir ortak çekirdek gözcü (MutationObserver) kuruyorsa aynı kurala uyar.
- **Ekranda uçan yazı sınırlı:** "+15", "−3" gibi DOM yazıları aynı anda en çok 8; anlamsız yazı ("+0", tavandaki ordu) hiç çıkmaz. Sık olan efekt (ok, vuruş) DOM'a değil tuvale ya da 3B sahneye çizilir.
- **Ağır sahnede denenir:** akıcılık yalnız ilk bölümlerde değil, en ağır durumda ölçülür: son silah ve yükseltmeler, en kalabalık ordu, en çok düşman, şerbet ya da güç anı. Oyun mantığı (`step`) bir karede 2 ms'yi geçmez.
- **Grafik Otomatik koruyucudur (G152):** kare hızı 40'ın altına düşünce kendiliğinden bir kademe iner; yeni ürün ilk derlemeden Otomatik açık gelir.
- **Denetim:** `ortak/akicilik-denetimi.py <www>`: gözcü saniyede 5'ten çok tetikleniyorsa çıkış 1, derleme durur; boşta JS uyarıdır. Gelen her ekran kaydı `ortak/akicilik-denetimi.py --kayit <mp4>` ile ölçülür. Hedef: iPhone kaydında ağır sahnede de en az 50 kare/sn. Bir sürümde düşüş görülürse önceki kayıtla karşılaştırılır, sebep bulunmadan "telefon ısınmış" denmez.

### Ses değişikliği akıcılık denetiminden geçmeden yayına çıkmaz (Emre'nin kuralı, 22 Aralık 2026; bütün oyun, uygulama ve projeler, mevcut ve yeni)
Emre: "burada öğrendiklerimizi ve ne yanlıştı da nasıl düzelttik bunları mutlaka not edelim." Gelişim Defteri G156, evren kitabı 17. bölüm.
- **Ne oldu:** 16 Aralık'ta "Kendi müziğinle oyna" (G140, Spotify çalarken oyun müziği sussun) için ses koruyucuya dış müzik sezme, ses oturumu türünü değiştirme, iOS'ta 2 sn'de bir dış ses denetimi ve dönüşte motoru yeniden kurma eklendi (ses-kurtarici v4–v7). Malazgirt'te müzik açıkken oyun iPhone'da saniyede 58 kareden 20'ye düştü (45–46. bölüm, 19 → 21 Aralık kayıtları). 2.5.3'te hata yüzünden müzik hiç çalmadığı için sorun görünmedi; müzik düzeltilince (2.5.4) ortaya çıktı.
- **Yanlış teşhisler:** önce ortak çekirdeklerin gözcü döngüsü ve uçan yazılar suçlandı (2.5.7–2.5.8), sonra dürtme sesi (2.5.9). İkisi gerçek ama küçük sorunlardı; asıl sebebi bulmadılar. Ders: "Müzik: Kapalı'da akıyor mu?" gibi tek değişkenli bir deneme ilk gün yapılsaydı sebep saatler önce bulunurdu.
- **Nasıl düzeldi:** ses katmanı G140 öncesine döndü (Malazgirt 2.5.10, Emre: "oldu"). Ortak dosya **ses-kurtarici v8 = v3 davranışı**; eski API'ler (disMuzik, disMuzikAyar, sesKurtarDisSes) durur ama hiçbir şey yapmaz. iOS SesKoruyucu ve Android MainActivity'deki dış ses denetimi kaldırıldı (`ortak/dis-muzik-geri-al.py`). Spotify dinleyen oyuncu **Ayarlar › Müzik: Kapalı** der; iOS oturumu zaten karışır (`.mixWithOthers`), Spotify durmaz.
- **Kural:** ses koruyucuya, ses oturumuna (AVAudioSession, navigator.audioSession, AudioManager) ya da oyun sırasında çalışan ses mantığına dokunan her değişiklik, yayından önce gerçek iPhone'da **müzik açıkken en ağır bölümde** kare hızıyla ölçülür (Ayarlar başlığına 5 dokunuş → sol üstte kare/sn; ya da ekran kaydı + `ortak/akicilik-denetimi.py --kayit`). Önceki sürümden düşükse yayına çıkmaz. Oyun sırasında `<audio>` çalınmaz, ses oturumu türü değiştirilmez, yerel kabuk web'e saatli (periyodik) çağrı yapmaz.
- **Teşhis yöntemi:** takılma görülünce önce son akıcı sürümle şimdiki arasında değişen şey listelenir; tek değişkenli deneme (Müzik kapalı, Grafik düşük, Efekt kapalı) istenir; sebep bulunmadan düzeltme yayına çıkmaz, "ısınma" denmez. Bulunamazsa son akıcı sürümün ilgili katmanına dönülür.

