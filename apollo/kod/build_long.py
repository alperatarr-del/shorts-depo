# -*- coding: utf-8 -*-
import json, os, sys
from lib import *
from PIL import Image, ImageDraw
W, H = 1920, 1080
os.makedirs("seg", exist_ok=True); os.makedirs("out", exist_ok=True)
d = json.load(open("senaryo.json", encoding="utf-8"))
S = []
for h, b in d["long"]: S += sentences(b)
AUD = "audio/long.mp3"
starts, tail, D = align(AUD, S)
json.dump(dict(starts=starts, tail=tail, D=D, S=S), open("align.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("cümle", len(S), "süre", D)

AI = "Canlandırma (yapay zekâ)"
def P(n): return f"foto/ap_{n:02d}.jpg"
N = "NASA"
Z33 = {"crop": (1665, 1472, 3265, 2372), "zoom": (1.0, 1.10)}
# (başlangıç cümlesi, tür, kaynak, etiket, seçenekler)
PLAN = [
 (0, "foto", 6, "Saturn V, fırlatma rampasında · Nisan 1970 · NASA", {}),
 (1, "foto", 9, "Ay yüzeyi · NASA", {"zoom": (1.0, 1.10)}),
 (2, "foto", 16, "Apollo 13 kabini · Nisan 1970 · NASA", {}),
 (3, "foto", 11, "Görev Kontrol, Houston · Nisan 1970 · NASA", {}),
 (4, "foto", 12, "Apollo uyarı paneli · Steve Jurvetson, CC BY 2.0", {"zoom": (1.0, 1.12)}),
 (6, "foto", 10, "Görev Kontrol, arıza anı · 13 Nisan 1970 · NASA", {}),
 (7, "foto", 3, "Jim Lovell · NASA", {}),
 (8, "foto", 1, "Apollo 13'ün ilk kadrosu: Lovell, Mattingly, Haise · NASA", {}),
 (9, "foto", 22, "Apollo 13 · NASA", {}),
 (10, "foto", 8, "Apollo 13 fırlatılıyor · 11 Nisan 1970 · NASA", {}),
 (11, "foto", 34, "Lovell ekibin önünde · 11 Nisan 1970 · NASA", {}),
 (12, "foto", 5, "Fred Haise · NASA", {}),
 (13, "foto", 4, "Jack Swigert · NASA", {}),
 (14, "foto", 2, "Haise, Lovell, Mattingly · NASA", {}),
 (15, "foto", 1, "Lovell, Mattingly, Haise · NASA", {"crop": (1100, 300, 2900, 2300), "zoom": (1.0, 1.08)}),
 (16, "foto", 20, "Ken Mattingly, Görev Kontrol'de · Nisan 1970 · NASA", {}),
 (18, "foto", 11, "Görev Kontrol · Nisan 1970 · NASA", {"zoom": (1.08, 1.0)}),
 (20, "foto", 4, "Jack Swigert · NASA", {"zoom": (1.05, 1.15)}),
 (21, "foto", 12, "Ana Veri Yolu B: Düşük Voltaj · Steve Jurvetson, CC BY 2.0", {"crop": (1900, 600, 3840, 2645)}),
 (22, "foto", 13, "Oksijen bulutu, Dünya'dan çekildi · 13 Nisan 1970 · NASA", {}),
 (24, "foto", 10, "Görev Kontrol · 13 Nisan 1970 · NASA", {"zoom": (1.06, 1.0)}),
 (26, "foto", 19, "Görev Kontrol · Nisan 1970 · NASA", {}),
 (27, "foto", 21, "Uçuş kontrolörleri dönüşü tartışıyor · NASA", {}),
 (29, "foto", 14, "Hasarlı servis modülü · NASA", {}),
 (30, "foto", 15, "Ay modülü Aquarius · NASA", {}),
 (32, "foto", 16, "Aquarius'un içi · Nisan 1970 · NASA", {"zoom": (1.0, 1.10)}),
 (34, "foto", 22, "Apollo 13 · NASA", {"zoom": (1.08, 1.0)}),
 (36, "foto", 16, "Aquarius'un içi · NASA", {"crop": (300, 0, 1457, 1080)}),
 (39, "foto", 32, "Lityum hidroksit filtresi · kamu malı", {}),
 (43, "foto", 19, "Görev Kontrol'de yapılan ilk \"posta kutusu\" · NASA", {"zoom": (1.0, 1.12)}),
 (44, "foto", 17, "Aquarius'taki \"posta kutusu\" · NASA", {}),
 (46, "foto", 18, "Swigert ve \"posta kutusu\" · NASA", {}),
 (47, "foto", 9, "Ay yüzeyi · NASA", {"zoom": (1.10, 1.0)}),
 (48, "foto", 21, "Görev Kontrol · NASA", {"zoom": (1.0, 1.08)}),
 (50, "foto", 22, "Apollo 13 · NASA", {}),
 (51, "foto", 1, "Apollo 13 ekibi · NASA", {"zoom": (1.0, 1.08)}),
 (53, "foto", 15, "Ay modülü Aquarius · NASA", {"zoom": (1.06, 1.0)}),
 (54, "foto", 33, "Ayrılan servis modülü · 17 Nisan 1970 · NASA", Z33),
 (55, "foto", 14, "Servis modülü: bir yanı kopmuş · NASA", {"zoom": (1.0, 1.12)}),
 (57, "foto", 3, "Jim Lovell · NASA", {"zoom": (1.05, 1.0)}),
 (58, "foto", 23, "Lovell ailesi basına konuşuyor · NASA", {}),
 (59, "foto", 24, "Marilyn Lovell · NASA", {}),
 (60, "foto", 25, "Odyssey bulutların arasından iniyor · 17 Nisan 1970 · NASA", {}),
 (61, "foto", 19, "Görev Kontrol · NASA", {"zoom": (1.08, 1.0)}),
 (63, "foto", 35, "Gene Kranz ve Fred Haise · Steve Jurvetson, CC BY 2.0", {}),
 (65, "foto", 26, "Pasifik'e iniş · 17 Nisan 1970 · NASA", {}),
 (66, "foto", 28, "Astronotlar USS Iwo Jima'da · NASA", {}),
 (67, "foto", 29, "Görev Kontrol'de sevinç · 17 Nisan 1970 · NASA", {}),
 (68, "foto", 33, "Servis modülü · NASA", Z33),
 (69, "foto", 14, "Hasarlı servis modülü · NASA", {"zoom": (1.10, 1.0)}),
 (71, "foto", 12, "Apollo uyarı paneli · Steve Jurvetson, CC BY 2.0", {}),
 (72, "foto", 31, "Jim Lovell · NASA", {}),
 (74, "foto", 29, "Görev Kontrol · NASA", {"zoom": (1.08, 1.0)}),
 (75, "foto", 2, "Haise, Lovell, Mattingly · NASA", {}),
]
LOGO_AFTER = 9   # 9. cümleden sonra logo (≥30 sn)
LOGO = 3.3
XF = 0.8
# ses: logo için boşluk ekle
cut = starts[LOGO_AFTER + 1] - 0.05
assert cut >= 30, cut
run(["ffmpeg", "-v", "error", "-y", "-i", AUD, "-filter_complex",
     f"[0]atrim=0:{cut:.3f},asetpts=PTS-STARTPTS[a];[0]atrim={cut:.3f},asetpts=PTS-STARTPTS[b];"
     f"aevalsrc=0:d={LOGO}:s=44100:c=stereo[s];[a]aresample=44100,aformat=channel_layouts=stereo[a2];[b]aresample=44100,aformat=channel_layouts=stereo[b2];"
     "[a2][s][b2]concat=n=3:v=0:a=1", "-ar", "44100", "seg/narr.wav"])
def T(t): return t + (LOGO if t >= cut else 0)
END = T(tail) + 1.2   # anlatım sonrası 1,2 sn
# segment sınırları
bounds = [T(starts[p[0]]) if i else 0.0 for i, p in enumerate(PLAN)]
# logo segmentini araya koy
items = []
for i, p in enumerate(PLAN):
    a = bounds[i]; b = bounds[i + 1] if i + 1 < len(PLAN) else END
    if a < cut <= b:   # logo bu segmentte → böl
        items.append((a, cut, p))
        if b > cut + LOGO + 0.5:
            items.append((cut, cut + LOGO, ("logo",))); items.append((cut + LOGO, b, p))
        else:
            items.append((cut, b, ("logo",)))
    else:
        items.append((a, b, p))
files, durs = [], []
for k, (a, b, p) in enumerate(items):
    dd = b - a + (XF if k < len(items) - 1 else 0)
    o = f"seg/L{k:03d}.mp4"
    if p[0] == "logo":
        render_clip("assets/logo_mid_raw.mp4", dd, o, W, H)
    else:
        _, kind, src, lab, opt = p
        if kind == "foto":
            cv = compose_canvas(P(src), W, H, crop=opt.get("crop"))
            render_still(cv, dd, o, zoom=opt.get("zoom", (1.0, 1.06)), label=lab)
        else:
            render_clip(src, dd, o, W, H, t0=opt.get("t0", 0.0), take=opt.get("take"), label=lab)
    files.append(o); durs.append(dd); print(k, round(a, 1), round(dd, 1), p[0] if p[0] == "logo" else p[2])
total = xfade_chain(files, durs, "seg/body.mp4", xf=XF)
print("gövde", total, "END", END)
json.dump(dict(cut=cut, logo=LOGO, END=END, items=[(a, b) for a, b, _ in items]), open("seg/long_meta.json", "w"))
