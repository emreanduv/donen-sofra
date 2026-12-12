# Dönen Sofra Reels sesi: yalnız oyunun kendi sesleriyle (Emre, 8 Aralık 2026: başka şarkı değil, oyunun sesleri).
# Müzik: oyunun piyanosu (www/muzik/piyano.m4a) baştan sona. Ortam: lokanta uğultusu (ses/ortam.mp3) oyun çekimlerinde.
# Efektler: çekimde oyunun çaldığı her ses (out/NN/sesler.json: kare, ad) aynı kareye, oyunun sfx() eşlemesiyle ve aynı kazançlarla;
# kayıt yerine sentez çalan sesler (kızgın, gidiş, zafer çanları) oyundaki bell()/glide() ile aynı. Şefin sesi: ses/tr_*.mp3. Çıktı: ses.wav
import json, os, subprocess, random
import numpy as np
SR = 48000; BAR = 2.0
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/www/'
random.seed(1923)
TAMPON = {}
def oku(yol):
    if yol not in TAMPON:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', KOK + yol, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
        TAMPON[yol] = np.frombuffer(r.stdout, np.float32).copy()
    return TAMPON[yol]
def hiz(x, r): return np.interp(np.arange(0, len(x), r), np.arange(len(x)), x).astype(np.float32)
def smp(liste, v): return hiz(oku('ses/' + random.choice(liste) + '.mp3'), .94 + random.random() * .12) * v   # oyundaki smp(): perde ±%6
def bell(f, d=.5, v=.08, dl=0):   # oyundaki bell()
    n = int((d + dl + .1) * SR); o = np.zeros(n, np.float32); t = np.arange(int((d + .05) * SR)) / SR; i0 = int(dl * SR)
    for k, a in ((1, 1), (2.76, .32), (5.4, .1)):
        dd = d / k ** .4; env = np.where(t < .004, t / .004, np.exp(np.log(.0004 / 1) * (t - .004) / dd)) * v * a
        env[t > dd + .004] = 0; o[i0:i0 + len(t)] += (np.sin(2 * np.pi * f * k * t) * env).astype(np.float32)
    return o
def glide(f1, f2, d, ty, v, dl=0):   # oyundaki glide()
    t = np.arange(int(d * SR)) / SR; fr = f1 * (f2 / f1) ** (t / d); ph = 2 * np.pi * np.cumsum(fr) / SR
    w = 2 / np.pi * np.arcsin(np.sin(ph)) if ty == 'triangle' else np.sin(ph)
    env = np.where(t < .01, t / .01 * v, v * np.exp(np.log(.0005 / v) * (t - .01) / (d - .01)))
    o = np.zeros(int((d + dl) * SR) + 1, np.float32); i0 = int(dl * SR); o[i0:i0 + len(t)] = w * env; return o
def topla(*p):
    n = max(len(x) for x in p); o = np.zeros(n, np.float32)
    for x in p: o[:len(x)] += x
    return o
def gec(x, dl): return np.concatenate([np.zeros(int(dl * SR), np.float32), x])
def sfx(k):   # oyundaki sfx() eşlemesi
    if k == 'put': return smp(['tabak1', 'tabak2'], .7)
    if k == 'eat': return smp(['catal1'], .45) if random.random() < .55 else glide(480, 300, .1, 'sine', .05)
    if k == 'pay': return topla(smp(['para1', 'para2'], .75), gec(smp(['mmm1', 'mmm2'], .7), .25) if random.random() < .5 else np.zeros(1, np.float32))
    if k == 'pay5': return topla(smp(['kasa1', 'kasa2'], .8), bell(2637, .9, .035, .3), gec(smp(['mmm1', 'mmm2'], .7), .35) if random.random() < .6 else np.zeros(1, np.float32))
    if k == 'meh': return glide(330, 280, .22, 'triangle', .05)
    if k == 'angry': return glide(210, 150, .3, 'triangle', .06)
    if k == 'leave': return topla(bell(659, .5, .05), bell(494, .7, .05, .18))
    if k == 'door': return smp(['kapi1'], .5)
    if k == 'lose': return topla(*[bell(f, .7, .05, i * .16) for i, f in enumerate([523, 440, 349, 262])])
    if k == 'win': return topla(*[bell(f, .9, .05, i * .11) for i, f in enumerate([523, 659, 784, 1047])])
    return np.zeros(1, np.float32)
plan = json.load(open('plan.json')); cut = [0.0]
for s in plan: cut.append(cut[-1] + s['bars'] * BAR)
L = cut[-1]; N = int(L * SR) + SR
ef = np.zeros(N, np.float32); ses = np.zeros(N, np.float32); orz = np.zeros(N, np.float32)
def koy(buf, x, t):
    i = int(t * SR); j = min(N, i + len(x))
    if 0 <= i < N: buf[i:j] += x[:j - i]
sayi = {}
for k, s in enumerate(plan):
    p = f'out/{k:02d}/sesler.json'
    if os.path.exists(p):
        for f, ad in json.load(open(p)):
            t = cut[k] + f / 30
            if f < 0 or t >= cut[k + 1] - 0.05: continue
            if ad.startswith('vox:'): koy(ses, oku(f'ses/tr_{ad[4:]}.mp3') * .9, t)
            else: koy(ef, sfx(ad[4:]), t)
            sayi[ad] = sayi.get(ad, 0) + 1
    if s.get('bas', 'free') == 'free' or isinstance(s.get('bas'), list):   # oyun ekranı: lokanta uğultusu (oyunda .55, 2,5 sn'de açılır)
        a, b = int(cut[k] * SR), int(cut[k + 1] * SR); orz[a:b] = .55
print('sesler', sayi)
def dongu(x, n, xf=SR // 2):
    o = np.zeros(n + len(x), np.float32); i = 0; yk = np.linspace(0, 1, xf).astype(np.float32)
    while i < n:
        seg = x.copy()
        if i > 0: seg[:xf] *= yk; o[i:i + xf] *= yk[::-1]
        o[i:i + len(seg)] += seg; i += len(x) - xf
    return o[:n]
# ortam: kesik kesik değil, oyun ekranlarında yumuşak açılıp kapanır
krn = np.ones(int(.6 * SR), np.float32) / int(.6 * SR); orz = np.convolve(orz, krn, 'same')
amb = dongu(oku('ses/ortam.mp3'), N) * orz
muz = dongu(oku('muzik/piyano.m4a'), N, SR) * .2 * 1.6
# konuşma çalarken müzik kısılır (oyunun kuralı)
duk = np.convolve((np.abs(ses) > .02).astype(np.float32), np.ones(int(.3 * SR), np.float32) / int(.3 * SR), 'same')
muz *= 1 - .45 * np.clip(duk * 3, 0, 1)
mix = (muz + amb * .55 + ef + ses)[:int(L * SR)]
k = int(1.6 * SR); mix[-k:] *= np.linspace(1, 0, k)
mix[:int(.05 * SR)] *= np.linspace(0, 1, int(.05 * SR))
pk = np.max(np.abs(mix)); mix = np.tanh(mix / pk * 1.4) / np.tanh(1.4) * 0.89
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-13:TP=-1.2:LRA=11', '-ac', '2', 'ses.wav'], input=mix.astype(np.float32).tobytes(), check=True)
print('ok', round(L, 2), 'sn')
