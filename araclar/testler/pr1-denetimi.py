#!/usr/bin/env python3
"""PR #1 (ChatGPT studio/sofra-polish-01 + Claude birleştirme düzeltmesi) davranış denetimi.

Tarayıcıda (Playwright, 390x844 dokunmatik) oyunu açar ve PR'ın dokunduğu davranışları sınar:
 1. Ses örneği sınırı: aynı anda en çok 14 örnek; biten örnek sayacı düşürür.
 2. Ses motoru yenilenince (arka plandan dönüş, SesKurtarici.yenidenKur) sayaç sıfırlanır,
    efektler yeniden çalar (afb3fae düzeltmesi; eskiden 14'te takılıp kalıcı susabilirdi).
 3. Aynı eylemde art arda aynı kayıt çalmaz (iki seçenek varken).
 4. Kayıt/geri yükleme: geçen süre (time), müşteri giriş sayaçları (tm) ve müşteri geçmişi (lr)
    korunur.
 5. Rehber kartı açıkken ve sütunların altına yapılan dokunuş oyuna geçmez.
 6. Parçacık sınırı 160; oyun yokken burst hata vermez.
 7. Ortam sesi, motor yenilenince yeniden kurulur.
Kullanım: python3 araclar/testler/pr1-denetimi.py   (çıkış 0 = geçti)
"""
import os, socket, subprocess, sys, time
from playwright.sync_api import sync_playwright

kok = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'www')
s = socket.socket(); s.bind(('', 0)); port = s.getsockname()[1]; s.close()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '--bind', '127.0.0.1', str(port)], cwd=kok,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def _hazir():
    for _ in range(100):
        try: socket.create_connection(('127.0.0.1', port), 0.3).close(); return
        except OSError: time.sleep(0.1)
_hazir()
sonuc = []

def kontrol(ad, kosul, ayrinti=''):
    sonuc.append((ad, bool(kosul), ayrinti))
    print(('✓ ' if kosul else '✗ ') + ad + (f'  ({ayrinti})' if ayrinti else ''))

