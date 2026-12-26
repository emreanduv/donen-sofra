/* G158 — Android geri tuşu (Mr. Anduv! ortak modülü, kaynak emreanduv/emreanduv-tamga-yolu ortak/geri-tusu.js; birebir kopyalanır)
 * Testers Community (Tamga Yolu raporu, Aralık 2026): ana ekranda geri tuşu oyunu onaysız kapatıyordu.
 *
 * MainActivity geri tuşunda window.mrGeri() çağırır (ortak/geri-tusu-yay.py kurar); 'cik' dönerse uygulama kapanır.
 * Oyun kendi davranışını verir:  GeriTusu.kur({ geri: () => true/false })
 *   geri() true dönerse oyun işi halletti (menüyü kapattı, molaya aldı); false dönerse çıkış sorusu gelir.
 * Kurulmazsa her geri basışta kibar bir "Oyundan çıkılsın mı?" penceresi açılır (Hayır öne seçili).
 * Çıkmadan önce GeriTusu.kur({ kaydet }) verilmişse çağrılır. Oyun kendi soru kutusunu çizecekse { sor: async () => bool }.
 */
(function () {
  if (window.GeriTusu) return;
  let ayar = {}, acik = null;
  const en = () => {
    try {
      for (const k of ['dil', 'lang', 'mranduv-dil']) { const v = localStorage.getItem(k); if (v) return /en/i.test(v); }
    } catch (e) { /* depolama yok */ }
    return /^en/i.test(document.documentElement.lang || '');
  };
  const cik = () => { try { ayar.kaydet && ayar.kaydet(); } catch (e) { /* */ } if (window.MrAndroid) window.MrAndroid.cik(); };
  function pencere() {
    if (acik) return;
    const E = en();
    const d = document.createElement('div');
    d.setAttribute('role', 'dialog');
    d.style.cssText = 'position:fixed;inset:0;z-index:2147483646;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.55);font-family:inherit';
    d.innerHTML = '<div style="background:#f6ecd4;color:#1a120a;border:3px solid #1a120a;border-radius:14px;padding:20px 22px;max-width:80vw;text-align:center;box-shadow:0 8px 30px rgba(0,0,0,.5)">'
      + '<div style="font-size:18px;font-weight:700;margin-bottom:16px">' + (E ? 'Exit the game?' : 'Oyundan çıkılsın mı?') + '</div>'
      + '<div style="display:flex;gap:12px;justify-content:center">'
      + '<button data-g="h" style="font:inherit;font-size:16px;padding:10px 20px;border-radius:10px;border:2px solid #1a120a;background:#1a120a;color:#f6ecd4">' + (E ? 'No' : 'Hayır') + '</button>'
      + '<button data-g="e" style="font:inherit;font-size:16px;padding:10px 20px;border-radius:10px;border:2px solid #1a120a;background:transparent;color:#1a120a">' + (E ? 'Yes' : 'Evet') + '</button>'
      + '</div></div>';
    const kapat = () => { d.remove(); acik = null; };
    d.addEventListener('click', (e) => { const g = e.target.getAttribute && e.target.getAttribute('data-g'); if (g === 'h' || e.target === d) kapat(); if (g === 'e') { kapat(); cik(); } });
    document.body.appendChild(d); acik = d;
    const h = d.querySelector('[data-g="h"]'); h && h.focus();
  }
  window.mrGeri = function () {
    if (acik) { acik.remove(); acik = null; return 'tamam'; }   // pencere açıkken geri = Hayır
    try { if (ayar.geri && ayar.geri()) return 'tamam'; } catch (e) { /* oyun hatası çıkışı engellemesin */ }
    if (ayar.sor) { Promise.resolve(ayar.sor()).then((evet) => { if (evet) cik(); }); return 'tamam'; }
    pencere();
    return 'tamam';
  };
  window.GeriTusu = { kur(a) { ayar = Object.assign(ayar, a || {}); }, cik };
})();
