/* Mr. Anduv! ortak web kilidi (Emre'nin kararı, 19 Aralık 2026; Gelişim Defteri G146 38 kuralının web ayağı).
   Kendi Tam Sürüm kodu olan oyunlar için (ortak/tam-surum.js kullananlarda bu iş zaten çekirdekte).
   Başka bilgisayardaki web sürümünde de 38 kuralı geçerlidir; web'de satın alma olmadığından kilit ekranı
   App Store, (yayındaysa) Google Play ve MrAnduvOS bağlantılarını gösterir. MrAnduvOS'ta (yerel sunucunun eklediği
   window.MRANDUVOS işareti), Steam/masaüstü (Electron), Meta Quest ve mağaza uygulamasında bu dosya hiçbir şey yapmaz.
   Tek kaynak: emreanduv-tamga-yolu ortak/web-kilit.js (birebir kopyalanır). Kullanım, oyunun kendi Tam Sürüm kodunda:
     mağaza mı?  -> (eskiKosul || WebKilit.var())
     panel açılırken: if (WebKilit.var()) { WebKilit.ac({ n: 38, dil: 'tr', ios: '68...', play: 'com.anduv...', sonra: geriDon }); return; }
   Emre ileride web'i yeniden kilitsiz yapmak isterse: AKTIF = false. */
(function () {
  'use strict';
  var AKTIF = true;
  var Y = {
    tr: { baslik: 'Tam Sürüm', metin: '{n} bölüm ücretsizdi, hepsini bitirdin! Devamı için oyunu mağazadan indir; MrAnduvOS\'ta ise hepsi tam ve ücretsiz.',
      ios: 'App Store\'da aç', play: 'Google Play\'de aç', os: 'MrAnduvOS\'u indir', sonra: 'Şimdi değil', imza: 'Bir Mr. Anduv! yapımıdır.' },
    en: { baslik: 'Full Version', metin: 'You finished all {n} free chapters! To keep playing, get the game from the store; on MrAnduvOS every game is complete and free.',
      ios: 'Open on the App Store', play: 'Open on Google Play', os: 'Get MrAnduvOS', sonra: 'Not now', imza: 'A Mr. Anduv! production.' }
  };
  function platform() { try { return window.Capacitor && Capacitor.getPlatform ? Capacitor.getPlatform() : 'web'; } catch (e) { return 'web'; } }
  function varMi() {
    if (!AKTIF || window.MRANDUVOS || window.__STEAM || window.KY_MAGAZA || window.__MAGAZA) return false;
    var ua = navigator.userAgent || '';
    if (/OculusBrowser|Quest|Electron/i.test(ua)) return false;
    return platform() === 'web';
  }
  var perde = null;
  function kapat(f) { if (perde) { perde.remove(); perde = null; } if (typeof f === 'function') f(); }
  function ac(o) {
    o = o || {};
    if (perde) return;
    var d = o.dil === 'en' ? 'en' : 'tr', T = Y[d];
    if (!document.getElementById('wkStil')) {
      var s = document.createElement('style'); s.id = 'wkStil';
      s.textContent = '.wkPerde{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;padding:16px;background:rgba(0,0,0,.62);font-family:system-ui,-apple-system,"Segoe UI",sans-serif}' +
        '.wkPerde *{box-sizing:border-box;margin:0;letter-spacing:normal;text-transform:none}' +
        '.wkKutu{width:100%;max-width:400px;max-height:100%;overflow:auto;border-radius:18px;padding:22px 20px 16px;background:#15171d;color:#f4efe2;border:1px solid #e0b04a55;box-shadow:0 18px 50px rgba(0,0,0,.5);text-align:center}' +
        '.wkKutu h2{font-size:22px;font-weight:800;color:#e0b04a;margin-bottom:10px}.wkKutu p{font-size:15px;line-height:1.45;margin-bottom:16px}' +
        '.wkKutu button{display:block;width:100%;min-height:48px;border:0;border-radius:12px;font:700 16px/1.2 system-ui,-apple-system,sans-serif;margin-top:10px;cursor:pointer;background:rgba(255,255,255,.1);color:#f4efe2}' +
        '.wkKutu button.wkAna{background:#e0b04a;color:#141414}.wkKutu button.wkSonra{background:transparent;opacity:.8}.wkImza{font-size:12px;opacity:.6;margin-top:12px}';
      document.head.appendChild(s);
    }
    perde = document.createElement('div'); perde.className = 'wkPerde';
    var k = document.createElement('div'); k.className = 'wkKutu'; k.setAttribute('role', 'dialog'); k.setAttribute('aria-modal', 'true');
    var h = document.createElement('h2'); h.textContent = T.baslik; k.appendChild(h);
    var p = document.createElement('p'); p.textContent = T.metin.replace('{n}', o.n || 38); k.appendChild(p);
    var ilk = true;
    var dugme = function (yazi, adres) {
      var b = document.createElement('button'); b.type = 'button'; b.textContent = yazi; if (ilk) { b.className = 'wkAna'; ilk = false; }
      b.addEventListener('click', function (e) { e.stopPropagation(); window.open(adres, '_blank', 'noopener'); });
      k.appendChild(b);
    };
    if (o.ios) dugme(T.ios, 'https://apps.apple.com/tr/app/id' + o.ios);
    if (o.play) dugme(T.play, 'https://play.google.com/store/apps/details?id=' + o.play);
    dugme(T.os, 'https://github.com/emreanduv/mranduvos/releases/latest');
    var sn = document.createElement('button'); sn.type = 'button'; sn.className = 'wkSonra'; sn.textContent = T.sonra;
    sn.addEventListener('click', function (e) { e.stopPropagation(); kapat(o.sonra); }); k.appendChild(sn);
    var im = document.createElement('div'); im.className = 'wkImza'; im.textContent = T.imza; k.appendChild(im);
    perde.appendChild(k);
    perde.addEventListener('keydown', function (e) { e.stopPropagation(); if (e.code === 'Escape') kapat(o.sonra); }, true);
    document.body.appendChild(perde);
    setTimeout(function () { var f = perde && perde.querySelector('button'); if (f) f.focus(); }, 30);
  }
  window.WebKilit = { var: varMi, ac: ac, acikMi: function () { return !!perde; }, kapat: function () { kapat(); } };
})();
