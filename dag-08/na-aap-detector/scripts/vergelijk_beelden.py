#!/usr/bin/env python3
"""
Vergelijk visuele uitingen: A (origineel/eerder) en B (vermeende kopie/later).
Per uiting mag je meer afbeeldingen opgeven, bijvoorbeeld verschillende
aanzichten van een driedimensionaal voorwerp.

Wat het script doet:
1. Maakt per afbeelding een paar objectieve metingen (verhouding, kleurenpalet).
2. Vergelijkt elke afbeelding van A met elke afbeelding van B op:
   - perceptuele hash (pHash/dHash): globale vorm en licht-donkerverdeling
   - SSIM: structurele gelijkenis van het grijswaardenbeeld
   - randen/contouren: lijken de lijnen en vormen op elkaar
   - kleurenpalet: hoe dicht liggen de hoofdkleuren bij elkaar (ΔE)
   Ook B gespiegeld wordt getest, omdat spiegelen een bekende 'verander-truc' is.
3. Koppelt elk beeld van A aan het best passende beeld van B.
4. Maakt PNG's om naar te kijken: een overzichtsblad van alle beelden en per
   gekoppeld paar A | B | verschilkaart. Bekijk die beelden zelf; de getallen
   zijn hulpmiddelen, het kijken is de analyse.

Het script zegt NIETS over auteursrecht. Twee foto's van dezelfde kerstboom
kunnen visueel sterk lijken zonder dat creatieve keuzes zijn overgenomen,
en een kopie met andere kleuren kan laag scoren terwijl de creatieve vorm
wel herkenbaar is overgenomen.

Gebruik:
  python vergelijk_beelden.py --a origineel.png --b kopie.jpg
  python vergelijk_beelden.py --a voor.jpg zij.jpg boven.jpg --b v.jpg z.jpg --out vergelijking
  python vergelijk_beelden.py --a a.png --b b.png --geen-trim --json

Vereist: Pillow en numpy.
"""
import argparse
import json
import os
import sys

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops
except ImportError:
    sys.exit("Pillow en numpy zijn nodig: pip install pillow numpy")


# ---------------------------------------------------------------- laden
def laad(pad, trim=True):
    img = Image.open(pad)
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        achter = Image.new("RGBA", img.size, (255, 255, 255, 255))
        img = Image.alpha_composite(achter, img)
    img = img.convert("RGB")
    bg = lichte_achtergrond(img)
    if trim:
        img = trim_rand(img)
    img.info["achtergrond"] = bg
    return img


def lichte_achtergrond(img, tol=18):
    """Geeft de achtergrondkleur terug als het beeld een egale, lichte rand heeft (productfoto), anders None."""
    arr = np.asarray(img, dtype=float)
    rand = np.concatenate([arr[0], arr[-1], arr[:, 0], arr[:, -1]])
    hoek = np.median(rand, axis=0)
    egaal = np.mean(np.abs(rand - hoek).max(axis=1) <= tol)
    return tuple(int(c) for c in hoek) if hoek.mean() >= 190 and egaal >= 0.9 else None


def trim_rand(img, tol=18):
    """Snijdt een egale, lichte rand weg (typisch: productfoto op witte of grijze achtergrond).
    Een gekleurde achtergrond die bij het ontwerp hoort (kaart, poster) blijft staan."""
    arr = np.asarray(img, dtype=float)
    rand = np.concatenate([arr[0], arr[-1], arr[:, 0], arr[:, -1]])
    hoek = np.median(rand, axis=0)
    egaal = np.mean(np.abs(rand - hoek).max(axis=1) <= tol)
    if hoek.mean() < 190 or egaal < 0.9:
        return img
    achter = Image.new("RGB", img.size, tuple(int(c) for c in hoek))
    diff = ImageChops.difference(img, achter).convert("L").point(lambda p: 255 if p > tol else 0)
    box = diff.getbbox()
    if box and (box[2] - box[0]) > img.width * 0.2 and (box[3] - box[1]) > img.height * 0.2:
        return img.crop(box)
    return img


# ---------------------------------------------------------------- hashes
def _bits(arr):
    return np.asarray(arr, dtype=bool).flatten()


def dhash(img, n=8):
    g = np.asarray(img.convert("L").resize((n + 1, n), Image.LANCZOS), dtype=float)
    return _bits(g[:, 1:] > g[:, :-1])


def phash(img, n=8, groot=32):
    g = np.asarray(img.convert("L").resize((groot, groot), Image.LANCZOS), dtype=float)
    # 2D-DCT via matrix (geen scipy nodig)
    k = np.arange(groot)
    dct = np.cos(np.pi * (2 * k[None, :] + 1) * k[:, None] / (2 * groot))
    c = dct @ g @ dct.T
    laag = c[:n, :n].flatten()[1:]
    return _bits(laag > np.median(laag))


