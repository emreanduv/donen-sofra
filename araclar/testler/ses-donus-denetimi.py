#!/usr/bin/env python3
# Kaynak: emreanduv/kervan-yolu araclar/testler/ses-donus-denetimi.py (blob 0d66c1df6149b088842bf5056445a3f3c585536d)
"""Ses dönüş denetimi (Emre'nin kesin kuralı, 9 Aralık 2026): oyunu oynarken başka uygulamaya
(WhatsApp bildirimi, arama, kilit ekranı) geçip dönünce ses, müzik, efekt hiçbiri gitmez.

Telefonun yaptığını taklit eder: sayfa gizlenir, bütün AudioContext'ler askıya alınır (iOS'ta
"interrupted"), çalan <audio>/<video> durur; 8 sn sonra sayfa geri gelir. Dönüşten 2,5 sn sonra
bütün ses motorları "running" olmalı, durdurulan müzik yeniden çalmalı ve sesKurtar() bulunmalı.
Kullanım: python3 ses-donus-denetimi.py <www klasörü> [dil düğmesi metni] [başlat düğmesi seçicisi]
Çıkış kodu 0 = geçti, 1 = ses geri gelmedi. Yerel kabuk (iOS SesKoruyucu, Android onResume) ayrıca
cihazda denenir: oyna → bildirimi aç, yanıtla → oyuna dön → ses var mı.
"""
import sys, subprocess, time, socket, os
from playwright.sync_api import sync_playwright

kok = os.path.abspath(sys.argv[1]); dil = sys.argv[2] if len(sys.argv) > 2 else 'Türkçe'; basla = sys.argv[3] if len(sys.argv) > 3 else ''
s = socket.socket(); s.bind(('', 0)); port = s.getsockname()[1]; s.close()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '--bind', '127.0.0.1', str(port)], cwd=kok, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def _hazir():
    for _ in range(100):
        try: socket.create_connection(('127.0.0.1', port), 0.3).close(); return
        except OSError: time.sleep(0.1)
_hazir()
ok = True
try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 390, 'height': 844}, has_touch=True)
        hatalar = []; pg.on('pageerror', lambda e: hatalar.append(str(e)))
        pg.add_init_script("""(()=>{window.__ctx=[];for(const n of ['AudioContext','webkitAudioContext']){const O=window[n];if(!O)continue;
          const W=function(o){const c=o?new O(o):new O();window.__ctx.push(c);return c};W.prototype=O.prototype;Object.setPrototypeOf(W,O);window[n]=W}})()""")
        pg.goto(f'http://127.0.0.1:{port}/index.html', wait_until='domcontentloaded', timeout=90000); pg.wait_for_timeout(2500)
        try:
            pg.locator('button:visible', has_text=dil).first.click(timeout=3000)
        except Exception: pass
        pg.wait_for_timeout(1200)
        pg.mouse.click(195, 600); pg.wait_for_timeout(400)          # ilk dokunuş: ses motoru açılır
        if basla:
            try: pg.locator(basla).first.click(timeout=3000)
            except Exception: pg.evaluate(f"document.querySelector({basla!r})&&document.querySelector({basla!r}).click()")
        pg.wait_for_timeout(3000)
        once = pg.evaluate("window.__ctx.map(c=>c.state)")
        # arka plana git: telefon gibi
        pg.evaluate("""async()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});
          Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'hidden'});
          document.dispatchEvent(new Event('visibilitychange'));window.dispatchEvent(new Event('blur'));window.dispatchEvent(new Event('pagehide'));
          window.__medya=[...document.querySelectorAll('audio,video')].filter(m=>!m.paused);window.__medya.forEach(m=>m.pause());
          for(const c of window.__ctx){try{await c.suspend()}catch(e){}}}""")
        pg.wait_for_timeout(8000)
        # geri dön (yerel kabuk da sesKurtar() çağırır)
        pg.evaluate("""()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});
          Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'visible'});
          document.dispatchEvent(new Event('visibilitychange'));window.dispatchEvent(new Event('focus'));window.dispatchEvent(new Event('pageshow'));
          window.sesKurtar&&window.sesKurtar()}""")
        pg.wait_for_timeout(2500)
        sonra = pg.evaluate("window.__ctx.map(c=>c.state)")
        medya = pg.evaluate("(window.__medya||[]).map(m=>!m.paused)")
        kurtar = pg.evaluate("typeof window.sesKurtar==='function'")
        print('ses motoru önce :', once); print('ses motoru sonra:', sonra); print('müzik/video sürüyor:', medya, '· sesKurtar:', kurtar)
        if not once: print('UYARI: oyun bu denemede hiç ses motoru açmadı (başlat düğmesi verilmeli)')
        if not kurtar: ok = False; print('HATA: ses-kurtarici.js yüklenmemiş')
        if any(st != 'running' for st in sonra): ok = False; print('HATA: dönüşte uyanmayan ses motoru var')
        if not all(medya): ok = False; print('HATA: dönüşte duran müzik/video yeniden çalmadı')
        if hatalar: print('sayfa hataları:', hatalar[:3])
        b.close()
finally:
    srv.terminate()
print('GEÇTİ' if ok else 'KALDI'); sys.exit(0 if ok else 1)
