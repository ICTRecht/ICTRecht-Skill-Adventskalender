#!/usr/bin/env python3
"""
Maak het interactieve HTML-rapport van Na-aap-detector

Je schrijft de analyse (vergelijking per element, juridische duiding,
inschatting, kerstoordeel) als JSON, volgens references/rapport-json.md.
Dit script voegt daar de objectieve meting aan toe en zet alles in één
zelfstandig HTML-bestand (assets/rapport.html als sjabloon):

- bij teksten: beide teksten naast elkaar, met letterlijk gedeelde passages
  en parafrases gemarkeerd en aan elkaar gekoppeld;
- bij beelden: de afbeeldingen (verkleind en ingebed), per gekoppeld paar
  een schuif, doorzicht, verschil- en knippermodus, plus de meetcijfers.

Gebruik:
  python maak_rapport.py analyse.json --tekst A.txt B.txt --out rapport.html
  python maak_rapport.py analyse.json --beeld-a A1.jpg A2.jpg --beeld-b B1.jpg --out rapport.html
  python maak_rapport.py analyse.json --out rapport.html          # zonder meting

Opties:
  --min-woorden N   minimale lengte gedeelde passage (standaard 6, korte teksten 4)
  --geen-trim       egale randen van beelden niet wegsnijden
  --max-px N        langste zijde van ingebedde beelden (standaard 900)

Vereist: Python 3; voor beelden Pillow en numpy.
"""
import argparse
import base64
import datetime
import io
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
SJABLOON = os.path.join(HIER, "..", "assets", "rapport.html")


# ---------------------------------------------------------------- tekst
def tekstmeting(pad_a, pad_b, min_woorden):
    import vergelijk_teksten as vt
    ta_tekst = vt.lees_tekst(pad_a).replace("\r\n", "\n")
    tb_tekst = vt.lees_tekst(pad_b).replace("\r\n", "\n")
    r = vt.analyseer(ta_tekst, tb_tekst, max(3, min_woorden))

    def spans(tekst):
        return [(m.start(), m.end()) for m in vt.WOORD_RE.finditer(tekst)
                if vt.normaliseer(m.group())]

    def zin_spans(tekst):
        uit, cur = [], 0
        for z in vt.zinnen(tekst):
            i = tekst.find(z, cur)
            if i < 0:
                i = tekst.find(z)
            if i < 0:
                uit.append(None)
                continue
            uit.append((i, i + len(z)))
            cur = i + len(z)
        return uit

    sa, sb = spans(ta_tekst), spans(tb_tekst)
    za, zb = zin_spans(ta_tekst), zin_spans(tb_tekst)
    lo = r["letterlijke_overlap"]

    passages = []
    lab_a = [None] * len(ta_tekst)
    lab_b = [None] * len(tb_tekst)
    for n, p in enumerate(lo["passages"]):
        pid = f"p{n + 1}"
        k = p["woorden"]
        ia, ib = p["pos_a"], p["pos_b"]
        a0, a1 = sa[ia][0], sa[min(ia + k, len(sa)) - 1][1]
        b0, b1 = sb[ib][0], sb[min(ib + k, len(sb)) - 1][1]
        for x in range(a0, a1):
            lab_a[x] = pid
        for x in range(b0, b1):
            lab_b[x] = pid
        rel_a, rel_b = ia / max(1, len(sa)), ib / max(1, len(sb))
        passages.append({"id": pid, "woorden": k, "pos_a": ia, "pos_b": ib,
                         "verplaatst": abs(rel_a - rel_b) > 0.25})

    para = []
    pz_a = [None] * len(ta_tekst)
    pz_b = [None] * len(tb_tekst)
    for n, m in enumerate(r["zinnen"]["parafrase_kandidaten"]):
        zid = f"z{n + 1}"
        sa_ = za[m["zin_a"]] if m["zin_a"] is not None and m["zin_a"] < len(za) else None
        sb_ = zb[m["zin_b"]] if m["zin_b"] < len(zb) else None
        if not sa_ or not sb_:
            continue
        # een zin in A kan bij meerdere zinnen in B horen: eerste koppeling wint
        if any(pz_a[x] for x in range(*sa_)) or any(pz_b[x] for x in range(*sb_)):
            continue
        for x in range(*sa_):
            pz_a[x] = zid
        for x in range(*sb_):
            pz_b[x] = zid
        para.append({"id": zid, "zin_a": m["zin_a"] + 1, "zin_b": m["zin_b"] + 1,
                     "gelijkenis": m["gelijkenis"]})

    def segmenten(tekst, lab, pz):
        segs, start = [], 0
        for i in range(1, len(tekst) + 1):
            if i == len(tekst) or lab[i] != lab[start] or pz[i] != pz[start]:
                s = {"t": tekst[start:i]}
                if lab[start]:
                    s["p"] = lab[start]
                if pz[start]:
                    s["z"] = pz[start]
                segs.append(s)
                start = i
        return segs

    z = r["zinnen"]
    return {
        "A": {"segmenten": segmenten(ta_tekst, lab_a, pz_a)},
        "B": {"segmenten": segmenten(tb_tekst, lab_b, pz_b)},
        "passages": passages,
        "parafrases": para,
        "stats": {
            "dekking_A_pct": lo["dekking_A_pct"], "dekking_B_pct": lo["dekking_B_pct"],
            "aantal_passages": lo["aantal_passages"], "langste": lo["langste_passage_woorden"],
            "min_woorden": lo["min_woorden_per_passage"],
            "parafrase": z["B_zinnen_parafrase_kandidaat"],
            "letterlijke_zinnen": z["B_zinnen_letterlijk_uit_A"],
            "volgorde": z["volgorde_gelijkheid"],
            "jaccard": r["woordcombinaties_jaccard_3gram"],
            "indicatie": vt.indicatie(r),
        },
    }


