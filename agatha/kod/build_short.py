# -*- coding: utf-8 -*-
"""Yeni Short kuralları: ilk kare çarpıcı görsel + büyük kanca yazısı 0. saniyeden, üst bant seri adı,
ses ilk kelimeden, 15–20 sn, son cümle başa bağlanır."""
import json, os, sys
from lib import *
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
TOP, PH = 250, 1060            # fotoğraf alanı: y=250..1310
os.makedirs("seg", exist_ok=True); os.makedirs("out", exist_ok=True)
d = json.load(open("senaryo.json", encoding="utf-8"))
AI = "Canlandırma (yapay zekâ)"
def P(n): return f"foto/ag_{n:02d}." + ("png" if n in (11, 12) else "jpg")
DOYLE = "foto/doyle.jpg" if os.path.exists("foto/doyle.jpg") else None
PLANS = {
 "short1_farlar": [(0, "klip", "klip/vb1_araba_gece.mp4", AI, {}), (1, "foto", 20, "Newlands Corner, bugün · David Howard, CC BY-SA 2.0", {}),
                   (2, "foto", 1, "Agatha Christie · 1926", {}), (3, "klip", "klip/vb1_araba_gece.mp4", AI, {"t0": 3.0})],
 "short2_isim": [(0, "foto", 2, "Gazete · Aralık 1926", {"crop": (0, 0, 800, 520)}), (1, "klip", "klip/v28_old_swan.mp4", "Old Swan Hotel, Harrogate · canlandırıldı", {}),
                 (2, "foto", 16, "1925 gazetesi: \"Mrs Agatha Christie ve Miss Neele\"", {"crop": (380, 140, 782, 269)}), (3, "foto", 3, "Agatha Christie", {})],
 "short3_eldiven": [(0, "foto", DOYLE or 1, "Arthur Conan Doyle · 1914" if DOYLE else "Agatha Christie · 1926", {}),
                    (1, "foto", 3, "Agatha Christie", {}), (2, "klip", "klip/vb2_arama_ekibi.mp4", AI, {}),
                    (3, "foto", 2, "Gazete · Aralık 1926", {"crop": (0, 0, 800, 520)})],
 "short4_gazete": [(0, "foto", 2, "Gazete · Aralık 1926", {}), (1, "klip", "klip/v28_old_swan.mp4", "Old Swan Hotel, Harrogate · canlandırıldı", {}),
                   (2, "foto", 2, "\"Mrs Christie\" · Aralık 1926", {"crop": (0, 820, 800, 1253)})],
}
XF = 0.35

def wrap(text, font, maxw, draw):
    words = text.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def png_text(text, size, color, y, font=FBL, stroke=10, maxw=980, path=None, box=False):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(L); f = ImageFont.truetype(font, size)
    lines = wrap(text, f, maxw, dr); lh = int(size * 1.12)
    for i, ln in enumerate(lines):
        yy = y + i * lh
        if box:
            tw = dr.textlength(ln, font=f); dr.rectangle([W/2 - tw/2 - 18, yy - lh/2 - 6, W/2 + tw/2 + 18, yy + lh/2 + 2], fill=(0, 0, 0, 170))
        dr.text((W/2, yy), ln, font=f, fill=color, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor="mm")
    L.save(path); return path

def band(no, path):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(L)
    dr.rectangle([0, 0, W, TOP], fill=(10, 10, 10, 255))
    dr.rectangle([0, TOP + PH, W, H], fill=(10, 10, 10, 255))
    dr.text((W/2, 105), no, font=ImageFont.truetype(FB, 46), fill=(255, 205, 0), anchor="mm")
    dr.text((W/2, 172), "AGATHA CHRISTIE · 1926", font=ImageFont.truetype(FS, 36), fill=(225, 225, 225), anchor="mm")
    L.save(path); return path

def still_canvas(src, crop=None):
    im = Image.open(src if isinstance(src, str) else P(src)).convert("RGB")
    if crop: im = im.crop(crop)
    bg = ImageOps.fit(im, (W, PH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(35)); bg = ImageEnhance.Brightness(bg).enhance(0.35)
    s = min(W / im.width, PH / im.height); fg = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (PH - fg.height) // 2))
    full = Image.new("RGB", (W, H), (10, 10, 10)); full.paste(bg, (0, TOP)); return full

def clip_seg(src, dd, out, t0=0.0, lab=None):
    take = dur(src) - t0; slow = min(1.6, max(1.0, dd / take))
    fc = (f"[0:v]setpts={slow:.4f}*(PTS-STARTPTS),fps={FPS},split[a][b];"
          f"[a]scale={W}:{PH}:force_original_aspect_ratio=increase,crop={W}:{PH},boxblur=30,eq=brightness=-0.25[bg];"
          f"[b]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2[ph];color=c=0x0a0a0a:s={W}x{H}:r={FPS}[cv];"
          f"[cv][ph]overlay=0:{TOP}:shortest=1,tpad=stop_mode=clone:stop_duration={dd+1:.2f},trim=duration={dd:.3f},setsar=1[v]")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", src, "-filter_complex", fc, "-map", "[v]", "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out])

