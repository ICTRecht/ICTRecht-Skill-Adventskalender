#!/usr/bin/env python3
"""
Vergelijk twee teksten (A = origineel/eerder, B = vermeende kopie/later) en
meet objectief waar ze overeenkomen.

Wat het script meet (en wat niet):
- letterlijk gedeelde passages (ook als ze in een andere volgorde staan)
- welk deel van A en B uit gedeelde passages bestaat (dekking)
- zinnen in B die sterk lijken op een zin in A maar niet letterlijk zijn
  (parafrase-kandidaten)
- of de gedeelde zinnen in dezelfde volgorde staan (structuur)
- opvallende woorden die beide teksten delen

Het script zegt NIETS over auteursrecht. Het levert feiten aan voor de
juridische analyse. Een hoge overlap in een clichétekst is iets anders dan
een hoge overlap in een eigenzinnige tekst.

Gebruik:
  python vergelijk_teksten.py A.txt B.txt
  python vergelijk_teksten.py A.docx B.pdf --min-woorden 5
  python vergelijk_teksten.py "tekst A" "tekst B" --letterlijk
  python vergelijk_teksten.py A.txt B.txt --json > resultaat.json

Ondersteunt .txt, .md, .docx (python-docx) en .pdf (pdftotext of pypdf).
"""
import argparse
import json
import os
import re
import subprocess
import sys
from difflib import SequenceMatcher

STOPWOORDEN = set("""
de het een en of maar want dus dat die dit deze er hier daar van in op aan met
voor door bij uit over onder tot naar om als dan ook nog al wel niet geen
is zijn was waren wordt worden werd werden heeft hebben had hadden kan kunnen
zal zullen zou zouden moet moeten mag mogen wil willen ik jij je u hij zij ze
wij we jullie hun hen hem haar mijn jouw uw ons onze zich zelf wat wie waar
hoe waarom wanneer welke elk elke ieder alle veel meer meest minder zo te
nu toen reeds eens heel zeer echter omdat terwijl zodat hoewel tijdens
the a an and or but of to in on at for with by from is are was were be been
it this that these those as not no
""".split())


# ---------------------------------------------------------------- inlezen
def lees_tekst(pad_of_tekst, letterlijk=False):
    if letterlijk:
        return pad_of_tekst
    if not os.path.exists(pad_of_tekst):
        sys.exit(f"Bestand niet gevonden: {pad_of_tekst} "
                 f"(gebruik --letterlijk om tekst direct mee te geven)")
    ext = os.path.splitext(pad_of_tekst)[1].lower()
    if ext == ".docx":
        try:
            import docx  # python-docx
        except ImportError:
            sys.exit("python-docx ontbreekt: pip install python-docx")
        d = docx.Document(pad_of_tekst)
        return "\n\n".join(p.text for p in d.paragraphs)
    if ext == ".pdf":
        try:
            out = subprocess.run(["pdftotext", "-layout", pad_of_tekst, "-"],
                                 capture_output=True, text=True, check=True)
            return out.stdout
        except (FileNotFoundError, subprocess.CalledProcessError):
            try:
                from pypdf import PdfReader
            except ImportError:
                sys.exit("Geen pdftotext of pypdf beschikbaar om de PDF te lezen.")
            return "\n\n".join((p.extract_text() or "") for p in PdfReader(pad_of_tekst).pages)
    with open(pad_of_tekst, encoding="utf-8", errors="replace") as f:
        return f.read()


# ---------------------------------------------------------------- tokens
WOORD_RE = re.compile(r"[\wÀ-ÿ'’-]+", re.UNICODE)


def normaliseer(woord):
    return woord.lower().strip("'’-")


def tokens_met_posities(tekst):
    """Geeft lijst van (genormaliseerd_woord, origineel_woord)."""
    return [(normaliseer(m.group()), m.group()) for m in WOORD_RE.finditer(tekst)
            if normaliseer(m.group())]


