#!/usr/bin/env python3
"""Verilerimi sil denetimi: silinen kayıt geri gelmez.

Gerçek düğmelerle, tarayıcının gerçek deposunda sınar:
 1. Soru: Vazgeç öne seçili; Enter, Esc, oyun kolunda B ve Android geri tuşu vazgeçer, hiçbir şey silinmez.
 2. Mola → Ayarlar'dan ve ana menüden silme; silinirken gizlenme, pagehide ve dondurma.
 3. 7 sn bekleme ve yepyeni sayfa: oyun kaydı ve ayarlar yok, dil soruluyor, Tam Sürüm duruyor.
 4. Oyunu süren ikinci sekme kaydı geri yazmaz, yeniden açılır; sekme donuksa (olay gelmediyse) da yazmaz.
 5. Silmeden sonra yeni oyun yeniden kaydeder.
Kullanım: python3 araclar/testler/silme-denetimi.py [www]   (çıkış 0 = geçti)
"""
import json, mimetypes, os, sys
from playwright.sync_api import sync_playwright

WWW = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'www'))
ADRES = 'http://oyun.test/'
ORTAK = ['mranduv_ses_ayar', 'mranduv_grafik', 'mranduv_grafik_oto', 'mrAnduvTitresim', 'mranduv_yazi']
sonuc = []

def kontrol(ad, kosul, ayrinti=''):
    sonuc.append((ad, bool(kosul)))
    print(('✓ ' if kosul else '✗ ') + ad + (f'  ({ayrinti})' if ayrinti and not kosul else ''), flush=True)

def ver(route):
    u = route.request.url.split('?')[0]
    if not u.startswith(ADRES): return route.abort()
    y = os.path.join(WWW, u[len(ADRES):] or 'index.html')
    if not os.path.isfile(y): return route.fulfill(status=404, body='')
    g = open(y, 'rb').read()
    if y.endswith('index.html'): g = g.replace(b'<script>\n{', b'<script>\n{window.__ev=k=>eval(k);', 1)
    route.fulfill(body=g, content_type=mimetypes.guess_type(y)[0] or 'application/octet-stream')

