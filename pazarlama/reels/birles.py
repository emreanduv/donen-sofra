# Dönen Sofra 1.1 Reels: çekimler (out/NN, 1080×1920 kareler) + geçişler her 2 sn'lik ölçü başında + kartlar + oyunun kendi sesi (ses.py → ses.wav).
import json, subprocess, os
BAR = 2.0; D = 0.3
CIKTI = 'Donen-Sofra-Reels.mp4'
meta = [(s['ad'], s['bars'], i) for i, s in enumerate(json.load(open('plan.json')))]; N = len(meta); L = sum(b for _, b, _ in meta) * BAR
TR = ['fadewhite', 'slideleft', 'smoothleft', 'wipeup', 'circleopen', 'slideup', 'fade', 'smoothright']
def run(a):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + a); assert r.returncode == 0, a
segs = []
for i, (n, b, src) in enumerate(meta):
    ln = b * BAR + (D if i < N - 1 else 0); f = f'seg/{i:02d}-{n}.mp4'; os.makedirs('seg', exist_ok=True)
    if not os.path.exists(f):
        run(['-framerate', '30', '-i', f'out/{src:02d}/%04d.jpg', '-vf', f'scale=1080:1920,format=yuv420p,trim=duration={ln:.4f}',
             '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-r', '30', f + '.tmp.mp4']); os.rename(f + '.tmp.mp4', f)
    segs.append((f, ln))
inp = []; fl = []; cur = '0:v'; C = segs[0][1]
for f, _ in segs: inp += ['-i', f]
for j in range(1, N):
    fl.append(f"[{cur}][{j}:v]xfade=transition={TR[(j - 1) % len(TR)]}:duration={D}:offset={C - D:.4f}[x{j}]"); cur = f'x{j}'; C += segs[j][1] - D
fl.append(f"[{cur}]format=yuv420p[v]")
run(inp + ['-filter_complex', ';'.join(fl), '-map', '[v]', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-r', '30', 'govde.tmp.mp4']); os.rename('govde.tmp.mp4', 'govde.mp4')
cut = [0]; [cut.append(cut[-1] + b * BAR) for _, b, _ in meta]
ovs = []
for i, (n, b, _) in enumerate(meta):
    a, e = cut[i], cut[i + 1]
    if n == 'son': ovs.append(('son', a, L))
    else: ovs.append((n, a, e))
inp = ['-i', 'govde.mp4', '-i', 'ses.wav']   # ses: oyunun kendi müziği ve efektleri (ses.py)
f = []
for j, (n, a, b) in enumerate(ovs):
    inp += ['-loop', '1', '-t', f'{L:.4f}', '-i', f'ov-{n}.png']
    fin = '' if j == 0 else f",fade=t=in:st={a + .05:.3f}:d=0.3:alpha=1"
    fo = '' if n == 'son' else f",fade=t=out:st={b - 0.25:.3f}:d=0.25:alpha=1"
    f.append(f"[{2 + j}:v]format=rgba{fin}{fo}[o{j}]")
cur = '0:v'
for j in range(len(ovs)): f.append(f"[{cur}][o{j}]overlay=0:0:shortest=1[v{j}]"); cur = f'v{j}'
f.append(f"[{cur}]format=yuv420p[vo]")
f.append("[1:a]aresample=48000[ao]")
run(inp + ['-filter_complex', ';'.join(f), '-map', '[vo]', '-map', '[ao]', '-t', f'{L:.4f}', '-c:v', 'libx264', '-b:v', '6M', '-maxrate', '8M', '-bufsize', '12M', '-preset', 'slow', '-profile:v', 'high', '-r', '30',
           '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', 'reels.tmp.mp4'])
os.rename('reels.tmp.mp4', CIKTI); print('ok', L)
