# -*- coding: utf-8 -*-
"""Kismet Stories montaj kütüphanesi (Agatha Christie, Aralık 2026)."""
import subprocess, re, json, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

FPS = 30
FB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FBL = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FS = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FR = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
if not os.path.exists(FR): FR = FS

def run(cmd):
    subprocess.run(cmd, check=True)

def dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).decode().strip())

def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.?!:])\s+', text) if s.strip()]

def silences(audio, noise="-35dB", d=0.22):
    out = subprocess.run(["ffmpeg", "-i", audio, "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    return list(zip(st, en))

def align(audio, sents, w=4.0):
    """Cümle başlangıçları: sessizlik adayları arasından dinamik programlama ile en iyi N-1 sınır."""
    D = dur(audio); sil = silences(audio, d=0.18)
    lead = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
    tail = D
    for a, b in sil:
        if b >= D - 0.05: tail = a
    C = [((a + b) / 2, b - a, b) for a, b in sil if a > lead + 0.1 and b < tail - 0.05]
    N = len(sents); L = [len(x) + 3 for x in sents]; r = (tail - lead) / sum(L)
    M = len(C); INF = 1e18
    if M < N - 1: raise SystemExit(f"yetersiz sessizlik {M} < {N-1}")
    def cost(k, p, q):
        e = L[k] * r; return ((q - p) - e) ** 2 / e
    dp = [[INF] * M for _ in range(N - 1)]; bk = [[-1] * M for _ in range(N - 1)]
    for j in range(M): dp[0][j] = cost(0, lead, C[j][0]) - w * min(C[j][1], 1.0)
    for i in range(1, N - 1):
        best = INF; bj = -1
        for j in range(i, M):
            # dp[i][j] = min_{j'<j} dp[i-1][j'] + cost(i, C[j'], C[j])
            m = INF; mj = -1
            for jp in range(i - 1, j):
                v = dp[i - 1][jp]
                if v >= INF: continue
                v += cost(i, C[jp][0], C[j][0])
                if v < m: m = v; mj = jp
            dp[i][j] = m - w * min(C[j][1], 1.0); bk[i][j] = mj
    last = min(range(M), key=lambda j: dp[N - 2][j] + cost(N - 1, C[j][0], tail) if dp[N - 2][j] < INF else INF)
    idx = [last]
    for i in range(N - 2, 0, -1): idx.append(bk[i][idx[-1]])
    idx.reverse()
    starts = [lead] + [C[j][2] - 0.08 for j in idx]
    return starts, tail, D

# ---------- görsel üretimi ----------
def _font(path, size):
    return ImageFont.truetype(path, size)

def compose_canvas(img_path, W, H, crop=None, fit_h=0.93, fit_w=0.92, color=True, bg_dim=0.35):
    im = Image.open(img_path).convert("RGB")
    if crop: im = im.crop(crop)
    if not color: im = ImageOps.grayscale(im).convert("RGB")
    bg = ImageOps.fit(im, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(bg_dim)
    s = min(W * fit_w / im.width, H * fit_h / im.height)
    fg = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return bg

def render_still(canvas, d, out, zoom=(1.0, 1.07), pan=(0, 0), label=None, overlay=None, W=None, H=None):
    """canvas: PIL W*H. Yavaş zoom/kayma ile mp4 üretir. overlay(frame_img, t) -> img (yazı vb.)."""
    W = W or canvas.width; H = H or canvas.height
    n = max(1, int(round(d * FPS)))
    big = canvas.resize((int(W * zoom[1] * 1.02), int(H * zoom[1] * 1.02)), Image.LANCZOS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    lab = None
    if label:
        lab = label_layer(label, W, H)
    for i in range(n):
        t = i / max(1, n - 1)
        e = 0.5 - 0.5 * math.cos(math.pi * t)
        z = zoom[0] + (zoom[1] - zoom[0]) * e
        cw, ch = W / z * (big.width / (W * zoom[1] * 1.02)), H / z * (big.height / (H * zoom[1] * 1.02))
        cx = big.width / 2 + pan[0] * e * big.width; cy = big.height / 2 + pan[1] * e * big.height
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        fr = big.transform((W, H), Image.EXTENT, box, Image.BILINEAR)
        if lab: fr.paste(lab, (0, 0), lab)
        if overlay: fr = overlay(fr, i / FPS)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()

def label_layer(text, W, H):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = _font(FS, int(H * 0.022))
    x, y = int(W * 0.03), int(H * 0.94)
    d.text((x, y), text, font=f, fill=(235, 235, 235, 210), stroke_width=2, stroke_fill=(0, 0, 0, 160), anchor="ls")
    return L

def render_clip(src, d, out, W, H, t0=0.0, take=None, label=None, vertical_canvas=False):
    """Klip: döngü yok. Gerekirse yavaşlat (max 1.6x), sonra son karede dur."""
    take = take or (dur(src) - t0)
    slow = min(1.6, max(1.0, d / take))
    vf = f"setpts={slow:.4f}*(PTS-STARTPTS)"
    if vertical_canvas:
        vf += f",scale={W}:-2,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black"
    else:
        vf += f",scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    vf += f",fps={FPS},tpad=stop_mode=clone:stop_duration={d+1:.2f},trim=duration={d:.3f},setsar=1"
    tmp = out + ".tmp.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{take:.3f}", "-i", src, "-an", "-vf", vf,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp])
    if label:
        lab = label_layer(label, W, H); lp = out + ".lab.png"; lab.save(lp)
        run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", lp, "-filter_complex", "overlay=0:0", "-c:v", "libx264",
             "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out])
        os.remove(tmp); os.remove(lp)
    else:
        os.replace(tmp, out)

def xfade_chain(files, durs, out, xf=0.8, chunk=8):
    """files[i] süresi durs[i] (son hariç hepsi +xf içerir)."""
    def join(fs, ds, o):
        if len(fs) == 1:
            run(["ffmpeg", "-v", "error", "-y", "-i", fs[0], "-c", "copy", o]); return ds[0]
        inp = []; [inp.extend(["-i", f]) for f in fs]
        fc = []; prev = "0:v"; off = 0.0; total = ds[0]
        for i in range(1, len(fs)):
            off = total - xf
            lab = f"x{i}"
            fc.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={xf}:offset={off:.3f}[{lab}]")
            prev = lab; total = off + ds[i]
        run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", ";".join(fc), "-map", f"[{prev}]",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", o])
        return total
    parts = []; pd = []
    for k in range(0, len(files), chunk):
        o = f"{out}.part{k}.mp4"; t = join(files[k:k + chunk], durs[k:k + chunk], o); parts.append(o); pd.append(t)
    t = join(parts, pd, out)
    for p in parts: os.remove(p)
    return t

def drone(D, out):
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.5:d={D:.2f}",
         "-f", "lavfi", "-i", f"sine=frequency=55:d={D:.2f}", "-f", "lavfi", "-i", f"sine=frequency=82:d={D:.2f}",
         "-filter_complex", "[0]lowpass=f=400,volume=0.10[a];[1]volume=0.035[b];[2]volume=0.02[c];[a][b][c]amix=inputs=3:normalize=0,"
         f"afade=in:d=2,afade=out:st={max(0,D-3):.2f}:d=3", "-ar", "44100", "-ac", "2", out])

def srt_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}"

def write_srt(items, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, (a, b, t) in enumerate(items, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n\n")

def rms_per_second(path):
    out = subprocess.run(["ffmpeg", "-i", path, "-af", "aresample=44100,asetnsamples=44100,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    return [float(x) if x != "-inf" else -99 for x in re.findall(r"RMS_level=(-?[\d.]+|-inf)", out)]

def contact(path, out, cols=10, every=1.0, w=192):
    run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", f"fps=1/{every},scale={w}:-2,tile={cols}x{math.ceil(dur(path)/every/cols)}",
         "-frames:v", "1", out])