def hamming(h1, h2):
    return int(np.count_nonzero(h1 != h2))


# ---------------------------------------------------------------- SSIM
def ssim(img1, img2, grootte=256):
    a = np.asarray(img1.convert("L").resize((grootte, grootte), Image.LANCZOS), dtype=float)
    b = np.asarray(img2.convert("L").resize((grootte, grootte), Image.LANCZOS), dtype=float)
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    venster = 8
    waarden = []
    for y in range(0, grootte - venster + 1, venster // 2):
        for x in range(0, grootte - venster + 1, venster // 2):
            wa = a[y:y + venster, x:x + venster]
            wb = b[y:y + venster, x:x + venster]
            ma, mb = wa.mean(), wb.mean()
            va, vb = wa.var(), wb.var()
            cov = ((wa - ma) * (wb - mb)).mean()
            waarden.append(((2 * ma * mb + C1) * (2 * cov + C2)) /
                           ((ma ** 2 + mb ** 2 + C1) * (va + vb + C2)))
    return float(np.mean(waarden))


# ---------------------------------------------------------------- randen
def randkaart(img, grootte=128):
    g = img.convert("L").resize((grootte, grootte), Image.LANCZOS)
    e = g.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(2))
    return np.asarray(e, dtype=float)


def rand_correlatie(img1, img2):
    a, b = randkaart(img1).flatten(), randkaart(img2).flatten()
    if a.std() == 0 or b.std() == 0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


# ---------------------------------------------------------------- kleur
def palet(img, k=6, ruw=24, samenvoegen_de=12, achtergrond=None):
    """Hoofdkleuren: eerst fijn kwantiseren, dan bijna-gelijke tinten samenvoegen (ΔE < 12).
    Een lichte productfoto-achtergrond telt niet mee."""
    klein = img.copy()
    klein.thumbnail((200, 200))
    q = klein.quantize(colors=ruw, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()
    tellingen = sorted(q.getcolors(), key=lambda t: -t[0])
    totaal = sum(t[0] for t in tellingen)
    groepen = []  # [lab, rgb, aantal]
    for aantal, idx in tellingen:
        rgb = tuple(pal[idx * 3: idx * 3 + 3])
        lab = rgb_naar_lab(rgb)
        for g in groepen:
            if np.linalg.norm(g[0] - lab) < samenvoegen_de:
                g[2] += aantal
                break
        else:
            groepen.append([lab, rgb, aantal])
    if achtergrond is not None:
        lab_bg = rgb_naar_lab(achtergrond)
        groepen = [g for g in groepen if np.linalg.norm(g[0] - lab_bg) >= 10] or groepen
    groepen.sort(key=lambda g: -g[2])
    top = groepen[:k]
    som = sum(g[2] for g in top)
    return [{"hex": "#%02x%02x%02x" % g[1], "rgb": g[1], "aandeel": round(g[2] / som, 3)} for g in top]


def rgb_naar_lab(rgb):
    c = np.array(rgb, dtype=float) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = m @ c / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def palet_afstand(p1, p2):
    """Gewogen gemiddelde ΔE van elke hoofdkleur in p1 naar de dichtstbijzijnde in p2 (en omgekeerd)."""
    def eenzijdig(x, y):
        labs_y = [rgb_naar_lab(c["rgb"]) for c in y]
        return sum(c["aandeel"] * min(np.linalg.norm(rgb_naar_lab(c["rgb"]) - ly) for ly in labs_y)
                   for c in x)
    return float((eenzijdig(p1, p2) + eenzijdig(p2, p1)) / 2)


# ---------------------------------------------------------------- vergelijken
def vergelijk_paar(a, b):
    def meet(x, y):
        ph = hamming(phash(x), phash(y))
        dh = hamming(dhash(x), dhash(y))
        s = ssim(x, y)
        r = rand_correlatie(x, y)
        return {"phash_afstand": ph, "dhash_afstand": dh, "ssim": round(s, 3),
                "randen_correlatie": round(r, 3)}

    normaal = meet(a, b)
    gespiegeld = meet(a, ImageOps.mirror(b))
    pa = palet(a, achtergrond=a.info.get("achtergrond"))
    pb = palet(b, achtergrond=b.info.get("achtergrond"))
    de = palet_afstand(pa, pb)

    def score(m):
        hash_sim = max(0.0, 1 - m["phash_afstand"] / 32)
        ssim_sim = max(0.0, (m["ssim"] - 0.1) / 0.9)
        rand_sim = max(0.0, m["randen_correlatie"])
        kleur_sim = max(0.0, 1 - de / 40)
        return round(100 * (0.25 * hash_sim + 0.3 * ssim_sim + 0.25 * rand_sim + 0.2 * kleur_sim))

    s_n, s_g = score(normaal), score(gespiegeld)
    beste = "gespiegeld" if s_g > s_n + 3 else "normaal"
    return {
        "normaal": normaal, "gespiegeld": gespiegeld,
        "palet_deltaE": round(de, 1),
        "score_normaal": s_n, "score_gespiegeld": s_g,
        "beste_orientatie": beste,
        "score": max(s_n, s_g) if beste == "gespiegeld" else s_n,
        "verhouding_a": round(a.width / a.height, 2),
        "verhouding_b": round(b.width / b.height, 2),
    }


def duiding(score):
    if score >= 80:
        return "visueel vrijwel identiek"
    if score >= 62:
        return "sterke visuele gelijkenis"
    if score >= 45:
        return "duidelijke gelijkenis op onderdelen"
    if score >= 30:
        return "beperkte gelijkenis"
    return "weinig visuele gelijkenis"


def kleurduiding(de):
    if de < 8:
        return "vrijwel hetzelfde palet"
    if de < 18:
        return "verwant palet"
    if de < 30:
        return "deels ander palet"
    return "duidelijk ander palet"


# ---------------------------------------------------------------- beelden maken
def label(img, tekst, hoogte=28):
    uit = Image.new("RGB", (img.width, img.height + hoogte), "white")
    uit.paste(img, (0, hoogte))
    ImageDraw.Draw(uit).text((6, 7), tekst, fill=(20, 20, 20))
    return uit


def schaal(img, h=360):
    return img.resize((max(1, int(img.width * h / img.height)), h), Image.LANCZOS)


def naast_elkaar(beelden, marge=12):
    b = sum(i.width for i in beelden) + marge * (len(beelden) + 1)
    h = max(i.height for i in beelden) + 2 * marge
    blad = Image.new("RGB", (b, h), (235, 235, 235))
    x = marge
    for i in beelden:
        blad.paste(i, (x, marge))
        x += i.width + marge
    return blad


def verschilkaart(a, b, grootte=360):
    a2 = a.resize((grootte, grootte), Image.LANCZOS).convert("L")
    b2 = b.resize((grootte, grootte), Image.LANCZOS).convert("L")
    d = np.asarray(ImageChops.difference(a2, b2), dtype=float)
    d = (255 * d / max(1.0, d.max())).astype(np.uint8)
    # rood = verschil, wit = gelijk
    rgb = np.stack([np.full_like(d, 255), 255 - d, 255 - d], axis=-1)
    return Image.fromarray(rgb, "RGB")


# ---------------------------------------------------------------- hoofdprogramma
def main():
    ap = argparse.ArgumentParser(description="Objectieve beeldvergelijking A ↔ B")
    ap.add_argument("--a", nargs="+", required=True, help="afbeelding(en) van uiting A")
    ap.add_argument("--b", nargs="+", required=True, help="afbeelding(en) van uiting B")
    ap.add_argument("--out", default="vergelijking", help="map voor de PNG's (standaard ./vergelijking)")
    ap.add_argument("--geen-trim", action="store_true", help="egale randen niet wegsnijden")
    ap.add_argument("--json", action="store_true", help="geef JSON in plaats van markdown")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    A = [(os.path.basename(p), laad(p, not args.geen_trim)) for p in args.a]
    B = [(os.path.basename(p), laad(p, not args.geen_trim)) for p in args.b]

    matrix = [[vergelijk_paar(a, b) for _, b in B] for _, a in A]
    koppelingen = []
    for i, rij in enumerate(matrix):
        j = max(range(len(rij)), key=lambda j: rij[j]["score"])
        koppelingen.append((i, j, rij[j]))

    # overzichtsblad
    rij_a = naast_elkaar([label(schaal(img, 260), f"A{n+1}: {naam}") for n, (naam, img) in enumerate(A)])
    rij_b = naast_elkaar([label(schaal(img, 260), f"B{n+1}: {naam}") for n, (naam, img) in enumerate(B)])
    overzicht = Image.new("RGB", (max(rij_a.width, rij_b.width), rij_a.height + rij_b.height), (235, 235, 235))
    overzicht.paste(rij_a, (0, 0))
    overzicht.paste(rij_b, (0, rij_a.height))
    pad_overzicht = os.path.join(args.out, "overzicht.png")
    overzicht.save(pad_overzicht)

    paar_paden = []
    for i, j, m in koppelingen:
        a_img, b_img = A[i][1], B[j][1]
        b_toon = ImageOps.mirror(b_img) if m["beste_orientatie"] == "gespiegeld" else b_img
        tag = " (gespiegeld)" if m["beste_orientatie"] == "gespiegeld" else ""
        blad = naast_elkaar([label(schaal(a_img), f"A{i+1}: {A[i][0]}"),
                             label(schaal(b_toon), f"B{j+1}{tag}: {B[j][0]}"),
                             label(verschilkaart(a_img, b_toon), "verschil (rood = anders)")])
        pad = os.path.join(args.out, f"paar_A{i+1}_B{j+1}.png")
        blad.save(pad)
        paar_paden.append(pad)

    paletten = {f"A{n+1}": palet(img, achtergrond=img.info.get("achtergrond")) for n, (_, img) in enumerate(A)}
    paletten.update({f"B{n+1}": palet(img, achtergrond=img.info.get("achtergrond")) for n, (_, img) in enumerate(B)})

    resultaat = {
        "A": [n for n, _ in A], "B": [n for n, _ in B],
        "matrix_scores": [[m["score"] for m in rij] for rij in matrix],
        "koppelingen": [{"A": f"A{i+1}", "B": f"B{j+1}", **m, "duiding": duiding(m["score"]),
                         "kleurduiding": kleurduiding(m["palet_deltaE"])} for i, j, m in koppelingen],
        "paletten": {k: [{"hex": c["hex"], "aandeel": c["aandeel"]} for c in v] for k, v in paletten.items()},
        "afbeeldingen": {"overzicht": pad_overzicht, "paren": paar_paden},
    }
    if args.json:
        print(json.dumps(resultaat, ensure_ascii=False, indent=2))
        return

    r = ["# Beeldvergelijking A ↔ B (objectieve meting)", "",
         "_Indicatieve visuele gelijkenis 0–100. Dit is een meting van pixels en vormen, geen juridisch oordeel._", ""]
    if len(A) > 1 or len(B) > 1:
        r += ["## Scorematrix (rij = A, kolom = B)", "",
              "| | " + " | ".join(f"B{j+1}" for j in range(len(B))) + " |",
              "|---|" + "---|" * len(B)]
        for i, rij in enumerate(matrix):
            r.append(f"| A{i+1} | " + " | ".join(str(m["score"]) for m in rij) + " |")
        r.append("")
    r += ["## Beste koppeling per beeld van A", "",
          "| A | B | Score | Duiding | Oriëntatie | pHash-afstand (0–63) | SSIM | Randen | Kleur ΔE | Verhouding A / B |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for k in resultaat["koppelingen"]:
        m = k["gespiegeld"] if k["beste_orientatie"] == "gespiegeld" else k["normaal"]
        r.append(f"| {k['A']} | {k['B']} | **{k['score']}** | {k['duiding']} | {k['beste_orientatie']} | "
                 f"{m['phash_afstand']} | {m['ssim']} | {m['randen_correlatie']} | "
                 f"{k['palet_deltaE']} ({k['kleurduiding']}) | {k['verhouding_a']} / {k['verhouding_b']} |")
    for k in resultaat["koppelingen"]:
        va, vb = k["verhouding_a"], k["verhouding_b"]
        if max(va, vb) / max(0.01, min(va, vb)) > 1.35:
            r.append(f"\n⚠️ {k['A']} ↔ {k['B']}: de beeldverhouding wijkt sterk af. Mogelijk heeft B geen "
                     f"overeenkomend aanzicht of is er anders bijgesneden; beoordeel deze koppeling zelf.")
    r += ["", "## Hoofdkleuren (lichte productfoto-achtergrond weggelaten)", ""]
    for k, v in resultaat["paletten"].items():
        r.append(f"- {k}: " + ", ".join(f"{c['hex']} ({int(c['aandeel']*100)}%)" for c in v))
    r += ["", "## Bekijk deze beelden voor de inhoudelijke vergelijking", "",
          f"- Overzicht: `{pad_overzicht}`"] + [f"- Paar: `{p}`" for p in paar_paden]
    r += ["", "---",
          "Lees de getallen zo: pHash ≤ 10 = globaal hetzelfde beeld; SSIM ≥ 0,7 = structureel sterk gelijk; "
          "randen ≥ 0,6 = vormen en lijnen lijken sterk; ΔE < 10 = vrijwel dezelfde kleuren. "
          "Een hogere score bij 'gespiegeld' wijst op een gespiegelde overname. "
          "Lage scores sluiten overname van creatieve elementen niet uit (andere kleur, schaal of perspectief); "
          "hoge scores bewijzen haar niet (zelfde onderwerp, genre of technisch bepaalde vorm)."]
    print("\n".join(r))


if __name__ == "__main__":
    main()
