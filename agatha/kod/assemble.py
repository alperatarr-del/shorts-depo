# -*- coding: utf-8 -*-
import json
from lib import *
from en import EN
from PIL import Image, ImageDraw
W, H = 1920, 1080
A = json.load(open("align.json", encoding="utf-8")); M = json.load(open("seg/long_meta.json"))
S, starts, tail = A["S"], A["starts"], A["tail"]
assert len(EN) == len(S), (len(EN), len(S))
cut, LOGO, END = M["cut"], M["logo"], M["END"]
def T(t): return t + (LOGO if t >= cut else 0)
# 1) gövde: renk, vignette, gren, sonda kararma
run(["ffmpeg", "-v", "error", "-y", "-i", "seg/body.mp4", "-vf",
     f"trim=duration={END:.3f},setpts=PTS-STARTPTS,vignette=PI/5,noise=alls=5:allf=t,fade=out:st={END-1.2:.3f}:d=1.2",
     "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "seg/body_g.mp4"])
# 2) anma kartı (5 sn)
card = Image.open("foto/ag_32.jpg").convert("RGB")
bg = compose_canvas("foto/ag_32.jpg", W, H, bg_dim=0.12)
bg = Image.eval(bg, lambda v: int(v * 0.25))
d = ImageDraw.Draw(bg)
d.text((W/2, H*0.36), "AGATHA CHRISTIE · 1890–1976", font=ImageFont.truetype(FS, 40), fill=(212, 175, 95), anchor="mm")
d.text((W/2, H*0.48), "66 polisiye roman yazdı.", font=ImageFont.truetype(FB, 64), fill=(245, 245, 245), anchor="mm")
d.text((W/2, H*0.57), "O 11 günü hiç anlatmadı.", font=ImageFont.truetype(FB, 64), fill=(245, 245, 245), anchor="mm")
d.text((W/2, H*0.70), "Fotoğraf: Edi Šelhaus, 1967", font=ImageFont.truetype(FS, 26), fill=(170, 170, 170), anchor="mm")
render_still(bg, 5.0, "seg/card_raw.mp4", zoom=(1.0, 1.02))
run(["ffmpeg", "-v", "error", "-y", "-i", "seg/card_raw.mp4", "-vf", "fade=in:d=0.8,fade=out:st=4.2:d=0.8", "-c:v", "libx264",
     "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "seg/card.mp4"])
run(["ffmpeg", "-v", "error", "-y", "-i", "assets/logo_end.mp4", "-an", "-vf", f"scale={W}:{H},fps={FPS},setsar=1",
     "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "seg/logo_end.mp4"])
open("seg/cat.txt", "w").write("file 'body_g.mp4'\nfile 'card.mp4'\nfile 'logo_end.mp4'\n")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg/cat.txt", "-c", "copy", "seg/video.mp4"])
TOT = dur("seg/video.mp4")
# 3) ses: anlatım + uğultu → mix.wav ; sonra ayrı adımda loudnorm
drone(TOT, "seg/drone.wav")
run(["ffmpeg", "-v", "error", "-y", "-i", "seg/narr.wav", "-i", "seg/drone.wav", "-filter_complex",
     f"[0]apad=whole_dur={TOT:.3f}[n];[n][1]amix=inputs=2:duration=first:normalize=0", "-ar", "44100", "seg/mix.wav"])
run(["ffmpeg", "-v", "error", "-y", "-i", "seg/mix.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "seg/final.wav"])
run(["ffmpeg", "-v", "error", "-y", "-i", "seg/video.mp4", "-i", "seg/final.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
     "-c:a", "aac", "-b:a", "192k", "-shortest", "out/Agatha_Christie_yt.mp4"])
# 4) altyazılar
tr, en = [], []
for i, s in enumerate(S):
    a = T(starts[i]); b = T(starts[i + 1]) - 0.1 if i + 1 < len(S) else T(tail) + 0.3
    tr.append((a, b, s)); en.append((a, b, EN[i]))
write_srt(tr, "out/Agatha_Christie_tr.srt"); write_srt(en, "out/Agatha_Christie_en.srt")
# 5) bölüm zaman damgaları (her başlığın ilk cümlesi)
d = json.load(open("senaryo.json", encoding="utf-8")); k = 0; ch = []
names = {"Soğuk açılış": "Gece 21.45", "Giriş": "Agatha Christie'nin kayboluşu", "Kötü bir yıl": "1926: en kötü yıl",
         "Archie ve Styles": "Archie, Styles ve Nancy Neele", "O gece": "3 Aralık gecesi", "Büyük arama": "İngiltere'nin en büyük araması",
         "İpuçları": "Birbirini tutmayan ipuçları", "Harrogate": "Harrogate'teki kadın", "Cevapsız sorular": "Cevapsız sorular", "Soru": "Sence ne oldu?"}
for h, b in d["long"]:
    t = 0 if k == 0 else T(starts[k]); m = int(t // 60); s = int(t % 60)
    ch.append(f"{m}:{s:02d} {names.get(h, h)}"); k += len(sentences(b))
open("out/chapters.txt", "w", encoding="utf-8").write("\n".join(ch))
print("\n".join(ch)); print("toplam", dur("out/Agatha_Christie_yt.mp4"))
