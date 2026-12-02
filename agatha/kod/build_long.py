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
def P(n): return f"foto/ag_{n:02d}." + ("png" if n in (11, 12) else "jpg")
# (başlangıç cümlesi, tür, kaynak, etiket, seçenekler)
PLAN = [
 (0, "foto", 18, "Styles, Sunningdale · 1928", {}),
 (1, "foto", 30, "1926 Morris Cowley (aynı model) · Sicnag, CC BY 2.0", {}),
 (2, "klip", "klip/vb1_araba_gece.mp4", AI, {}),
 (4, "foto", 29, "Morris Cowley 1926 · Malcolma, CC BY 2.5", {}),
 (5, "foto", 1, "Agatha Christie ve kızı Rosalind · 1926", {}),
 (6, "klip", "klip/vb2_arama_ekibi.mp4", AI, {}),
 (7, "foto", 2, "Gazete haberi · Aralık 1926", {"crop": (0, 0, 800, 560)}),
 (8, "foto", 3, "Agatha Christie · 1910'lar", {}),
 (9, "foto", 22, "Newlands Corner, bugün · Stacey Harris, CC BY-SA 2.0", {}),
 (10, "foto", 10, "Cockington Court · 1912", {}),
 (11, "foto", 13, "Le Meurtre de Roger Ackroyd · Éric Messel, CC BY-SA 4.0", {}),
 (12, "foto", 8, "Agatha babasıyla · ~1892", {}),
 (13, "foto", 7, "Ashfield, Torquay · ~1915", {}),
 (14, "foto", 9, "Çocukluk fotoğrafları", {}),
 (15, "foto", 4, "Archibald Christie · 1915", {}),
 (17, "foto", 5, "Archibald Christie · 1909", {}),
 (18, "foto", 6, "İmparatorluk turu · 1922", {}),
 (19, "foto", 1, "Agatha ve Rosalind · 1926", {}),
 (20, "foto", 17, "Styles satış ilanı · 1927", {}),
 (22, "foto", 16, "1925 gazetesi: \"Mrs Agatha Christie ve Miss Neele\"", {"zoom": (1.0, 1.12)}),
 (25, "foto", 19, "Sunningdale, bugün · James Emmans, CC BY-SA 2.0", {}),
 (27, "foto", 18, "Styles · 1928", {}),
 (28, "foto", 29, "Morris Cowley 1926 · Malcolma, CC BY 2.5", {}),
 (29, "foto", 11, "The Mysterious Affair at Styles · 1920", {}),
 (31, "foto", 21, "Newlands Corner çevresi, bugün · Colin Smith, CC BY-SA 2.0", {}),
 (33, "klip", "klip/v20_newlands.mp4", "Newlands Corner, bugün · canlandırıldı", {"take": 2.6}),
 (34, "foto", 20, "Newlands Corner, bugün · David Howard, CC BY-SA 2.0", {}),
 (35, "klip", "klip/vb2_arama_ekibi.mp4", AI, {"t0": 2.0}),
 (37, "foto", 23, "Silent Pool, bugün · Christopher Hilton, CC BY-SA 2.0", {}),
 (38, "foto", 4, "Archibald Christie", {}),
 (39, "foto", 14, "Silent Pool · 1888", {}),
 (40, "foto", 2, "Gazete · Aralık 1926", {"crop": (0, 0, 800, 700)}),
 (42, "foto", 30, "1926 Morris Cowley (aynı model) · Sicnag, CC BY 2.0", {}),
 (44, "klip", "klip/vb1_araba_gece.mp4", AI, {"t0": 3.0}),
 (46, "foto", 25, "Silent Pool", {}),
 (47, "klip", "klip/vb2_arama_ekibi.mp4", AI, {"t0": 4.0}),
 (49, "foto", 2, "Gazete · Aralık 1926", {"crop": (0, 560, 800, 1253)}),
 (51, "foto", 3, "Agatha Christie", {}),
 (52, "klip", "klip/v28_old_swan.mp4", "Old Swan Hotel, Harrogate · canlandırıldı", {}),
 (53, "foto", 26, "Old Swan Hotel · Keith Edkins, CC BY-SA 2.0", {}),
 (54, "foto", 16, "\"Miss Neele\" · 1925 gazetesi", {"crop": (0, 0, 782, 269), "zoom": (1.05, 1.25)}),
 (57, "foto", 15, "Harrogate · kartpostal", {}),
 (58, "foto", 27, "Old Swan Hotel · Roy Hughes, CC BY-SA 2.0", {}),
 (59, "foto", 2, "\"Her memory gone\" · Aralık 1926", {"crop": (0, 0, 800, 1253)}),
 (61, "foto", 6, "Archibald Christie · 1922", {}),
 (63, "foto", 4, "Archibald Christie", {}),
 (64, "foto", 13, "Le Meurtre de Roger Ackroyd · Éric Messel, CC BY-SA 4.0", {}),
 (65, "foto", 31, "Agatha Christie · 1964 · Joop van Bilsen/Anefo, CC0", {}),
 (67, "foto", 5, "Archibald Christie", {}),
 (68, "foto", 22, "Newlands Corner, bugün · Stacey Harris, CC BY-SA 2.0", {}),
 (71, "klip", "klip/vb1_araba_gece.mp4", AI, {}),
 (73, "foto", 32, "Agatha Christie · 1967 · Edi Šelhaus", {}),
 (74, "foto", 3, "Agatha Christie", {}),
 (75, "foto", 1, "Agatha ve Rosalind · 1926", {}),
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
