# Dönen Sofra · açıklamalı mağaza görselleri için ham kareler (P19, 23 Aralık 2026). reels-cek.py'nin sanal saat ve köprüsüyle.
# Kullanım: www içinde python3 -m http.server 8766 & ; python3 araclar/tanitim-ham.py  → store/tanitim/ham/<cihaz>-<dil>-<ad>.png
# Sonra: python3 <emreanduv-tamga-yolu>/ortak/magaza-cerceve.py store/tanitim/tanitim.json
# Oyun dosyası değişmez: index.html yalnız bu tarayıcıda, betik bloğunun sonuna bir köprü eklenerek verilir.
# (reels-cek.py) Plan: [{ad, kur:{loc,up,coins,lv,best}, bas:'free'|['car',n]|'home:<sekme>', nk, once, bot:true, js:'..', kare_js:'..'}]
import asyncio, os, sys, json, time
from playwright.async_api import async_playwright
URL = os.environ.get('URL', 'http://localhost:8766/index.html')
INIT = """(()=>{let __s=__TOHUM__>>>0;Math.random=()=>{__s=(__s+0x6D2B79F5)>>>0;let t=__s;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296};let T=0;const q=[];window.requestAnimationFrame=cb=>{q.push(cb);return q.length};window.cancelAnimationFrame=()=>{};
performance.now=()=>T;window.__T=()=>T;window.__tick=(ms,n)=>{for(let k=0;k<(n||1);k++){T+=ms;const c=q.splice(0);for(const f of c){try{f(T)}catch(e){console.error(e)}}}};
window.setTimeout=(f,ms,...a)=>{const due=T+(ms||0);const w=()=>{if(T>=due)f(...a);else q.push(w)};q.push(w);return 0};
const K=__KUR__;for(const k in K)localStorage.setItem('ds_'+k,JSON.stringify(K[k]));})();"""
# köprü: oyunun iç değişkenleri + ses günlüğü (oyunun çaldığı her ses, kare numarasıyla; videonun sesi bundan kurulur)
KOPRU = r"""
window.__sesler=[];window.__kare=-1;let __vt=-1e9;
const __sfx=sfx;sfx=function(k){window.__sesler.push([window.__kare,'sfx:'+k]);if(k==='win')setTimeout(()=>vox('harika',1),500)};  /* çekimde çalınmaz, yalnız yazılır: ses motorunun yükleme zamanına bağlı Math.random çağrıları çekimi tekrarlanamaz yapıyordu */
const __vox=vox;vox=function(k,pr=1){if(voxOn&&Math.random()<=pr){const n=performance.now();if(n-__vt>=4500){__vt=n;window.__sesler.push([window.__kare,'vox:'+k])}}};
window.__O={get G(){return G},tap,mola,home,pat,mood,setTab,start,shopUI,get cols(){return cols},get SEAT(){return SEAT},get itemS(){return itemS}};
"""
BOT = r"""window.__bot=()=>{const O=__O,G=O.G;if(!G||G.over)return;
 const on={};G.slots.forEach(s=>{if(s)on[s.type]=(on[s.type]||0)+1});
 const need={};G.seats.forEach((c,i)=>{if((window.__haric||[]).includes(i))return;if(c&&c.left>0&&c.state!=='done')need[c.type]=(need[c.type]||0)+c.left});
 const free=G.slots.filter(s=>!s).length;let best=-1,bs=-1e9;
 G.cols.forEach((c,k)=>{if(!c.length)return;const ty=c[0],d=(need[ty]||0)-(on[ty]||0);if(d<=0)return;const s=d*10+Math.random();if(s>bs){bs=s;best=k}});
 if(best<0&&free>G.cap*.55){const soon=new Set((G.queue||[]).slice(0,4).map(q=>q.type));
  G.cols.forEach((c,k)=>{if(!c.length)return;let r=0;while(r<c.length&&c[r]===c[0])r++;const s=(soon.has(c[0])?20:0)-r+Math.random();if(s>bs){bs=s;best=k}})}
 if(best<0)return;const cs=O.cols,x=cs.x+cs.w*(best+.5),y=cs.top+O.itemS*.5;O.tap(x,y);window.__dokun(x,y)};
window.__dokun=(x,y)=>{const d=document.createElement('i');d.className='__dk';d.style.left=x+'px';d.style.top=y+'px';d.dataset.t=__T();document.body.append(d)};
window.__dkGuncelle=()=>{document.querySelectorAll('.__dk').forEach(d=>{const a=(__T()-d.dataset.t)/450;if(a>=1){d.remove();return}
 d.style.transform=`translate(-50%,-50%) scale(${.6+a*.9})`;d.style.opacity=String(.85*(1-a))})};"""
CSS = ".__dk{position:fixed;z-index:99;width:58px;height:58px;border-radius:50%;background:rgba(255,255,255,.55);border:3px solid #fff;box-shadow:0 0 14px rgba(0,0,0,.35);pointer-events:none}"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN = json.load(open(os.path.join(ROOT, 'store/tanitim/sahneler.json'), encoding='utf-8'))
OUT = os.path.join(ROOT, 'store/tanitim/ham'); os.makedirs(OUT, exist_ok=True)
CIHAZ = {'iphone': (440, 956, 3), 'ipad': (1032, 1376, 2), 'play': (360, 640, 3)}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for s in [x for x in PLAN if not os.environ.get('YALNIZ') or x['ad'] in os.environ['YALNIZ'].split(',')]:
            for dil in ('tr', 'en'):
                for cz, (W, H, DSF) in CIHAZ.items():
                    pg = await b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=DSF)
                    await pg.add_init_script(INIT.replace('__TOHUM__', str(s.get('tohum', 1923))).replace('__KUR__', json.dumps(s.get('kur', {}), ensure_ascii=False)))
                    async def html(route):
                        r = await route.fetch(); t = await r.text(); j = t.rfind('}\n</script>')
                        await route.fulfill(response=r, body=t[:j] + KOPRU + t[j:])
                    await pg.route('**/index.html', html)
                    pg.on('pageerror', lambda e: print('HATA', str(e)[:200]))
                    await pg.goto(URL); await pg.wait_for_timeout(1200)
                    await pg.evaluate(BOT)
                    await pg.evaluate("d=>document.getElementById(d).click()", 'lTR' if dil == 'tr' else 'lEN')
                    for _ in range(10): await pg.evaluate("__tick(33.333)")
                    bas = s.get('bas', 'free')
                    if bas == 'free': await pg.evaluate("__O.start('free')")
                    elif isinstance(bas, list): await pg.evaluate("n=>__O.start('car',n)", bas[1])
                    elif bas.startswith('home:'): await pg.evaluate("t=>{__O.setTab(t)}", bas[5:])
                    await pg.wait_for_timeout(600)
                    if s.get('js'): await pg.evaluate(s['js'])
                    hz = s.get('hiz', 9)
                    for f in range(s.get('once', 0) + s.get('son', 40)):
                        if s.get('kare_js') and f >= s.get('once', 0): await pg.evaluate(s['kare_js'], f - s.get('once', 0))
                        if s.get('bot') and f % hz == 0: await pg.evaluate("__bot()")
                        await pg.evaluate("__tick(33.333)")
                    await pg.evaluate("document.querySelectorAll('.__dk').forEach(d=>d.remove())")
                    await pg.wait_for_timeout(300)
                    await pg.screenshot(path=os.path.join(OUT, f"{cz}-{dil}-{s['ad']}.png"))
                    await pg.close(); print(cz, dil, s['ad'], flush=True)
        await b.close()
asyncio.run(main())