try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True)
        def kanca(route):
            r = route.fetch(); g = r.text()
            g = g.replace('<script>\n{', '<script>\n{window.__ev=k=>eval(k);', 1)
            route.fulfill(response=r, body=g, headers={**r.headers, 'content-type': 'text/html; charset=utf-8'})
        ctx.route('**/index.html', kanca)
        pg = ctx.new_page()
        _ev = None
        hatalar = []
        pg.on('pageerror', lambda e: hatalar.append(str(e)))
        def ev(kod):
            kod = kod.strip()
            if kod.startswith('async'): kod = '(' + kod + ')()'
            elif kod.startswith('()=>'): kod = '(' + kod + ')()'
            return pg.evaluate('k=>window.__ev(k)', kod)
        pg.goto(f'http://127.0.0.1:{port}/index.html', wait_until='domcontentloaded', timeout=90000)
        pg.wait_for_timeout(2000)
        try: pg.click('#lTR', timeout=3000)
        except Exception: pass
        pg.wait_for_timeout(500)
        ev("start('free',1)")
        pg.wait_for_timeout(1500)
        # Ses motoru çalışsın, örnekler yüklensin
        ev("if(AC&&AC.state!=='running')AC.resume()")
        pg.wait_for_function("window.__ev&&window.__ev('SFXF.every(n=>SB[n]&&SB[n].ctx===AC)')", timeout=15000)

        # 1. Sınır 14
        r = ev("""()=>{for(let i=0;i<30;i++)smp(['tabak1','tabak2'],.01);return activeSamples}""")
        kontrol('aynı anda en çok 14 ses örneği', r == 14, f'activeSamples={r}')
        pg.wait_for_timeout(3000)
        r = ev("activeSamples")
        kontrol('biten örnekler sayacı düşürür', r == 0, f'3 sn sonra activeSamples={r}')

        # 2. Motor yenilenince
        ev("""()=>{for(let i=0;i<14;i++)smp(['para1','para2'],.01)}""")
        r = ev("""async()=>{const eski=AC;eski.close();AC=null;initAudio();await new Promise(r=>setTimeout(r,200));
            if(AC&&AC.state!=='running')await AC.resume();sbLoad();
            for(let i=0;i<60&&!SFXF.every(n=>SB[n]&&SB[n].ctx===AC);i++)await new Promise(r=>setTimeout(r,100));
            const once=activeSamples;const calindi=smp(['para1','para2'],.01);return {yeni:AC!==eski,once,sonra:activeSamples,calindi}}""")
        kontrol('motor yenilenince efektler yeniden çalar', r['yeni'] and r['calindi'] and r['sonra'] == 1, str(r))

        # 3. Art arda aynı kayıt yok
        r = ev("""()=>{let ayni=0,onc=null;for(let i=0;i<40;i++){activeSamples=0;smp(['kasa1','kasa2'],.001);
            const k=lastSample.get('kasa1|kasa2');if(k===onc)ayni++;onc=k}return ayni}""")
        kontrol('iki kayıt varken art arda aynısı çalmaz', r == 0, f'tekrar={r}')

        # 4. Kayıt / geri yükleme
        pg.wait_for_timeout(4000)
        # tek adımda: arada oyun döngüsü işlemesin
        r = ev("""()=>{const f=()=>({time:G.time,tm:G.tm.slice(),lr:JSON.stringify(G.lr||{}),served:G.served});
            const once=f();save();G=null;restore();return {once,sonra:f()}}""")
        once, sonra = r['once'], r['sonra']
        kontrol('kayıtta geçen süre korunur', abs(sonra['time'] - once['time']) < 1e-6, f"{once['time']:.2f} → {sonra['time']:.2f}")
        kontrol('kayıtta müşteri giriş sayaçları korunur', sonra['tm'] == once['tm'], f"{once['tm']} → {sonra['tm']}")
        kontrol('kayıtta müşteri geçmişi korunur', sonra['lr'] == once['lr'])

        # 5. Dokunuş korumaları
        r = ev("""()=>{const k=G.cols.findIndex(c=>c.length);if(k<0)return 'sütun boş';
            const x=cols.x+cols.w*(k+.5),y=(cols.top+cols.bot)/2,say=()=>G.slots.filter(Boolean).length;
            const a=say();REH.acik='deneme';tap(x,y);const b=say();REH.acik=null;
            tap(x,cols.bot+40);const c=say();tap(x,y);const d=say();return {a,b,c,d}}""")
        kontrol('rehber açıkken dokunuş oyuna geçmez', isinstance(r, dict) and r['b'] == r['a'], str(r))
        kontrol('sütun altına dokunuş oyuna geçmez', isinstance(r, dict) and r['c'] == r['a'], str(r))
        kontrol('normal dokunuş tabağı banda koyar', isinstance(r, dict) and r['d'] == r['a'] + 1, str(r))

        # 6. Parçacık sınırı
        r = ev("""()=>{for(let i=0;i<40;i++)burst(100,100,'#fff',20);const n=G.parts.length;
            const g=G;G=null;let hata=null;try{burst(1,1,'#fff',5)}catch(e){hata=String(e)}G=g;return {n,hata}}""")
        kontrol('parçacık sınırı 160', r['n'] <= 160, f"parts={r['n']}")
        kontrol('oyun yokken burst hata vermez', r['hata'] is None, str(r['hata']))

        # 7. Ortam sesi motor yenilenince
        pg.wait_for_timeout(3500)
        r = ev("""async()=>{const eski=AC;eski.close();AC=null;initAudio();if(AC.state!=='running')await AC.resume();
            for(let i=0;i<50;i++){await new Promise(r=>setTimeout(r,100));if(AMB&&AMB.ctx===AC&&AMB.s)break}
            return {kuruldu:!!(AMB&&AMB.ctx===AC&&AMB.s),yeni:AC!==eski}}""")
        kontrol('ortam sesi motor yenilenince yeniden kurulur', r['kuruldu'] and r['yeni'], str(r))

        kontrol('sayfa hatası yok', not hatalar, '; '.join(hatalar[:3]))
        b.close()
finally:
    srv.terminate()

basarisiz = [a for a, k, _ in sonuc if not k]
print(f"\n{len(sonuc) - len(basarisiz)}/{len(sonuc)} geçti" + (f" — BAŞARISIZ: {', '.join(basarisiz)}" if basarisiz else ''))
sys.exit(1 if basarisiz else 0)