def zinnen(tekst):
    delen = re.split(r"(?<=[.!?…])\s+|\n\s*\n", tekst)
    return [z.strip() for z in delen if len(WOORD_RE.findall(z)) >= 3]


def alineas(tekst):
    return [a for a in re.split(r"\n\s*\n", tekst) if a.strip()]


# ---------------------------------------------------------------- gedeelde passages
def gedeelde_passages(ta, tb, n):
    """Alle maximale gemeenschappelijke woordreeksen van >= n woorden,
    ook als ze in B op een andere plek staan. Gretig ontdubbeld: langste eerst."""
    a = [t[0] for t in ta]
    b = [t[0] for t in tb]
    if len(a) < n or len(b) < n:
        return []
    index = {}
    for j in range(len(b) - n + 1):
        index.setdefault(tuple(b[j:j + n]), []).append(j)
    kandidaten = []
    for i in range(len(a) - n + 1):
        for j in index.get(tuple(a[i:i + n]), []):
            if i > 0 and j > 0 and a[i - 1] == b[j - 1]:
                continue  # niet maximaal: begint eerder
            k = n
            while i + k < len(a) and j + k < len(b) and a[i + k] == b[j + k]:
                k += 1
            kandidaten.append((k, i, j))
    kandidaten.sort(key=lambda x: (-x[0], x[1]))
    bezet_a, bezet_b, gekozen = set(), set(), []
    for k, i, j in kandidaten:
        ra, rb = set(range(i, i + k)), set(range(j, j + k))
        if ra & bezet_a or rb & bezet_b:
            # gedeeltelijke overlap: alleen houden als het vrije deel nog >= n is
            vrij = [x for x in range(i, i + k) if x not in bezet_a]
            if len(vrij) < n:
                continue
        bezet_a |= ra
        bezet_b |= rb
        gekozen.append({"woorden": k, "pos_a": i, "pos_b": j,
                        "tekst": " ".join(t[1] for t in ta[i:i + k])})
    gekozen.sort(key=lambda p: p["pos_a"])
    return gekozen, bezet_a, bezet_b


def ngram_jaccard(a, b, n=3):
    ga = {tuple(a[i:i + n]) for i in range(len(a) - n + 1)}
    gb = {tuple(b[i:i + n]) for i in range(len(b) - n + 1)}
    if not ga or not gb:
        return 0.0
    return len(ga & gb) / len(ga | gb)


# ---------------------------------------------------------------- zinnen
def zin_matches(za, zb):
    norm = lambda z: [normaliseer(w) for w in WOORD_RE.findall(z)]
    na = [norm(z) for z in za]
    resultaten = []
    for jb, z in enumerate(zb):
        w = norm(z)
        beste, beste_i = 0.0, None
        for ia, wa in enumerate(na):
            # snelle voorselectie op gedeelde woorden
            if not set(w) & set(wa):
                continue
            r = SequenceMatcher(None, wa, w, autojunk=False).ratio()
            if r > beste:
                beste, beste_i = r, ia
        resultaten.append({"zin_b": jb, "zin_a": beste_i, "gelijkenis": round(beste, 2)})
    return resultaten


def volgorde_gelijkheid(paren):
    """Fractie van paren gematchte zinnen die in A en B dezelfde volgorde hebben."""
    p = [(m["zin_a"], m["zin_b"]) for m in paren]
    if len(p) < 2:
        return None
    goed = totaal = 0
    for x in range(len(p)):
        for y in range(x + 1, len(p)):
            if p[x][0] == p[y][0]:
                continue
            totaal += 1
            if (p[x][0] < p[y][0]) == (p[x][1] < p[y][1]):
                goed += 1
    return round(goed / totaal, 2) if totaal else None


