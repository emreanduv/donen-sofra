# Dönen Sofra Reels kartları (1080x1920 saydam PNG). Oyunun kendi yazı tipi (Baloo 2, OFL) ve renkleri (kırmızı, krem, ahşap).
# Latin aralığı fontsource'un resmî aralığıyla yazılır (Türkçe "ı" latin dosyasında).
import os, asyncio
from playwright.async_api import async_playwright
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = f'file://{KOK}/www/fonts/'; IMG = f'file://{KOK}/www/img/'
LAT = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'
EXT = 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF'
FF = ''.join(f"@font-face{{font-family:B;font-weight:{w};src:url({F}baloo-2-latin-{w}-normal.woff2);unicode-range:{LAT}}}"
             f"@font-face{{font-family:B;font-weight:{w};src:url({F}baloo-2-latin-ext-{w}-normal.woff2);unicode-range:{EXT}}}" for w in (600, 800))
CSS = f'''<style>{FF}
html,body{{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:B}}
.k{{position:absolute;left:50px;right:50px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:6px}}
.etk{{font-weight:800;font-size:38px;letter-spacing:.18em;color:#f6b73c;text-shadow:0 3px 0 #2a1408}}
.a{{font-weight:800;font-size:108px;line-height:1;color:#fff8ec;text-shadow:0 7px 0 #b3261f,0 12px 26px #000a}}
.b{{font-weight:800;font-size:50px;line-height:1.15;color:#fff8ec;text-shadow:0 4px 0 #2a1408,0 0 20px #2a1408cc;margin-top:10px}}
.ust{{position:absolute;left:0;right:0;top:0;height:560px;background:linear-gradient(#2a1408f2 0%,#2a1408b8 62%,#2a140800)}}
.ustk{{position:absolute;left:0;right:0;top:0;height:600px;background:linear-gradient(#2a1408f7 0%,#2a1408f2 70%,#2a140800)}}
.alt{{position:absolute;left:0;right:0;bottom:0;height:600px;background:linear-gradient(#2a140800,#2a1408b8 38%,#2a1408f2)}}
.yil{{display:inline-block;padding:6px 30px 2px;border:4px solid #f6b73c;border-radius:18px;background:#b3261fdd;font-weight:800;font-size:46px;letter-spacing:.12em;color:#fff8ec}}
</style>'''
def kart(yer, etk, a, b='', kati=False):
    ic = f'{etk}<div class="a">{a}</div>' + (f'<div class="b">{b}</div>' if b else '')
    return (f'<div class="{"ustk" if kati else "ust"}"></div><div class="k" style="top:96px">{ic}</div>' if yer == 'ust'
            else f'<div class="alt"></div><div class="k" style="bottom:120px">{ic}</div>')
E = lambda s: f'<div class="etk">{s}</div>'
Y = lambda s: f'<span class="yil">{s}</span>'
P = {}
P['kanca'] = kart('ust', E('BANT DÖNÜYOR'), 'Dönen Sofra', 'Misafirler seni bekliyor')
P['dokun'] = kart('ust', E('NASIL OYNANIR'), 'Rafa dokun', 'En üstteki tabak banda geçer')
P['kapar'] = kart('alt', E('SİPARİŞ'), 'Misafir kapar', 'Herkes kendi tabağını<br>önünden geçerken alır')
P['bahsis'] = kart('alt', E('HIZLI SERVİS'), 'Bahşiş ve<br>beş yıldız', '')
P['kizgin'] = kart('alt', E('DİKKAT'), 'Bekletme!', 'Sabrı tükenen misafir<br>kalkıp gider')
P['kazan'] = kart('ust', E('ROTA'), 'Bölümü bitir', 'Her bölümde daha çok misafir')
P['rota'] = kart('ust', Y('1923 BÖLÜM'), 'Lezzet rotası', 'Bölüm bölüm zorlaşan bir yolculuk', kati=True)
P['dukkan'] = kart('ust', E('DÜKKANINI BÜYÜT'), 'Üsküdar’dan<br>Boğaz’a', 'Moda, Bebek, Caddebostan, Nişantaşı', kati=True)
P['ses'] = kart('alt', E('YENİ GÜNCELLEME'), 'Sofranın sesi', 'Tabak, çatal, kasa, piyano<br>ve şefin sesi')
P['mola'] = kart('alt', E('YENİ: MOLA'), 'Bant durur', 'Sen dönene kadar misafirler bekler')
SUSHI = ''.join(f'<img src="{IMG}s{k}.webp" style="width:150px;height:150px;object-fit:contain;filter:drop-shadow(0 8px 6px #0006)">' for k in (1, 5, 7, 0, 3))
P['son'] = f'''<div style="position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 30%,#fff1d6,#e9b77a 55%,#7a3f17)"></div>
<div class="k" style="top:340px;gap:0">
<div style="display:flex;gap:10px">{SUSHI}</div>
<div style="font-weight:800;font-size:150px;line-height:1.05;color:#c8312f;text-shadow:0 8px 0 #ffd9a0,0 18px 30px #7a3f1755;margin-top:20px">Dönen Sofra</div>
<div style="font-weight:800;font-size:50px;color:#5a2e12;margin-top:6px">Sushi bandında servis yarışı</div>
<div style="margin-top:56px;display:inline-block;padding:20px 54px 14px;border:5px solid #f6b73c;border-radius:999px;font-weight:800;font-size:56px;background:#c8312f;color:#fff8ec;box-shadow:0 10px 0 #8a1f19">App Store</div>
<div style="font-weight:800;font-size:52px;color:#b3261f;margin-top:46px">Ücretsiz indir, hemen oyna</div>
<div style="font-weight:600;font-size:42px;color:#3b2412;margin-top:10px">iPhone ve iPad’de “Dönen Sofra” diye arat</div>
<div style="font-weight:600;font-size:42px;color:#3b2412;margin-top:8px">1923 bölüm · Reklamsız · İnternetsiz</div>
<div style="font-weight:600;font-size:42px;color:#3b2412;margin-top:8px">Türkçe ve İngilizce</div>
<div style="font-weight:800;font-size:56px;color:#b3261f;text-shadow:0 4px 0 #ffd9a0;margin-top:170px">Bir Mr. Anduv! yapımıdır.</div></div>'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--allow-file-access-from-files']); pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        for k, h in P.items():
            open('o.html', 'w').write('<!doctype html><html lang=tr><meta charset=utf-8>' + CSS + h)
            await pg.goto('file://' + os.path.abspath('o.html')); await pg.evaluate("document.fonts.load('800 40px B','ıİşŞğĞçÇöÖüÜ')")
            await pg.evaluate("document.fonts.load('600 40px B','ıİşŞğĞçÇöÖüÜ')"); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'ov-{k}.png', omit_background=True)
        await b.close(); os.remove('o.html')
asyncio.run(main()); print('ok')