def build(idx, s):
    key = s["key"]; AUD = f"audio/{key}.mp3"
    sents = sentences(s["text"]); starts, tail, D = align(AUD, sents)
    END = tail + 0.45
    plan = PLANS[key]; files = []; durs = []
    bounds = [0.0] + [starts[p[0]] for p in plan[1:]] + [END]
    for k, p in enumerate(plan):
        dd = bounds[k + 1] - bounds[k] + (XF if k < len(plan) - 1 else 0)
        o = f"seg/{key}_{k}.mp4"; _, kind, src, lab, opt = p
        if kind == "foto":
            render_still(still_canvas(src, opt.get("crop")), dd, o, zoom=(1.0, 1.04))
        else:
            clip_seg(src, dd, o, t0=opt.get("t0", 0.0))
        files.append(o); durs.append(dd)
    xfade_chain(files, durs, f"seg/{key}_body.mp4", xf=XF)
    # katmanlar
    ov = [band(s["band"], f"seg/{key}_band.png")]; en = [None]
    HOOK_END = min(2.6, starts[1] - 0.1 if len(starts) > 1 else 2.6)
    ov.append(png_text(s["hook"], 112, (255, 210, 0), TOP + PH - 230, path=f"seg/{key}_hook.png")); en.append((0, HOOK_END))
    # etiketler (her segment)
    for k, p in enumerate(plan):
        Lb = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(Lb)
        dr.text((24, TOP + PH - 18), p[3], font=ImageFont.truetype(FS, 26), fill=(230, 230, 230, 220), stroke_width=2, stroke_fill=(0, 0, 0), anchor="ls")
        pth = f"seg/{key}_lab{k}.png"; Lb.save(pth); ov.append(pth); en.append((bounds[k], bounds[k + 1]))
    # alt yazı parçaları (kanca bittikten sonra)
    sub = []
    for i, st in enumerate(sents):
        a = starts[i]; b = starts[i + 1] if i + 1 < len(sents) else tail + 0.2
        words = st.split(); chunks = []; cur = []
        for w_ in words:
            cur.append(w_)
            if len(" ".join(cur)) >= 16 or w_.endswith((",", ";")): chunks.append(" ".join(cur)); cur = []
        if cur: chunks.append(" ".join(cur))
        tot = sum(len(c) + 2 for c in chunks); t = a
        for c in chunks:
            e = t + (b - a) * (len(c) + 2) / tot
            if e > HOOK_END + 0.05: sub.append((max(t, HOOK_END), e, c))
            t = e
    for j, (a, b, c) in enumerate(sub):
        ov.append(png_text(c.replace("i","İ").replace("ı","I").upper().replace("CHRİSTİE","CHRISTIE"), 84, (255, 255, 255), TOP + PH + 190, font=FB, stroke=8, path=f"seg/{key}_s{j}.png")); en.append((a, b))
    inp = ["-i", f"seg/{key}_body.mp4"]
    for o_ in ov: inp += ["-i", o_]
    fc = []; prev = "0:v"
    for i, (o_, e_) in enumerate(zip(ov, en), 1):
        lab = f"o{i}"
        fc.append(f"[{prev}][{i}:v]overlay=0:0" + (f":enable='between(t,{e_[0]:.3f},{e_[1]:.3f})'" if e_ else "") + f"[{lab}]")
        prev = lab
    fc.append(f"[{prev}]noise=alls=4:allf=t,trim=duration={END:.3f}[v]")
    run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", ";".join(fc), "-map", "[v]", "-c:v", "libx264",
         "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", f"seg/{key}_v.mp4"])
    drone(END, f"seg/{key}_drone.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", AUD, "-i", f"seg/{key}_drone.wav", "-filter_complex",
         f"[0]aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur={END:.3f}[n];[n][1]amix=inputs=2:duration=first:normalize=0",
         "-ar", "44100", f"seg/{key}_mix.wav"])
    run(["ffmpeg", "-v", "error", "-y", "-i", f"seg/{key}_mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "44100", f"seg/{key}_final.wav"])
    run(["ffmpeg", "-v", "error", "-y", "-i", f"seg/{key}_v.mp4", "-i", f"seg/{key}_final.wav", "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"out/{key}.mp4"])
    r = rms_per_second(f"out/{key}.mp4")
    print(key, "süre", round(dur(f"out/{key}.mp4"), 2), "RMS/sn", [round(x) for x in r])

for i, s in enumerate(d["shorts"]):
    if len(sys.argv) > 1 and s["key"] not in sys.argv[1:]: continue
    build(i, s)