with sync_playwright() as p:
    b = p.chromium.launch(args=['--mute-audio'])
    hatalar = []

    def baglam():
        c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, reduced_motion='reduce'); c.route('**/*', ver)
        c.set_default_timeout(20000); return c
    def ac(c, sagir=False):   # sagir: silme haberi (storage olayı) bu sekmeye hiç ulaşmaz
        pg = c.new_page()
        if sagir: pg.add_init_script("addEventListener('storage',e=>e.stopImmediatePropagation(),true)")
        pg.on('pageerror', lambda e: hatalar.append(str(e))); pg.goto(ADRES + 'index.html'); pg.wait_for_function('()=>!!window.__ev'); return pg
    ev = lambda pg, k: pg.evaluate('k=>window.__ev(k)', k)
    depo = lambda pg: pg.evaluate('()=>({...localStorage})')
    def hazirla(c):   # ilerlemesi, ayarları ve satın alması olan oyuncu, süren bir oyunda
        pg = ac(c)
        pg.evaluate("o=>{for(const k of o)localStorage.setItem(k,k==='mranduv_grafik'?'dusuk':'{\"muzik\":false}');localStorage.mrAnduvFM='{\"acik\":true,\"vol\":0.55,\"son\":7}';localStorage.ds_coins='777';localStorage.ds_lv='9';localStorage.ds_full='true';localStorage.ds_rhKapali='true'}", ORTAK)
        pg.reload(); oyna(pg); return pg
    def oyna(pg):
        pg.click('#lTR'); pg.click('#tFree'); pg.click('#bFree'); pg.wait_for_function("()=>JSON.parse(localStorage.ds_run||'null')")
    def sor(pg, yer):
        pg.evaluate('()=>{window.__eski=1}')   # sayfa yenilenince kaybolur
        pg.click('#back'); pg.click('#zSet' if yer == 'mola' else '#zMenu')
        if yer == 'menü': pg.click('#bSet')
        pg.click('#bDel')
    def sil(pg):
        if pg.query_selector('#siYes'): pg.click('#siYes')
        else: pg.click('#bDel')   # eski sürüm: ikinci dokunuş
    def yenilendi(pg):
        try: pg.wait_for_function('()=>!window.__eski&&!!window.__ev', timeout=6000); return True
        except Exception: return False
    def temiz(ad, c, pg):
        d = depo(pg); kalan = [k for k in d if k in ORTAK or (k.startswith('ds_') and k not in ('ds_full',) and not (k == 'ds_run' and d[k] == 'null'))]
        izin = {'ds_sinir38'}   # açılışta yeniden hesaplanan varsayılan
        kontrol(ad + ': kayıt ve ayarlar silindi', not set(kalan) - izin, ', '.join(f'{k}={d[k][:40]}' for k in kalan))
        fm = json.loads(d.get('mrAnduvFM') or 'null') or {'acik': False, 'son': -1}   # açılışta varsayılanla yeniden yazılabilir
        kontrol(ad + ': radyo kaydı silindi', fm['son'] == -1 and not fm['acik'], str(fm))
        kontrol(ad + ': Tam Sürüm duruyor', d.get('ds_full') == 'true')
        y = ac(c); kontrol(ad + ': yepyeni sayfa dili sorar', y.is_visible('#lTR')); y.click('#lTR')
        kontrol(ad + ': yepyeni sayfada süren oyun yok', not y.is_visible('#bCont') and ev(y, 'bank') == 0, f"kasa {ev(y, 'bank')}"); y.close()

    # 1. Soru ve vazgeçme
    c = baglam(); pg = hazirla(c); ev(pg, "FM.ac()"); sor(pg, 'mola'); once = depo(pg)
    if pg.query_selector('#sil'):
        kontrol('soruda Vazgeç öne seçili', pg.evaluate("()=>document.activeElement.id") == 'siNo')
        gez = []
        for t in ('Tab', 'Tab', 'Shift+Tab'): pg.keyboard.press(t); gez.append(pg.evaluate('()=>document.activeElement.id'))
        kontrol('Tab soru penceresinden çıkmaz', gez == ['siYes', 'siNo', 'siYes'], str(gez)); pg.focus('#siNo')
        for ad, yap in (('Enter', lambda: pg.keyboard.press('Enter')), ('Esc', lambda: pg.keyboard.press('Escape')), ('Android geri', lambda: pg.evaluate('()=>mrGeri()')),
                        ('kolda B', lambda: pg.evaluate("()=>{const g={buttons:[{pressed:false},{pressed:true}]};navigator.getGamepads=()=>[g];setTimeout(()=>{g.buttons[1].pressed=false},400)}"))):
            if not pg.is_visible('#sil'): pg.click('#bDel')
            pg.wait_for_timeout(100); yap(); pg.wait_for_timeout(600)
            kontrol(ad + ' vazgeçer', not pg.is_visible('#sil') and pg.is_visible('#set') and pg.is_visible('#pau') and ev(pg, 'PAUSE') and depo(pg).get('ds_coins') == once['ds_coins'])
            kontrol(ad + ': odak silme düğmesine döner', pg.evaluate('()=>document.activeElement.id') == 'bDel')
        pg.click('#bDel')
    else: kontrol('silme sorusu kendi penceresinde', False)

    # 2-3. Moladan silme; silinirken gizlenme + pagehide + dondurma, 7 sn, yeni sayfa
    sil(pg)
    pg.evaluate("""()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'));
      dispatchEvent(new Event('pagehide'));document.dispatchEvent(new Event('freeze'));window.__ev('save()')}""")
    kontrol('mola: silinirken arka plan kaydı geri yazmaz', 'ds_run' not in depo(pg))
    kontrol('mola: sayfa yeniden açılır', yenilendi(pg)); pg.wait_for_timeout(7000); temiz('mola', c, pg)
    # 5. Yeni oyun yeniden kaydeder
    oyna(pg); pg.reload(); pg.click('#lTR'); kontrol('silmeden sonra yeni oyun kaydediliyor', pg.is_visible('#bCont')); c.close()

    # 4. Ana menüden silme; ikinci sekmede oyun sürüyor, üçüncüsüne depo olayı hiç ulaşmıyor (donuk sekme)
    c = baglam(); pg = hazirla(c); iki = ac(c); oyna(iki); uc = ac(c, True); oyna(uc)
    for s in (iki, uc): s.evaluate('()=>{window.__eski=1}')
    pg.bring_to_front(); sor(pg, 'menü'); sil(pg)
    kontrol('menü: sayfa yeniden açılır', yenilendi(pg))
    kontrol('ikinci sekme yeniden açılır', yenilendi(iki)); kontrol('olay ulaşmayan sekme de yeniden açılır', yenilendi(uc))
    pg.wait_for_timeout(7000); temiz('menü ve açık sekmeler', c, pg); c.close()
    kontrol('sayfa hatası yok', not hatalar, '; '.join(hatalar[:3])); b.close()

dusen = [a for a, k in sonuc if not k]
print(f'\n{len(sonuc) - len(dusen)}/{len(sonuc)} geçti' + (f" — BAŞARISIZ: {', '.join(dusen)}" if dusen else ''))
sys.exit(1 if dusen else 0)