def opvallende_gedeelde_woorden(a, b, max_aantal=25):
    from collections import Counter
    ca, cb = Counter(a), Counter(b)
    gedeeld = [w for w in ca if w in cb and len(w) >= 5 and w not in STOPWOORDEN
               and not w.isdigit()]
    # zeldzaam in beide = opvallender
    gedeeld.sort(key=lambda w: (ca[w] + cb[w], -len(w)))
    return gedeeld[:max_aantal]


# ---------------------------------------------------------------- rapport
def kort(tekst, max_woorden=30):
    w = tekst.split()
    return tekst if len(w) <= max_woorden else " ".join(w[:max_woorden]) + " …"


def analyseer(tekst_a, tekst_b, min_woorden):
    ta, tb = tokens_met_posities(tekst_a), tokens_met_posities(tekst_b)
    a, b = [t[0] for t in ta], [t[0] for t in tb]
    res = gedeelde_passages(ta, tb, min_woorden)
    passages, bezet_a, bezet_b = res if res else ([], set(), set())
    za, zb = zinnen(tekst_a), zinnen(tekst_b)
    matches = zin_matches(za, zb)
    letterlijk = [m for m in matches if m["gelijkenis"] >= 0.95]
    parafrase = [m for m in matches if 0.5 <= m["gelijkenis"] < 0.95]
    for m in parafrase:
        m["tekst_a"] = za[m["zin_a"]]
        m["tekst_b"] = zb[m["zin_b"]]
    return {
        "omvang": {
            "A": {"woorden": len(a), "zinnen": len(za), "alineas": len(alineas(tekst_a))},
            "B": {"woorden": len(b), "zinnen": len(zb), "alineas": len(alineas(tekst_b))},
        },
        "letterlijke_overlap": {
            "min_woorden_per_passage": min_woorden,
            "aantal_passages": len(passages),
            "langste_passage_woorden": max((p["woorden"] for p in passages), default=0),
            "dekking_A_pct": round(100 * len(bezet_a) / len(a), 1) if a else 0,
            "dekking_B_pct": round(100 * len(bezet_b) / len(b), 1) if b else 0,
            "passages": passages,
        },
        "woordcombinaties_jaccard_3gram": round(ngram_jaccard(a, b, 3), 3),
        "zinnen": {
            "B_zinnen_letterlijk_uit_A": len(letterlijk),
            "B_zinnen_parafrase_kandidaat": len(parafrase),
            "B_zinnen_zonder_tegenhanger": len(zb) - len(letterlijk) - len(parafrase),
            "volgorde_gelijkheid": volgorde_gelijkheid(letterlijk + parafrase),
            "parafrase_kandidaten": sorted(parafrase, key=lambda m: -m["gelijkenis"]),
        },
        "opvallende_gedeelde_woorden": opvallende_gedeelde_woorden(a, b),
    }


def indicatie(r):
    d = max(r["letterlijke_overlap"]["dekking_A_pct"], r["letterlijke_overlap"]["dekking_B_pct"])
    p = r["zinnen"]["B_zinnen_parafrase_kandidaat"]
    if d >= 60:
        return "zeer veel letterlijke overlap (grotendeels kopie)"
    if d >= 25:
        return "substantiële letterlijke overlap"
    if d >= 5 or p >= 3:
        return "gedeeltelijke overlap (letterlijk en/of parafrase)"
    if d > 0 or p > 0:
        return "beperkte overlap"
    return "geen meetbare tekstuele overlap (overeenkomst kan nog in idee, thema of structuur zitten)"


