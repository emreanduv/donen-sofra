#!/usr/bin/env python3
"""Dönen Sofra arka plan müziği: kodla sentezlenen yumuşak lokanta piyanosu (telifsiz, tamamen bize ait).
Kullanım: python3 piyano.py cikti.wav   (sonra ffmpeg ile m4a)"""
import sys, numpy as np
SR=44100; BPM=82; BEAT=60/BPM; BARS=32
rng=np.random.default_rng(1923)
def hz(m): return 440*2**((m-69)/12)
def note(m,dur,vel):
    f=hz(m); n=int(SR*(dur+2.2)); t=np.arange(n)/SR; out=np.zeros(n)
    B=0.00035; bright=0.6+0.4*vel
    for k in range(1,11):
        fk=k*f*np.sqrt(1+B*k*k)
        if fk>SR/2.2: break
        a=(1/k**1.5)*(bright**(k-1))
        d1=1.2+0.55*k+f/700; d2=0.35+0.08*k+f/2500
        env=0.6*np.exp(-t*d1)+0.4*np.exp(-t*d2)
        det=1+0.0007*(k%3-1)
        out+=a*env*(np.sin(2*np.pi*fk*t)+0.5*np.sin(2*np.pi*fk*det*t+0.3))
    att=np.minimum(1,t/0.004); out*=att
    rel=np.ones(n); off=int(SR*dur); rl=int(SR*0.25)
    if off<n:
        rel[off:off+rl]=np.linspace(1,0,min(rl,n-off)); rel[off+rl:]=0
    out*=rel
    click=rng.normal(0,1,int(SR*0.006))*np.linspace(1,0,int(SR*0.006))*0.02*vel
    out[:len(click)]+=click
    return out*vel*0.22
# F majör, yumuşak caz akorları (MIDI)
PROG=[[53,57,60,64],[50,57,60,65],[55,58,62,65],[48,58,62,64],
      [53,57,60,64],[45,55,60,64],[46,57,62,65],[48,55,58,64]]
SCALE=[60,62,64,65,67,69,72,74,76,77,79,81]
L=int(SR*BEAT*4*BARS); mixL=np.zeros(L+SR*4); mixR=np.zeros(L+SR*4)
def put(sig,start,pan):
    i=int(start*SR); e=min(i+len(sig),len(mixL)); s=sig[:e-i]
    mixL[i:e]+=s*(1-pan); mixR[i:e]+=s*(1+pan)
mel=6
for bar in range(BARS):
    ch=PROG[bar%8]; t0=bar*4*BEAT
    # bas: kök nota 1. ve 3. vuruşta
    put(note(ch[0]-12,BEAT*1.6,0.55),t0,-0.2); put(note(ch[0]-12+(7 if bar%2 else 0),BEAT*1.4,0.45),t0+2*BEAT,-0.2)
    # sol el: akor, 1 ve 2.5'ta hafif
    for j,m in enumerate(ch[1:]): put(note(m,BEAT*1.8,0.32),t0+0.02*j,-0.05)
    for j,m in enumerate(ch[1:]): put(note(m,BEAT*1.2,0.22),t0+2.5*BEAT+0.02*j,-0.05)
    # sağ el: akora yaslanan, boşluklu ezgi
    tones=[x for x in SCALE if (x%12) in [c%12 for c in ch]]
    pos=0.0
    while pos<4:
        if rng.random()<0.28: pos+=0.5; continue
        step=rng.choice([-2,-1,-1,0,1,1,2]); mel=int(np.clip(mel+step,0,len(SCALE)-1))
        m=SCALE[mel]
        if pos in (0.0,2.0) and tones: m=min(tones,key=lambda x:abs(x-m))
        d=rng.choice([0.5,0.5,1.0,1.5]) if bar%8!=7 else 1.0
        if bar%8==7 and pos>=2: d=4-pos
        put(note(m+12 if bar>=16 and rng.random()<0.3 else m,BEAT*d*0.95,0.42+0.12*rng.random()),t0+pos*BEAT,0.15)
        pos+=d
# döngü: kuyruğu başa ekle
mix=np.stack([mixL,mixR])
tail=mix[:,L:]; mix=mix[:,:L].copy(); mix[:,:tail.shape[1]]+=tail
# yankı (oda): gürültü tepkisiyle evrişim
ir_n=int(SR*1.6); tt=np.arange(ir_n)/SR
ir=rng.normal(0,1,(2,ir_n))*np.exp(-tt*3.2); ir[:,:int(SR*0.012)]=0
from numpy.fft import rfft, irfft
N=1<<int(np.ceil(np.log2(L+ir_n)))
wet=np.stack([irfft(rfft(np.concatenate([mix[c],mix[c][:ir_n]]),N)*rfft(ir[c],N),N)[:L+ir_n] for c in range(2)])
wet=wet[:,:L]+np.pad(wet[:,L:L+ir_n],((0,0),(0,L-ir_n)))  # döngüde yankı kuyruğu başa
wet/=np.abs(wet).max()+1e-9; dry=mix/(np.abs(mix).max()+1e-9)
out=0.78*dry+0.22*wet
# sıcak ton: hafif alçak geçiren
out=np.stack([np.convolve(c,np.ones(3)/3,'same') for c in out])
out=out/np.abs(out).max()*0.85
import wave
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out.T*32767).astype('<i2').tobytes()); w.close()
print('süre',L/SR,'sn')
