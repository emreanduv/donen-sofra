#!/usr/bin/env python3
"""Okunurluk denetimi (G154): menülerde, pencerelerde ve SERVİS EKRANINDA her yazı, gerçekte üstünde durduğu zemine göre ölçülür.
Aydınlık ve koyu tema, Türkçe ve İngilizce; dik telefon, baştan yan açılan telefon ve masaüstü. Normal yazı en az 4,5:1, büyük/kalın en az 3:1.
Her ekran kendi seçicisiyle ölçülür: o ekran açık, en üstte ve şart koşulan parçaları yazılı değilse hatadır; arkadaki yazı sayılmaz.
İki ölçüm vardır:
 1. OLC: sayfadaki (HTML) yazılar. Gradyanda bütün duraklar, yarı saydam panelde hem parlak hem karanlık sahne denenir.
    Saydamlık (opacity) yazıya işlenir; pasif düğmeler de ölçülür (3:1), çünkü üstlerinde fiyat ve bölüm numarası yazar.
 2. TUVAL: oyunun tuvale çizdiği yazılar (sayaç, kasa, konuşma balonu, bahşiş, tabela, raf sayısı...). Her fillText
    çağrısında harflerin hemen çevresindeki gerçek pikseller okunur; en kötü %10'luk dilim sayılır. Yanıp sönen ya da
    solarak giden yazı, en belirgin anında ölçülür. Konuşma balonunun yazısı kare bitince de yerinde mi diye bakılır.
Kullanım: python3 araclar/testler/kontrast.py [www klasörü]. Sorun varsa, bir yazı ölçülemezse ya da servis ekranı
ölçülemezse çıkış 1. KARE=<klasör> verilirse her ekranın karesi yazılır."""
import json, mimetypes, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WWW = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(KOK, "www")
# Yan telefonda radyoyu susturan kod 1.1.11 ile geldi; önceki sürümde bu sınama atlanır (ekrana yazılır)
RADYO = tuple(map(int, open(os.path.join(KOK, "store", "SURUM")).read().split()[0].split("."))) >= (1, 1, 11)
ADRES = "http://oyun.test/"
OLC = r"""([sec, sart]) => {
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v/12.92 : ((v+.055)/1.055)**2.4 }; return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2]) };
  const renkler = s => [...s.matchAll(/rgba?\(([^)]+)\)/g)].map(m => { const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [p[0],p[1],p[2],p.length>3?p[3]:1] });
  const kar = (u,a) => [0,1,2].map(i => u[i]*u[3]+a[i]*(1-u[3]));
  function zeminler(el) {   // olası zeminlerin listesi; altında yeterli dolgu yoksa null (yazı doğrudan sahnede)
    const kat = []; let ort = 0;
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e); let k = [];
      if (/url\(/.test(cs.backgroundImage)) return null;
      if (/gradient/.test(cs.backgroundImage)) k = renkler(cs.backgroundImage);
      const c = renkler(cs.backgroundColor)[0]; if (!k.length && c && c[3] > 0) k = [c];
      if (!k.length || e === document.body || e === document.documentElement) continue;
      kat.push(k); ort = 1-(1-ort)*(1-Math.min(...k.map(x => x[3]))); if (ort > .985) break;
    }
    if (ort < .5) return null;
    let z = [[255,255,255],[0,0,0]];
    for (const k of kat.reverse()) z = z.flatMap(a => k.map(u => kar(u,a))).filter((v,i,l) => l.findIndex(o => o.join() === v.join()) === i).slice(0,64);
    return z;
  }
  // Yazının kendi zeminiyle arasındaki saydamlık: dolgusu olan ilk ata dahil edilmez (o, yazıyla birlikte solar)
  const solma = el => { let o = 1; for (let e = el; e; e = e.parentElement) { const s = getComputedStyle(e); if (/gradient|url/.test(s.backgroundImage) || (renkler(s.backgroundColor)[0]||[0,0,0,0])[3] > 0) break; o *= +s.opacity } return o };
  const sorun = [], atlanan = [], gor = new Set(); let olculen = 0;
  // Ekran gerçekten açık mı: görünür, ortasında kendisi var, şart koşulan her parça görünür ve yazılı
  const gorunur = e => { const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false; for (let q = e; q; q = q.parentElement) { const c = getComputedStyle(q); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity < .05) return false } return true };
  const kok = [...document.querySelectorAll(sec)].find(gorunur);
  if (!kok) return { olculen, sorun: [`ekran açılmadı (${sec})`], atlanan };
  { const r = kok.getBoundingClientRect(), eski = kok.style.pointerEvents; kok.style.pointerEvents = 'auto';
    const u = document.elementFromPoint((Math.max(0,r.left)+Math.min(innerWidth,r.right))/2, (Math.max(0,r.top)+Math.min(innerHeight,r.bottom))/2); kok.style.pointerEvents = eski;
    if (!u || !kok.contains(u)) sorun.push(`ekran en üstte değil (${sec})`) }
  for (const x of sart) { const e = kok.matches(x) ? kok : kok.querySelector(x); if (!e || !gorunur(e) || !e.textContent.trim()) sorun.push(`beklenen parça yok ya da boş (${x})`) }
  const w = document.createTreeWalker(kok, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) {
    const t = n.textContent.trim(), el = n.parentElement; if (!t || !el || gor.has(el) || /^(SCRIPT|STYLE|OPTION)$/.test(el.tagName)) continue; gor.add(el);
    const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue;
    let gizli = false, pasif = false; for (let e = el; e; e = e.parentElement) { const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) gizli = true; if (e.disabled) pasif = true; }
    if (gizli) continue;
    const cs = getComputedStyle(el), y = renkler(cs.color)[0], z = zeminler(el); if (!y || !z || y[3] === 0) { atlanan.push(t.slice(0,40)); continue } olculen++;
    y[3] *= solma(el);
    const oran = Math.min(...z.map(b => { const a = lum(kar(y,b)), c = lum(b); return (Math.max(a,c)+.05)/(Math.min(a,c)+.05) }));
    const px = parseFloat(cs.fontSize), esik = pasif || px >= 24 || (+cs.fontWeight >= 700 && px >= 18.66) ? 3 : 4.5;
    if (oran < esik) { let k = el; while (k && !k.id) k = k.parentElement; sorun.push(`${oran.toFixed(2)} < ${esik}  #${k ? k.id : '?'} .${(''+el.className).slice(0,20)}${pasif ? ' (pasif)' : ''}  "${t.slice(0,40)}"  ${cs.color}`) }
  }
  return { olculen, sorun, atlanan };
}"""
# Tuval yazıları: fillText'ten hemen önceki pikseller (varsa kontur dahil) harfin 1,5 px çevresinde okunur.
TUVAL = r"""() => {
  const cv = document.getElementById('c'), X = cv.getContext('2d'), asil = X.fillText, K = window.__kayit = { acik: false, balon: [], liste: [], izler: [], ortulen: [] };
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v/12.92 : ((v+.055)/1.055)**2.4 }; return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2]) };
  const renk = s => { if (s[0] === '#') return [1,3,5].map(i => parseInt(s.substr(i,2),16)).concat(1); const p = s.match(/[\d.]+/g).map(Number); return [p[0],p[1],p[2],p.length > 3 ? p[3] : 1] };
  const M = document.createElement('canvas'), m = M.getContext('2d', { willReadFrequently: true });
  // Kare bitince: balon yazısının harf pikselleri hâlâ çizildiği gibi mi?
  K.kareBitti = () => { for (const z of K.izler) { const n = X.getImageData(z.x, z.y, z.g, z.h).data; let t = 0, f = 0;
      for (let i = 0; i < z.d.length; i += 4) if (z.d[i] + z.d[i+1] + z.d[i+2] < 300) { t++; if (Math.abs(n[i]-z.d[i]) + Math.abs(n[i+1]-z.d[i+1]) + Math.abs(n[i+2]-z.d[i+2]) > 60) f++ }
      if (f > t * .03) K.ortulen.push(z.s) } K.izler = [] };
  const ciz = (c, s, x, y, enc) => enc ? asil.call(c, s, x, y, enc) : asil.call(c, s, x, y);
  X.fillText = function (s, x, y, enc) {
    if (K.acik && String(s).trim()) {
      const T = this.getTransform(), o = this.measureText(s), k = enc && o.width > enc ? enc / o.width : 1, pay = 4;
      const x0 = Math.max(0, Math.floor((x - o.actualBoundingBoxLeft * k - pay) * T.a + T.e)), x1 = Math.min(cv.width, Math.ceil((x + o.actualBoundingBoxRight * k + pay) * T.a + T.e));
      const y0 = Math.max(0, Math.floor((y - o.actualBoundingBoxAscent - pay) * T.d + T.f)), y1 = Math.min(cv.height, Math.ceil((y + o.actualBoundingBoxDescent + pay) * T.d + T.f));
      const g = x1 - x0, h = y1 - y0, R = cv.getBoundingClientRect(), olcek = Math.min(R.width / cv.width, R.height / cv.height) * T.d;
      const px = parseFloat(this.font.match(/([\d.]+)px/)[1]) * olcek, kal = +(this.font.match(/^\d+/) || [this.font.includes('bold') ? 700 : 400])[0];
      const kayit = { s: String(s), px: +px.toFixed(1), renk: this.fillStyle, a: this.globalAlpha, esik: px >= 24 || (kal >= 700 && px >= 18.66) ? 3 : 4.5, oran: null };
      if (g > 2 && h > 2) {
        const z = this.getImageData(x0, y0, g, h).data;
        M.width = g; M.height = h; m.setTransform(T.a, T.b, T.c, T.d, T.e - x0, T.f - y0); m.font = this.font; m.textAlign = this.textAlign; m.textBaseline = this.textBaseline;
        enc ? m.fillText(s, x, y, enc) : m.fillText(s, x, y);
        const d = m.getImageData(0, 0, g, h).data, r = Math.max(1, Math.round(1.5 * T.d)), c = renk(this.fillStyle), al = c[3] * this.globalAlpha, halka = new Uint8Array(g * h), oran = [];
        for (let j = 0; j < h; j++) for (let i = 0; i < g; i++) if (d[(j*g+i)*4+3] > 200)
          for (let v = Math.max(0, j-r); v <= Math.min(h-1, j+r); v++) for (let u = Math.max(0, i-r); u <= Math.min(g-1, i+r); u++) halka[v*g+u] = 1;
        for (let i = 0; i < g*h; i++) if (halka[i] && d[i*4+3] < 20) { const b = [z[i*4], z[i*4+1], z[i*4+2]], A = lum(b.map((v,q) => c[q]*al + v*(1-al))), B = lum(b); oran.push((Math.max(A,B)+.05)/(Math.min(A,B)+.05)) }
        if (oran.length > 8) { oran.sort((p,q) => p-q); kayit.oran = oran[Math.floor(oran.length * .1)] }
      }
      K.liste.push(kayit);
    }
    ciz(this, s, x, y, enc);
    if (K.balon.includes(s) && this.globalAlpha > .95) {
      const T = this.getTransform(), g = this.measureText(s).width, z = { s, x: Math.round((x-g/2)*T.a+T.e), y: Math.round((y-8)*T.d+T.f), g: Math.round(g*T.a), h: Math.round(16*T.d) };
      z.d = X.getImageData(z.x, z.y, z.g, z.h).data; K.izler.push(z);
    }
  };
}"""
def kos(ayar):
    tema, (en, boy, ad0), dil = ayar; cikti = []; servis = [0, 0, 0]; hatalar = []; solan = set(); belirgin = set()
    kare = os.environ.get("KARE")
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--mute-audio"])
        yan = en == 844   # baştan yan açılır; servis kartı ölçülür, sonra telefon dik çevrilip yerleşimin yenilendiğine bakılır
        ctx = b.new_context(viewport={"width": en, "height": boy}, locale="tr-TR", device_scale_factor=1.5, reduced_motion="reduce")
        def ver(route):   # dosyalar diskten; dış adres yok. Oyunun kapalı kapsamına ölçüm için kapı açılır (yalnız bellekte)
            u = route.request.url.split("?")[0]
            if not u.startswith(ADRES): return route.abort()
            y = os.path.join(WWW, u[len(ADRES):] or "index.html")
            if not os.path.isfile(y): return route.fulfill(status=404, body="")
            g = open(y, "rb").read()
            if y.endswith("index.html"):
                assert g.count(b"<script>\n{") == 1, "oyun betiğinin başı bulunamadı"
                g = g.replace(b"<script>\n{", b"<script>\n{window.__ev=k=>eval(k);")
            route.fulfill(body=g, content_type=mimetypes.guess_type(y)[0] or "application/octet-stream")
        ctx.route("**/*", ver)
        pg = ctx.new_page(); pg.on("pageerror", lambda e: hatalar.append(str(e)))
        pg.on("console", lambda m: hatalar.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)
        ilk = {"tema": tema, "lv": 40, "sinir38": 38, "coins": 7000, "best": 23, "ann": True, "rhKapali": True, "vox": False, "sfx": False, "mus": False,
               "shop": {"loc": 1, "up": {"music": 1, "seat": 2, "cap": 3}}}
        pg.add_init_script("if(!localStorage.ds_tema)Object.entries(%s).forEach(([k,v])=>localStorage.setItem('ds_'+k,JSON.stringify(v)))" % json.dumps(ilk))
        ev = lambda k: pg.evaluate("k=>window.__ev(k)", k)
        def bas(i):   # gerçek düğme; gizliyse ya da yoksa ekran da açılmaz, onu olc() söyler
            pg.evaluate("i=>{const e=document.getElementById(i);if(e&&e.offsetParent)e.click()}", i)
        def yaz(ad, n, sr): cikti.append((ad, n, list(dict.fromkeys(sr))))
        def sart(ad, k, ne):
            if not ev('(()=>{try{return !!(' + k + ')}catch(e){return false}})()'): yaz(ad, 0, [ne])
        def cek(ad):
            if kare: pg.screenshot(path=os.path.join(kare, f"{tema}-{dil}-{en}-" + re.sub(r"\W+", "_", ad) + ".png"))
        def olc(ad, sec, parca=(), enaz=1):   # yalnız sec ekranının yazıları
            pg.wait_for_timeout(120); s = pg.evaluate(OLC, [sec, list(parca)]); sr = s["sorun"] + [f'ölçülemeyen yazı "{x}"' for x in s["atlanan"]]
            if s["olculen"] < enaz: sr.append(f"ekran ölçülemedi ({s['olculen']} yazı, en az {enaz} beklenir)")
            yaz(ad, s["olculen"], sr); cek(ad)
        def ortu(ad):
            o = pg.evaluate("()=>{const o=__kayit.ortulen;__kayit.ortulen=[];return [...new Set(o)]}")
            if o: yaz(ad, 0, [f'balon yazısının üstü örtülü "{x}"' for x in o])
        def tuval(ad, bekle):   # bekle: bu sahnede mutlaka çizilmesi gereken yazılar
            # yanıp sönen yazılar sırayla en belirgin olsun diye aynı sahne dört anda çizilir (ikincisi 'Bir rafa dokun'un en sönük anı)
            pg.evaluate("()=>{__kayit.liste=[];__kayit.acik=true}")
            ev("{const z=G.time;for(const a of [Math.PI/8,Math.PI*3/8,.5/.6,1/.6,z]){G.time=a;__kayit.izler=[];render();__kayit.kareBitti()}}")
            l = pg.evaluate("()=>{__kayit.acik=false;return __kayit.liste}"); sr = []
            for k in l:
                if k["oran"] is None: sr.append(f'tuval: ölçülemeyen yazı "{k["s"]}"')
                elif k["a"] < .95: solan.add(k["s"]); continue
                elif k["oran"] < k["esik"]: sr.append(f'{k["oran"]:.2f} < {k["esik"]}  tuval {k["px"]:g}px  "{k["s"]}"  {k["renk"]}')
                belirgin.add(k["s"])
            for x in bekle:
                if not any(x in k["s"] for k in l): sr.append(f'tuval: beklenen yazı çizilmedi "{x}"')
            n = sum(k["oran"] is not None for k in l) // 5; yaz(ad, n, sr); servis[0] += 1; servis[1] = n if servis[0] == 1 else min(servis[1], n); ortu(ad); cek(ad)
        def cevir(w, h): pg.set_viewport_size({"width": w, "height": h}); pg.wait_for_timeout(700)
        pg.goto(ADRES + "index.html"); pg.wait_for_timeout(900); pg.evaluate("()=>document.fonts.ready"); pg.evaluate(TUVAL)
        olc("dil", "#langOv", ("#lTR", "#lEN"), 4)
        bas("lEN" if dil == "en" else "lTR"); sart("dil", f"lang==='{dil}'", "dil seçilmedi")
        pg.evaluate("b=>{__kayit.balon=b}", ev("['tip','thx','late','angry','leave'].map(t)"))
        for i, a, q in (("tFree", "Serbest", ("#fDesc", "#fBest", "#bFree")), ("tCar", "Rota", ("#cSub", "#cNow", ".lv.done")), ("tShop", "Dükkanım", ("#shopCur", "#shopNext", "#ups button", "#ups .own"))):
            bas(i); olc("menü " + a, "#home", ("#hT", "#how", "#made", "#bSet", "#bHelp") + q, 14)
        ev("home();$('grid').scrollTop=1e5;setTab('car')"); olc("menü Rota kilitli bölümler", "#home", (".lv.lock", ".lv:disabled"), 40)
        ev("bank=0;home();setTab('shop')"); olc("Dükkanım kasa boş", "#pShop", ("#ups button:disabled",), 12)
        ev("bank=9e6;SHOP={loc:5,up:{seat:2,speed:6,cap:12,chef:6,plates:9,music:4,decor:5}};home();setTab('shop')"); olc("Dükkanım zirve", "#pShop", ("#shopNext .best", "#ups .own"), 12)
        ev("NATIVE=true;home();setTab('car')"); olc("menü Tam Sürüm düğmesi", "#home", ("#bFull",), 40)
        bas("bFull"); olc("Tam Sürüm (mağaza)", "#pay", ("#pT", "#pD", "#pF li", "#pBuy", "#pRes", "#pNo"), 8)
        bas("pBuy"); olc("Tam Sürüm uyarısı", "#pay", ("#pMsg",), 9); bas("pNo")
        ev("NATIVE=false;home();setTab('car')"); pg.evaluate("()=>document.querySelector('.lv.lock:not(:disabled)').click()"); olc("Tam Sürüm (web)", ".wkPerde", ("h2", "p", ".wkAna", ".wkSonra", ".wkImza"), 6)
        pg.evaluate("()=>{const e=document.querySelector('.wkSonra');e&&e.click()}")
        bas("bSet"); ev("$('sRate').classList.remove('hide')"); olc("Ayarlar", "#set", ("#sT", ".srow", ".seg .on", "#sRate", "#sShare", "#sFeed", "#sHelp", "#bDel", "#sOk"), 25)
        bas("bDel"); olc("Ayarlar silme onayı", "#set", ("#bDel",), 25); sart("Ayarlar silme onayı", "$('bDel').textContent===t('delQ')", "onay sorusu çıkmadı"); bas("sOk")
        bas("bHelp"); olc("menü Nasıl Oynanır", "#help", ("#hlT", "#hlHow", "#hlTips b", "#hlKeys", "#hlLis", "#hlReset", "#hlOk"), 15)
        bas("hlReset"); pg.wait_for_timeout(400); olc("bildirim (toast)", "#toast"); ev("REH.atla()"); bas("hlOk")
        ev("{Object.assign(window,{Capacitor:{isNativePlatform:()=>true,getPlatform:()=>'ios',Plugins:{}}});puanSor();delete window.Capacitor}"); olc("puan sorusu", "#rate", ("#raQ", "#raYes", "#raFeed", "#raLater"), 5); bas("raLater")
        ev("mrGeri()"); pg.wait_for_timeout(150); olc("çıkış sorusu", "[role=dialog]:has([data-g=h])", ("[data-g=h]", "[data-g=e]"), 3); pg.evaluate("()=>{const h=document.querySelector('[data-g=h]');h&&h.click()}")
        # ---- servis ekranı: gerçek oyun başlatılır, sonra sahne durdurulup her yazı türü en belirgin anına getirilir
        ev("SHOP={loc:0,up:{}};layout();setTab('free')"); bas("bFree"); pg.wait_for_timeout(1200)
        if yan:
            KART = ("#dT", "#dD", "#dMenu")
            olc("yan telefon kartı", "#dik", KART, 3); z = ev("G.time"); pg.wait_for_timeout(500); sart("yan telefon", f"G.time==={z}", "kart açıkken oyun işliyor")
            # radyo: gerçek FM çekirdeği yerine açma/kapama sayan bir vekil; kart açıkken susar, dönünce sürer, oyuncunun kapattığı açılmaz
            if RADYO:
                ev("""{window.__fm={mod:'yok',ac:0};FM.hazir=()=>true;FM.durum=()=>({mod:__fm.mod});FM.ac=()=>{__fm.mod='radyo';__fm.ac++};FM.kapat=()=>{__fm.mod='yok'};
                  SHOP.up.music=1;st.set('muzik','radyo');musOn=true;musik()}""")
                sart("yan telefon", "DIK&&__fm.ac===0", "kart açıkken radyo başlıyor")
                cevir(390, 844); sart("dik çevrildi", "!DIK&&__fm.mod==='radyo'", "dönünce radyo sürmüyor")
                cevir(en, boy); sart("servisten yan çevrildi", "DIK&&__fm.mod==='yok'", "kart açıkken radyo çalıyor")
                ev("togMus();__fm.ac=0"); cevir(390, 844); pg.wait_for_timeout(1000); sart("dik çevrildi", "!DIK&&!musOn&&__fm.ac===0", "oyuncunun kapattığı müzik dönünce kendiliğinden açılıyor")
                ev("togMus();mola(true);radyo();__fm.ac=0"); cevir(en, boy); cevir(390, 844); sart("dik çevrildi", "PAUSE&&__fm.ac===0", "moladayken dönünce radyo açılıyor")
                ev("mola(false);musOn=false;radyo();SHOP.up.music=0;st.set('muzik','piyano')"); cevir(en, boy)
            cevir(390, 844); sart("dik çevrildi", "$('dik').classList.contains('hide')&&W===390&&H===844&&cv.width===585&&getComputedStyle(cv).visibility==='visible'", "yerleşim yenilenmedi")
            z = ev("G.time"); pg.wait_for_timeout(500); sart("dik çevrildi", f"G.time>{z}", "oyun kaldığı yerden sürmüyor")
        for _ in range(6): ev("for(let i=0;i<20;i++)update(.05);tap(cols.x+cols.w*(Math.floor(Math.random()*5)+.5),cols.top+20)")
        ev("for(let i=0;i<30;i++)update(.05)")
        KUR = """((loc,dekor,kol,mod,dolu,balon,ruh)=>{SHOP={loc,up:{decor:dekor,seat:kol-4,music:1}};layout();newGame(mod,mod==='car'?7:1);
          if(mod==='free')G.cols.forEach(c=>{while(c.length<30)c.push(c[0])});
          for(let i=0;i<G.seats.length;i++){spawn(i);const c=G.seats[i];c.state='sit';c.t=1;c.left=7-i%3;c.w=pat(c)*ruh}
          const n=Math.round(G.cap*dolu);for(let i=0;i<n;i++)G.slots[i]={type:G.types[i%G.types.length]};
          G.served=8;G.pts=1840;G.miss=mod==='free'?2:0;G.stars=[5,4,3];G.hint=balon?0:1;
          if(balon){G.say=balon.map((k,i)=>({s:i%G.seats.length,k,st:4,l:1.2}));G.txt=G.seats.map((c,i)=>({x:SEAT[i].x,y:SEAT[i].y-20,v:'+126',l:1.19}))}
          PAUSE=true;FMAD='Mor Işıklı Yollar';FMT=performance.now()-2000;FM.durum=()=>({mod:'radyo'})})"""
        ev("PAUSE=true;G.txt.forEach(x=>x.l=1.19)")   # rastgele tutarlar tam belirginken ölçülür
        tuval("servis gerçek oyun", ["/", "Mr. Anduv!"])
        # İngilizcede renk aynı, uzunluk değişir: dekorlu sahneler yalnız Türkçede; yan telefonda tek semt (yerleşim dik telefonla aynı)
        ay = [(l, d) for l in range(6) for d in ((0, 5) if dil == "tr" else (0,))]
        if yan: ay = [(5, 0)]
        servis[2] = 1 + 3 * len(ay); BOL, IPU = ev("t('lvl')+' 7'"), ev("t('hint')")
        for loc, dekor in ay:
            for mod, kol, dolu, balon, ruh in (("free", 4, .5, None, .2), ("car", 6, .8, ["tip", "late"], .7), ("car", 4, 1, ["thx", "angry", "leave"], .95)):
                ev(KUR + f"({loc},{dekor},{kol},'{mod}',{dolu},{json.dumps(balon)},{ruh})")
                tuval(f"servis semt{loc} dekor{dekor} {mod}{kol}" + (" balon" if balon else ""), ["Mr. Anduv!", "FM", "2", "/"] + ([BOL, "+126"] + ev(json.dumps(balon) + ".map(t)") if mod == "car" else [IPU, "+"]))
        # herkes aynı anda konuşursa: hiçbir balon örtülmez, sırası gelen her biri okunur
        ev(KUR + "(0,0,6,'car',.2,['angry','leave','thx','late','angry','tip'],.1)")
        # (her replik kendi kimliğiyle izlenir: beklerken silinen de, yarıda kesilen de sayılır; .3 sn arayla gelirler, eski balon kaymışken yenisi binmemeli)
        d = json.loads(ev("""(()=>{const iz=new Map();let bin=0;__kayit.izler=[];
          // altısı birden; sonra her koltukta, eskisi kayıp gitmek üzereyken ikinci replik
          for(const hep of [G.say.map((q,j)=>({...q,g:j*6})),...G.seats.map((_,s)=>[{s,k:'tip',st:5,g:0},{s,k:'thx',st:4,g:38}])]){hep.forEach(q=>{q.l=2.2;q.r=null;iz.set(q,{bek:0,gor:0})});G.say=[];
          for(let i=0;i<400&&(i<=38||G.say.length);i++){hep.forEach(q=>q.g===i&&G.say.push(q));G.say=G.say.filter(q=>(q.l-=.05)>0);G.txt=[];render();__kayit.kareBitti();
            G.say.forEach(q=>{const z=iz.get(q);if(!q.r)z.bek+=.05;else if(Math.min(q.l*2,(2.2-q.l)*6)>=.95)z.gor+=.05});
            const v=G.say.filter(q=>q.r).map(q=>[q.r.x,q.r.y-(2.2-q.l)*10,q.r.w]);v.forEach((m,j)=>v.slice(0,j).forEach(n=>{if(m[0]<n[0]+n[2]&&n[0]<m[0]+m[2])bin=Math.max(bin,50-Math.abs(m[1]-n[1]))}))}}
          return JSON.stringify({bin,iz:[...iz].map(([q,z])=>[t(q.k),z.bek,z.gor])})})()"""))
        g = [f'balon okunacak kadar durmadı "{x}" ({s:.2f} sn)' for x, _, s in d["iz"] if s < 1.4]; bek = max(x[1] for x in d["iz"])
        if d["bin"] > 0: g.append(f"balonlar birbirine {d['bin']:.1f} px biniyor")
        if bek > 4.5: g.append(f"replik {bek:.2f} sn bekliyor")
        if os.environ.get("AYRINTI"): print(tema, dil, en, d, flush=True)
        ortu("altı balon birden")
        if g: yaz("altı balon birden", 0, g)
        sart("altı balon birden", "G.say.length===0", "balonlar bitmiyor")
        ev("REH.kapali=()=>false;REH.gor=()=>({});REH.goster('sabir')"); olc("rehber kartı", "#coach", ("#cT", "#cD", "#cOk", "#cSkip"), 4); ev("REH.kuyruk=[];REH.kapat();REH.kapali=()=>true")
        ev("toast(t('skipped'))"); pg.wait_for_timeout(400); olc("oyunda bildirim", "#toast")
        ev("PAUSE=false")
        if en == 1280:   # alçak bilgisayar penceresi: oyun kilitlenmez, raflar kesilmez, dokunuş doğru rafa gider
            for w, h in ((844, 420), (900, 450), (320, 480), (1280, 519)):
                cevir(w, h); ad = f"alçak pencere {w}x{h}"; ev("newGame('free',1);REH.kapali=()=>true;for(let i=0;i<20;i++)update(.05)")
                sart(ad, "!DIK&&!KISA&&getComputedStyle(cv).visibility==='visible'", "oynanabilir pencere kilitlendi")
                sart(ad, "cols.bot<=H&&cols.bot-cols.top>=itemS*1.6&&cols.top>bar.y+bar.h", "raflar kesiliyor")
                sart(ad, "Math.abs(cv.width/cv.height-innerWidth/innerHeight)<.01", "sahne eğiliyor")
                k = pg.evaluate("()=>{const r=document.getElementById('c').getBoundingClientRect();return [r.width,r.height]}")
                x, y = json.loads(ev("(()=>{G.slots.fill(null);return JSON.stringify([(cols.x+cols.w*4.5)/W,(cols.top+itemS*.6)/H])})()"))
                pg.mouse.click(x * k[0], y * k[1]); sart(ad, "G.slots.filter(Boolean).length>=1", "rafa dokunuş işlemiyor")
                b0 = pg.evaluate("()=>{const r=document.getElementById('back').getBoundingClientRect();return r.top>=0&&r.left>=0&&r.width>=34}")
                if not b0: yaz(ad, 0, ["mola düğmesi görünmüyor"])
                cek(ad)
            cevir(en, boy); ev("PAUSE=false")
        if yan: cevir(en, boy); olc("servisten yan çevrildi", "#dik", KART, 3)
        ev("mola(true)"); olc("mola", "#pau", ("#zT", "#zD", "#zGo", "#zMenu", "#zHelp", "#zSet", "#zMus"), 9)
        bas("zSet"); olc("mola Ayarlar", "#set", ("#sT", ".srow", "#sOk"), 25); bas("sOk"); bas("zHelp"); olc("mola Nasıl Oynanır", "#help", ("#hlTips b", "#hlOk"), 15); bas("hlOk"); bas("zGo")
        for r, mod in (("win", "car"), ("lose", "free"), ("gone", "free")):
            ev(f"$('res').classList.add('hide');G.mode='{mod}';G.served=12;G.over=null;end('{r}')"); pg.wait_for_timeout(1100)
            olc("sonuç " + r, "#res", ("#rIc", "#rT", "#rD", "#rRetry", "#rMenu", "#rShare" if r != "gone" else "#rT") + (("#rNext",) if r == "win" else ()), 6)
        b.close()
    for x in solan - belirgin: cikti.append(("servis", 0, [f'tuval: "{x}" hiçbir sahnede tam belirgin olmadı, ölçülemedi']))
    if hatalar: cikti.append(("sayfa", 0, ["betik hatası: " + h for h in dict.fromkeys(hatalar)]))
    return f"{tema} {dil} {ad0} {en}x{boy}", servis, cikti
if __name__ == "__main__":
    ayar = [(t, e, d) for t in ("aydinlik", "koyu") for e in ((390, 844, "dik telefon"), (844, 390, "yan telefon"), (1280, 800, "masaüstü")) for d in ("tr", "en")]
    hata = 0; ayri = set()
    if not RADYO: print("radyo sınaması atlandı: sürüm 1.1.11'den eski")
    with ThreadPoolExecutor(2) as h:
        for ad, (sahne, enaz, plan), cikti in h.map(kos, ayar):
            print(f"== {ad}: {sum(c[1] for c in cikti)} yazı ölçüldü; {len({c[0] for c in cikti})} ekran, servis ekranında {sahne} sahne, sahne başına en az {enaz} tuval yazısı", flush=True)
            if sahne < 4 or sahne != plan or enaz < 6: hata += 1; print("  HATA: servis ekranı ölçülemedi")
            gor = set()
            for a, _, s in cikti:
                for x in s:
                    hata += 1; ayri.add(x.split("  ", 1)[-1])
                    if x not in gor: gor.add(x); print(f"  {a}: {x}")
    print(f"hata = {hata} (ayrı yazı: {len(ayri)})"); sys.exit(1 if hata else 0)
