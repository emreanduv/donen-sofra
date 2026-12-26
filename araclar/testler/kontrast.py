#!/usr/bin/env python3
"""Okunurluk denetimi (G154): menülerde, pencerelerde ve SERVİS EKRANINDA her yazı, gerçekte üstünde durduğu zemine göre ölçülür.
Aydınlık ve koyu tema, Türkçe; dik telefon, yan çevrilmiş telefon ve masaüstü. Normal yazı en az 4,5:1, büyük/kalın en az 3:1.
İki ölçüm vardır:
 1. OLC: sayfadaki (HTML) yazılar. Gradyanda bütün duraklar, yarı saydam panelde hem parlak hem karanlık sahne denenir.
    Saydamlık (opacity) yazıya işlenir; pasif düğmeler de ölçülür (3:1), çünkü üstlerinde fiyat ve bölüm numarası yazar.
 2. TUVAL: oyunun tuvale çizdiği yazılar (sayaç, kasa, konuşma balonu, bahşiş, tabela, raf sayısı...). Her fillText
    çağrısında harflerin hemen çevresindeki gerçek pikseller okunur; en kötü %10'luk dilim sayılır. Yanıp sönen ya da
    solarak giden yazı, en belirgin anında ölçülür.
Kullanım: python3 araclar/testler/kontrast.py [www klasörü]. Sorun varsa, bir yazı ölçülemezse ya da servis ekranı
ölçülemezse çıkış 1. KARE=<klasör> verilirse her ekranın karesi yazılır."""
import json, mimetypes, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WWW = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(KOK, "www")
ADRES = "http://oyun.test/"
OLC = r"""() => {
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
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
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
  const cv = document.getElementById('c'), X = cv.getContext('2d'), asil = X.fillText, K = window.__kayit = { acik: false, liste: [] };
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v/12.92 : ((v+.055)/1.055)**2.4 }; return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2]) };
  const renk = s => { if (s[0] === '#') return [1,3,5].map(i => parseInt(s.substr(i,2),16)).concat(1); const p = s.match(/[\d.]+/g).map(Number); return [p[0],p[1],p[2],p.length > 3 ? p[3] : 1] };
  const M = document.createElement('canvas'), m = M.getContext('2d', { willReadFrequently: true });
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
    return enc ? asil.call(this, s, x, y, enc) : asil.call(this, s, x, y);
  };
}"""
def kos(ayar):
    tema, (en, boy, ad0) = ayar; cikti = []; servis = [0, 0]; hatalar = []; solan = set(); belirgin = set()
    kare = os.environ.get("KARE")
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--mute-audio"])
        yan = en == 844   # telefon dik açılır, oyun sırasında yan çevrilir (oyun kısa ekranda yerleşimi değiştirmez, tuval esner)
        ctx = b.new_context(viewport={"width": 390, "height": 844} if yan else {"width": en, "height": boy}, locale="tr-TR", device_scale_factor=1.5, reduced_motion="reduce")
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
        ilk = {"tema": tema, "lv": 40, "sinir38": 38, "coins": 7000, "best": 23, "ann": True, "rhKapali": True, "vox": False, "sfx": False, "mus": False,
               "shop": {"loc": 1, "up": {"music": 1, "seat": 2, "cap": 3}}}
        pg.add_init_script("if(!localStorage.ds_tema)Object.entries(%s).forEach(([k,v])=>localStorage.setItem('ds_'+k,JSON.stringify(v)))" % json.dumps(ilk))
        ev = lambda k: pg.evaluate("k=>window.__ev(k)", k)
        def cek(ad):
            if kare: pg.screenshot(path=os.path.join(kare, f"{tema}-{en}-" + re.sub(r"\W+", "_", ad) + ".png"))
        def olc(ad, enaz=1):
            pg.wait_for_timeout(120); s = pg.evaluate(OLC); sr = s["sorun"] + [f'ölçülemeyen yazı "{x}"' for x in s["atlanan"]]
            if s["olculen"] < enaz: sr.append(f"ekran ölçülemedi ({s['olculen']} yazı)")
            cikti.append((ad, s["olculen"], sr)); cek(ad); return s["olculen"]
        def tuval(ad, bekle):   # bekle: bu sahnede mutlaka çizilmesi gereken yazılar
            # yanıp sönen yazılar sırayla en belirgin olsun diye aynı sahne dört anda çizilir (ikincisi 'Bir rafa dokun'un en sönük anı)
            pg.evaluate("()=>{__kayit.liste=[];__kayit.acik=true}")
            ev("{const z=G.time;for(const a of [Math.PI/8,Math.PI*3/8,.5/.6,1/.6]){G.time=a;render()}G.time=z;render()}")
            l = pg.evaluate("()=>{__kayit.acik=false;return __kayit.liste}"); sr = []
            for k in l:
                if k["oran"] is None: sr.append(f'tuval: ölçülemeyen yazı "{k["s"]}"')
                elif k["a"] < .95: solan.add(k["s"]); continue
                elif k["oran"] < k["esik"]: sr.append(f'{k["oran"]:.2f} < {k["esik"]}  tuval {k["px"]:g}px  "{k["s"]}"  {k["renk"]}')
                belirgin.add(k["s"])
            for x in bekle:
                if not any(x in k["s"] for k in l): sr.append(f'tuval: beklenen yazı çizilmedi "{x}"')
            n = sum(k["oran"] is not None for k in l) // 5; cikti.append((ad, n, list(dict.fromkeys(sr)))); servis[0] += 1; servis[1] = n if servis[0] == 1 else min(servis[1], n); cek(ad)
        def don(yatay):
            if yan: pg.set_viewport_size({"width": en, "height": boy} if yatay else {"width": 390, "height": 844}); pg.wait_for_timeout(700)
        pg.goto(ADRES + "index.html"); pg.wait_for_timeout(900); pg.evaluate("()=>document.fonts.ready"); pg.evaluate(TUVAL); don(True)
        olc("dil", 3)
        pg.evaluate("()=>document.getElementById('lTR').click()")
        for i, a in (("tFree", "Serbest"), ("tCar", "Rota"), ("tShop", "Dükkanım")):
            pg.evaluate("i=>document.getElementById(i).click()", i); olc("menü " + a, 10)
        ev("home();$('grid').scrollTop=1e5;setTab('car')"); olc("menü Rota kilitli bölümler", 40)
        ev("bank=0;home();setTab('shop')"); olc("Dükkanım kasa boş", 12)
        ev("bank=9e6;SHOP={loc:5,up:{seat:2,speed:6,cap:12,chef:6,plates:9,music:4,decor:5}};home();setTab('shop')"); olc("Dükkanım zirve", 12)
        ev("NATIVE=true;home();setTab('car');paywall();$('pMsg').textContent=t('pErr')"); olc("Tam Sürüm (mağaza)", 20)
        ev("$('pay').classList.add('hide');NATIVE=false;home();paywall()"); olc("Tam Sürüm (web)", 15)
        ev("WebKilit.kapat();setTab('free');setAc();$('sRate').classList.remove('hide')"); olc("Ayarlar", 25)
        ev("$('bDel').click()"); olc("Ayarlar silme onayı", 25)
        ev("$('sOk').click();helpAc()"); olc("Nasıl Oynanır", 15)
        ev("$('hlReset').click()"); pg.wait_for_timeout(400); olc("bildirim (toast)", 16)
        ev("REH.atla();$('hlOk').click();$('raQ').textContent=t('rateQ');$('raYes').textContent=t('rateYes');$('raFeed').textContent=t('rateFeed');$('raLater').textContent=t('later');$('rate').classList.remove('hide')"); olc("puan sorusu", 15)
        ev("$('rate').classList.add('hide');mrGeri()"); pg.wait_for_timeout(150)
        olc("çıkış sorusu", 10); pg.evaluate("()=>{const h=document.querySelector('[data-g=h]');h&&h.click()}")
        # ---- servis ekranı: gerçek oyun başlatılır, sonra sahne durdurulup her yazı türü en belirgin anına getirilir
        don(False); ev("SHOP={loc:0,up:{}};layout();start('free')"); pg.wait_for_timeout(1200)
        for _ in range(6): ev("for(let i=0;i<20;i++)update(.05);tap(cols.x+cols.w*(Math.floor(Math.random()*5)+.5),cols.top+20)")
        ev("for(let i=0;i<30;i++)update(.05)")
        KUR = """((loc,dekor,kol,mod,dolu,balon,ruh)=>{SHOP={loc,up:{decor:dekor,seat:kol-4,music:1}};layout();newGame(mod,mod==='car'?7:1);
          if(mod==='free')G.cols.forEach(c=>{while(c.length<30)c.push(c[0])});
          for(let i=0;i<G.seats.length;i++){spawn(i);const c=G.seats[i];c.state='sit';c.t=1;c.left=7-i%3;c.w=pat(c)*ruh}
          const n=Math.round(G.cap*dolu);for(let i=0;i<n;i++)G.slots[i]={type:G.types[i%G.types.length]};
          G.served=8;G.pts=1840;G.miss=mod==='free'?2:0;G.stars=[5,4,3];G.hint=balon?0:1;
          if(balon){G.say=balon.map((k,i)=>({s:i%G.seats.length,k,st:4,l:1.2}));G.txt=G.seats.map((c,i)=>({x:SEAT[i].x,y:SEAT[i].y-20,v:'+126',l:1.19}))}
          PAUSE=true;FMAD='Mor Işıklı Yollar';FMT=performance.now()-2000;FM.durum=()=>({mod:'radyo'})})"""
        olc("servis (gerçek oyun)", 0); tuval("servis gerçek oyun", ["/", "Mr. Anduv!"])
        ay = [(l, d) for l in range(6) for d in (0, 5)]
        for i, (loc, dekor) in enumerate(ay):
            for mod, kol, dolu, balon, ruh in (("free", 4, .5, None, .2), ("car", 6, .8, ["tip", "late"], .7), ("car", 4, 1, ["thx", "angry", "leave"], .95)):
                ev(KUR + f"({loc},{dekor},{kol},'{mod}',{dolu},{json.dumps(balon)},{ruh})"); don(True); ev("FMT=performance.now()-2000")
                tuval(f"servis semt{loc} dekor{dekor} {mod}{kol}" + (" balon" if balon else ""), ["Mr. Anduv!", "FM", "2", "/"] + (["Bölüm 7", "+126"] if mod == "car" else ["Bir rafa dokun", "+"]))
                don(False)
        don(True); ev("REH.kapali=()=>false;REH.gor=()=>({});REH.goster('sabir')"); olc("rehber kartı", 4); ev("REH.kuyruk=[];REH.kapat();REH.kapali=()=>true")
        ev("toast(t('skipped'))"); pg.wait_for_timeout(400); olc("oyunda bildirim", 1)
        ev("mola(true)"); olc("mola", 9)
        ev("$('zSet').click()"); olc("mola Ayarlar", 25); ev("$('sOk').click();$('zHelp').click()"); olc("mola Nasıl Oynanır", 20); ev("$('hlOk').click();mola(false)")
        for r, mod in (("win", "car"), ("lose", "free"), ("gone", "free")):
            ev(f"$('res').classList.add('hide');G.mode='{mod}';G.served=12;G.over=null;end('{r}')"); pg.wait_for_timeout(1100); olc("sonuç " + r, 5)
        b.close()
    for x in solan - belirgin: cikti.append(("servis", 0, [f'tuval: "{x}" hiçbir sahnede tam belirgin olmadı, ölçülemedi']))
    if hatalar: cikti.append(("sayfa", 0, ["betik hatası: " + h for h in hatalar]))
    return f"{tema} {ad0} {en}x{boy}", servis, cikti
if __name__ == "__main__":
    ayar = [(t, e) for t in ("aydinlik", "koyu") for e in ((390, 844, "dik telefon"), (844, 390, "yan telefon"), (1280, 800, "masaüstü"))]
    hata = 0; ayri = set()
    with ThreadPoolExecutor(2) as h:
        for ad, (sahne, enaz), cikti in h.map(kos, ayar):
            print(f"== {ad}: {sum(c[1] for c in cikti)} yazı ölçüldü; servis ekranında {sahne} sahne, sahne başına en az {enaz} tuval yazısı")
            if sahne < 37 or enaz < 6: hata += 1; print("  HATA: servis ekranı ölçülemedi")
            gor = set()
            for a, _, s in cikti:
                for x in s:
                    hata += 1; ayri.add(x.split("  ", 1)[-1])
                    if x not in gor: gor.add(x); print(f"  {a}: {x}")
    print(f"hata = {hata} (ayrı yazı: {len(ayri)})"); sys.exit(1 if hata else 0)