def markdown(r):
    o, lo, z = r["omvang"], r["letterlijke_overlap"], r["zinnen"]
    regels = [
        "# Tekstvergelijking A ↔ B (objectieve meting)",
        "",
        f"**Indicatie:** {indicatie(r)}. _Dit is een meting, geen juridisch oordeel._",
        "",
        "| | A | B |",
        "|---|---|---|",
        f"| Woorden | {o['A']['woorden']} | {o['B']['woorden']} |",
        f"| Zinnen | {o['A']['zinnen']} | {o['B']['zinnen']} |",
        f"| Alinea's | {o['A']['alineas']} | {o['B']['alineas']} |",
        f"| Deel van de tekst in letterlijk gedeelde passages | {lo['dekking_A_pct']}% | {lo['dekking_B_pct']}% |",
        "",
        f"- Letterlijk gedeelde passages (≥ {lo['min_woorden_per_passage']} woorden): "
        f"**{lo['aantal_passages']}**, langste {lo['langste_passage_woorden']} woorden",
        f"- Overlap woordcombinaties (3-gram Jaccard): {r['woordcombinaties_jaccard_3gram']}",
        f"- Zinnen in B: {z['B_zinnen_letterlijk_uit_A']} (vrijwel) letterlijk uit A, "
        f"{z['B_zinnen_parafrase_kandidaat']} parafrase-kandidaat, "
        f"{z['B_zinnen_zonder_tegenhanger']} zonder duidelijke tegenhanger",
        f"- Volgorde van overeenkomende zinnen gelijk: "
        f"{'n.v.t.' if z['volgorde_gelijkheid'] is None else str(int(z['volgorde_gelijkheid']*100)) + '%'}",
        "",
    ]
    if lo["passages"]:
        regels += ["## Letterlijk gedeelde passages", "",
                   "| # | Woorden | Positie A | Positie B | Passage (ingekort) |",
                   "|---|---|---|---|---|"]
        for n, p in enumerate(sorted(lo["passages"], key=lambda p: -p["woorden"])[:25], 1):
            regels.append(f"| {n} | {p['woorden']} | woord {p['pos_a']} | woord {p['pos_b']} | "
                          f"{kort(p['tekst']).replace('|', '/')} |")
        regels.append("")
    if z["parafrase_kandidaten"]:
        regels += ["## Parafrase-kandidaten (zin in B lijkt op zin in A)", ""]
        for m in z["parafrase_kandidaten"][:15]:
            regels += [f"- **{int(m['gelijkenis']*100)}%** — A{m['zin_a']+1}: “{kort(m['tekst_a'], 25)}”",
                       f"  ↔ B{m['zin_b']+1}: “{kort(m['tekst_b'], 25)}”"]
        regels.append("")
    if r["opvallende_gedeelde_woorden"]:
        regels += ["## Opvallende gedeelde woorden (zeldzaam in beide teksten)", "",
                   ", ".join(r["opvallende_gedeelde_woorden"]), ""]
    regels += ["---",
               "Let op: overlap in standaardformuleringen, feiten, titels, citaten uit derden of "
               "vaste juridische zinnen zegt weinig. Beoordeel per passage of er vrije en creatieve "
               "keuzes van de maker van A in zitten (zie references/juridisch-kader.md)."]
    return "\n".join(regels)


def main():
    ap = argparse.ArgumentParser(description="Objectieve tekstvergelijking A ↔ B")
    ap.add_argument("a", help="bestand (of tekst met --letterlijk) van uiting A (origineel)")
    ap.add_argument("b", help="bestand (of tekst met --letterlijk) van uiting B (vermeende kopie)")
    ap.add_argument("--min-woorden", type=int, default=6,
                    help="minimale lengte van een gedeelde passage (standaard 6)")
    ap.add_argument("--letterlijk", action="store_true", help="a en b zijn tekst, geen bestanden")
    ap.add_argument("--json", action="store_true", help="geef JSON in plaats van markdown")
    args = ap.parse_args()
    tekst_a = lees_tekst(args.a, args.letterlijk)
    tekst_b = lees_tekst(args.b, args.letterlijk)
    r = analyseer(tekst_a, tekst_b, max(3, args.min_woorden))
    r["indicatie"] = indicatie(r)
    print(json.dumps(r, ensure_ascii=False, indent=2) if args.json else markdown(r))


if __name__ == "__main__":
    main()