# ---------------------------------------------------------------- beeld
def beeldmeting(paden_a, paden_b, trim, max_px):
    import vergelijk_beelden as vb

    def inbed(img):
        img = img.copy()
        img.thumbnail((max_px, max_px))
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=82, optimize=True)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

    A = [(os.path.basename(p), vb.laad(p, trim)) for p in paden_a]
    B = [(os.path.basename(p), vb.laad(p, trim)) for p in paden_b]
    matrix = [[vb.vergelijk_paar(a, b) for _, b in B] for _, a in A]
    paren = []
    for i, rij in enumerate(matrix):
        j = max(range(len(rij)), key=lambda j: rij[j]["score"])
        m = rij[j]
        paren.append({
            "A": f"A{i + 1}", "B": f"B{j + 1}", "score": m["score"],
            "score_normaal": m["score_normaal"], "score_gespiegeld": m["score_gespiegeld"],
            "orientatie": m["beste_orientatie"], "duiding": vb.duiding(m["score"]),
            "palet_deltaE": m["palet_deltaE"], "kleurduiding": vb.kleurduiding(m["palet_deltaE"]),
            "metingen": m["gespiegeld"] if m["beste_orientatie"] == "gespiegeld" else m["normaal"],
            "verhouding_a": m["verhouding_a"], "verhouding_b": m["verhouding_b"],
        })
    beelden, paletten = {}, {}
    for pref, lijst in (("A", A), ("B", B)):
        for n, (naam, img) in enumerate(lijst):
            k = f"{pref}{n + 1}"
            beelden[k] = {"naam": naam, "src": inbed(img)}
            paletten[k] = [{"hex": c["hex"], "aandeel": c["aandeel"]}
                           for c in vb.palet(img, achtergrond=img.info.get("achtergrond"))]
    return {"paren": paren, "beelden": beelden, "paletten": paletten,
            "lijst_A": [f"A{n + 1}" for n in range(len(A))],
            "lijst_B": [f"B{n + 1}" for n in range(len(B))],
            "matrix": [[m["score"] for m in rij] for rij in matrix]}


# ---------------------------------------------------------------- controle
VERPLICHT = ["titel", "in_het_kort", "inschatting", "elementen", "duiding"]


def controleer(d):
    fout = [k for k in VERPLICHT if not d.get(k)]
    if fout:
        sys.exit("analyse.json mist: " + ", ".join(fout) + " (zie references/rapport-json.md)")
    if str(d["inschatting"]).lower() not in ("hoog", "middel", "laag", "onzeker"):
        sys.exit("inschatting moet hoog, middel, laag of onzeker zijn")
    for e in d["elementen"]:
        if str(e.get("status", "?"))[:1].upper() not in "CSTID?":
            sys.exit(f"onbekende status bij {e.get('id')}: {e.get('status')}")
    ko = d.get("kerstoordeel")
    if ko and not (1 <= int(ko.get("ballen", 0)) <= 5):
        sys.exit("kerstoordeel.ballen moet 1 tot en met 5 zijn")


def main():
    ap = argparse.ArgumentParser(description="Maak het interactieve HTML-rapport")
    ap.add_argument("analyse", help="JSON met de analyse (zie references/rapport-json.md)")
    ap.add_argument("--tekst", nargs=2, metavar=("A", "B"), help="tekstbestanden van A en B")
    ap.add_argument("--beeld-a", nargs="+", help="afbeelding(en) van A")
    ap.add_argument("--beeld-b", nargs="+", help="afbeelding(en) van B")
    ap.add_argument("--min-woorden", type=int, default=6)
    ap.add_argument("--geen-trim", action="store_true")
    ap.add_argument("--max-px", type=int, default=900)
    ap.add_argument("--out", default="rapport.html")
    args = ap.parse_args()

    with open(args.analyse, encoding="utf-8") as f:
        d = json.load(f)
    controleer(d)
    d.setdefault("datum", datetime.date.today().strftime("%d-%m-%Y"))
    meting = d.get("meting") or {}
    if args.tekst:
        meting["tekst"] = tekstmeting(args.tekst[0], args.tekst[1], args.min_woorden)
    if args.beeld_a or args.beeld_b:
        if not (args.beeld_a and args.beeld_b):
            sys.exit("Geef zowel --beeld-a als --beeld-b op.")
        meting["beeld"] = beeldmeting(args.beeld_a, args.beeld_b, not args.geen_trim, args.max_px)
    d["meting"] = meting

    with open(SJABLOON, encoding="utf-8") as f:
        html = f.read()
    data = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    html = html.replace("__RAPPORT_DATA__", data, 1)
    titel = re.sub(r"[<>&]", "", d["titel"])
    html = html.replace("<title>Na-aap-detector</title>",
                        f"<title>Na-aap-detector · {titel}</title>", 1)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(html)
    kb = os.path.getsize(args.out) // 1024
    print(f"Rapport geschreven: {args.out} ({kb} kB)")
    if "beeld" in meting:
        for p in meting["beeld"]["paren"]:
            print(f"  {p['A']} ↔ {p['B']}: score {p['score']} ({p['orientatie']})")
    if "tekst" in meting:
        s = meting["tekst"]["stats"]
        print(f"  tekst: {s['aantal_passages']} passages, dekking A {s['dekking_A_pct']}% / B {s['dekking_B_pct']}%")


if __name__ == "__main__":
    main()
