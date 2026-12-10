#!/usr/bin/env python3
"""Vuilmeter: meet hoe 'vuil' een juridisch document is, per artikel en in totaal.

Gebruik:
    python scripts/meet_vuil.py contract.docx                      # nulmeting
    python scripts/meet_vuil.py contract.docx --na schoon.docx     # voor/na-vergelijking
    python scripts/meet_vuil.py contract.docx --json               # als JSON

Bij een redline-bestand (--na) telt de tekst zoals die is ná het accepteren
van alle wijzigingen.

Wat er gemeten wordt (per artikel en totaal):
- woorden per zin en het aantal lange zinnen (> 25 woorden)
- wolwoorden uit assets/wolwoorden.tsv (per 100 woorden)
- passieve zinnen (vorm van 'worden' + voltooid deelwoord, benadering)
- lange woorden (13+ letters)
- leesbaarheid volgens Flesch-Douma (hoger = makkelijker; ~60+ is goed leesbaar)
- documentbreed: gedefinieerde begrippen die nergens terugkomen en
  verwijzingen naar artikelnummers die niet bestaan.

De vuilscore (0-100, hoger = vuiler) combineert zinslengte (35%), wolwoorden (35%),
passief (15%) en lange woorden (15%). Het is een meetlat, geen oordeel: een
lange zin met een noodzakelijke uitzondering is geen vuil.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from docbron import open_als_docx, genummerde_alineas, artikelen  # noqa: E402

HIER = Path(__file__).resolve().parent
WOLLIJST = HIER.parent / "assets" / "wolwoorden.tsv"

OORDELEN = [
    (15, "Zo schoon als verse sneeuw", "❄️"),
    (30, "Licht berijpt", "🌨️"),
    (45, "Dennennaalden in de vloerbedekking", "🎄"),
    (60, "Pekelpap op de stoep", "🧂"),
    (101, "Modderige kerstmarkt na de dooi", "🟫"),
]


def laad_wolwoorden():
    uit = []
    for regel in WOLLIJST.read_text(encoding="utf-8").splitlines():
        if not regel.strip() or regel.startswith("#"):
            continue
        delen = regel.split("\t")
        term = delen[0].strip().lower()
        alt = delen[1].strip() if len(delen) > 1 else ""
        if alt == "(laten staan)":
            continue  # bewust geen vuil
        if term == "welke":
            # alleen als betrekkelijk voornaamwoord ("de gegevens welke"), niet als vraagwoord
            uit.append((term, re.compile(r"(?:,\s*|\b(?:de|het|een|alle|die|deze)\s+[\wÀ-ÿ-]+\s+)welke\b", re.IGNORECASE)))
            continue
        patroon = re.compile(r"(?<![\wÀ-ÿ])" + re.escape(term).replace(r"\ ", r"\s+") + r"(?![\wÀ-ÿ])",
                             re.IGNORECASE)
        uit.append((term, patroon))
    # langste eerst, zodat "in het geval dat" niet ook als "indien" telt
    uit.sort(key=lambda x: -len(x[0]))
    return uit


WOLWOORDEN = laad_wolwoorden()
WOORD_RE = re.compile(r"[A-Za-zÀ-ÿ0-9][\wÀ-ÿ'-]*")
ZIN_RE = re.compile(r"(?<=[.!?;])\s+(?=[A-ZÀ-Ý0-9(\"“'])|\n+")
PASSIEF_RE = re.compile(
    r"\b(wordt|worden|werd|werden|geworden)\b"
    r"(?:\W+\w+){0,8}?\W+(ge\w{2,}(d|t|en)|(ver|be|ont|her|er)\w{2,}(d|t))\b",
    re.IGNORECASE)
# 'uitdrukkelijk van de hand wijzen' is een wettelijke eis (art. 6:225 lid 3 BW), geen vuil
GEEN_VUIL_RE = re.compile(r"uitdrukkelijk\W+(?:\w+\W+){0,3}van de hand", re.IGNORECASE)


def lettergrepen(woord):
    w = woord.lower()
    groepen = re.findall(r"[aeiouyàáâäèéêëìíîïòóôöùúûü]+", w)
    return max(1, len(groepen))


def zinnen(tekst):
    stukken = [z.strip() for z in ZIN_RE.split(tekst) if z and z.strip()]
    return [z for z in stukken if WOORD_RE.search(z)]


def meet_tekst(tekst):
    zz = zinnen(tekst)
    woorden = WOORD_RE.findall(tekst)
    n_w = len(woorden)
    n_z = max(1, len(zz))
    lang = sum(1 for z in zz if len(WOORD_RE.findall(z)) > 25)
    passief = sum(1 for z in zz if PASSIEF_RE.search(z))
    lange_woorden = sum(1 for w in woorden if len(w) >= 13)
    gevonden = []
    rest = GEEN_VUIL_RE.sub(" ", tekst)
    for term, pat in WOLWOORDEN:
        treffers = pat.findall(rest)
        if treffers:
            gevonden.extend([term] * len(treffers))
            rest = pat.sub(" ", rest)
    sylls = sum(lettergrepen(w) for w in woorden)
    wpz = n_w / n_z if n_w else 0
    flesch = 206.84 - 0.77 * (100 * sylls / n_w) - 0.93 * wpz if n_w else 0
    wol_dichtheid = 100 * len(gevonden) / n_w if n_w else 0
    score = (
        35 * min(1, max(0, (wpz - 12) / 18))
        + 35 * min(1, wol_dichtheid / 6)
        + 15 * min(1, (passief / n_z) / 0.6)
        + 15 * min(1, ((lange_woorden / n_w) if n_w else 0) / 0.12)
    )
    return {
        "woorden": n_w,
        "zinnen": len(zz),
        "woorden_per_zin": round(wpz, 1),
        "lange_zinnen": lang,
        "passieve_zinnen": passief,
        "wolwoorden": len(gevonden),
        "wolwoorden_lijst": sorted(set(gevonden)),
        "flesch_douma": round(flesch, 1),
        "vuilscore": round(score),
    }


DEF_RES = [
    re.compile(r"[\"“'‘]([A-ZÀ-Ý][\wÀ-ÿ\- ]{1,40})[\"”'’]\s*(?::|betekent|wordt verstaan|houdt in)"),
    re.compile(r"^\s*(?:\d+(?:\.\d+)*\.?\s+)?([A-ZÀ-Ý][\wÀ-ÿ\-]+(?: [A-ZÀ-Ýa-zà-ÿ][\wÀ-ÿ\-]+){0,3})\s*:\s+\S"),
    re.compile(r"hierna(?: gezamenlijk| ook)?(?: te noemen)?:?\s*[\"“'‘]([A-ZÀ-Ý][\wÀ-ÿ\- ]{1,40}?)[\"”'’]"),
]


def definities(alineas):
    """Vind gedefinieerde begrippen en tel hoe vaak ze elders voorkomen."""
    in_def_sectie = False
    gevonden = {}
    for a in alineas:
        t = a["tekst"]
        if a["kop"]:
            in_def_sectie = bool(re.search(r"definitie|begrippen|begripsbepaling", t, re.IGNORECASE))
            continue
        for i, rx in enumerate(DEF_RES):
            if i == 1 and not in_def_sectie:
                continue
            for m in rx.finditer(t):
                term = m.group(1).strip()
                if len(term) > 2 and term.lower() not in ("let op", "artikel", "noot"):
                    gevonden.setdefault(term, a["nr"])
    resultaat = []
    for term, nr in gevonden.items():
        pat = re.compile(r"(?<![\wÀ-ÿ])" + re.escape(term) + r"(s|en|'s)?(?![\wÀ-ÿ])")
        n = sum(len(pat.findall(a["tekst"])) for a in alineas if a["nr"] != nr)
        resultaat.append({"begrip": term, "alinea": nr, "elders_gebruikt": n})
    return resultaat


VERW_RE = re.compile(r"\b(?:artikel|artikelen|art\.|lid)\s+(\d+(?:\.\d+)*)(?![\d:])"
                     r"(?!\s*(?:van\s+(?:de|het|Boek)|BW|AVG|Aw|UAVG|Rv|Sr|Awb|lid\s+\d+\s+(?:BW|AVG)|AI|Wbp|Tw|Grondwet|EVRM|Handvest|Rome|Brussel|Richtlijn|Verordening|RL|VO|[A-Z]{2,}))",
                     re.IGNORECASE)


def kruisverwijzingen(alineas):
    """Vind interne verwijzingen ('artikel 7.2') naar nummers die geen kop of lid zijn."""
    bestaand = set()
    for a in alineas:
        t = a["tekst"].strip()
        m = re.match(r"^(?:artikel|art\.)?\s*(\d+(?:\.\d+)*)\.?\s", t, re.IGNORECASE)
        if m:
            bestaand.add(m.group(1).rstrip("."))
    if not bestaand:
        return {"gecontroleerd": False, "dood": []}
    # hoofdartikelen afleiden uit subleden (7.2 -> 7)
    for b in list(bestaand):
        bestaand.add(b.split(".")[0])
    dood = []
    for a in alineas:
        for m in VERW_RE.finditer(a["tekst"]):
            nr = m.group(1)
            if ":" in a["tekst"][m.start(): m.end() + 2]:
                continue
            if nr not in bestaand:
                dood.append({"verwijzing": m.group(0).strip(), "alinea": a["nr"]})
    return {"gecontroleerd": True, "dood": dood}


def oordeel(score):
    for grens, label, emoji in OORDELEN:
        if score < grens:
            return f"{emoji} {label}"
    return OORDELEN[-1][2] + " " + OORDELEN[-1][1]


def meet_document(pad):
    d, _ = open_als_docx(pad)
    alineas = genummerde_alineas(d)
    secties = []
    for s in artikelen(alineas):
        tekst = "\n".join(a["tekst"] for a in s["alineas"] if not a["kop"] and a["tekst"].strip())
        if not WOORD_RE.search(tekst):
            continue
        m = meet_tekst(tekst)
        m["titel"] = s["titel"][:70]
        secties.append(m)
    hele = "\n".join(a["tekst"] for a in alineas if not a["kop"] and a["tekst"].strip())
    totaal = meet_tekst(hele)
    defs = definities(alineas)
    verw = kruisverwijzingen(alineas)
    totaal["ongebruikte_definities"] = [x["begrip"] for x in defs if x["elders_gebruikt"] == 0]
    totaal["dode_verwijzingen"] = verw["dood"]
    totaal["verwijzingen_gecontroleerd"] = verw["gecontroleerd"]
    totaal["oordeel"] = oordeel(totaal["vuilscore"])
    return {"document": str(pad), "totaal": totaal, "artikelen": secties}


def balk(score, breed=10):
    vol = round(score / 100 * breed)
    return "█" * vol + "░" * (breed - vol)


def druk_af(voor, na=None):
    tv = voor["totaal"]
    print(f"VUILMETER  {Path(voor['document']).name}")
    if na:
        tn = na["totaal"]
        print(f"  Vuilscore      {tv['vuilscore']:>3} {balk(tv['vuilscore'])}  →  {tn['vuilscore']:>3} {balk(tn['vuilscore'])}")
        print(f"  Oordeel        {tv['oordeel']}  →  {tn['oordeel']}")
        rijen = [("Woorden", "woorden"), ("Woorden per zin", "woorden_per_zin"), ("Lange zinnen (>25)", "lange_zinnen"),
                 ("Passieve zinnen", "passieve_zinnen"), ("Wolwoorden", "wolwoorden"), ("Flesch-Douma", "flesch_douma")]
        for label, k in rijen:
            print(f"  {label:<20}{tv[k]:>7}  →  {tn[k]:>7}")
        if tv["woorden"]:
            print(f"  Weggespoeld      {round(100 * (tv['woorden'] - tn['woorden']) / tv['woorden'])}% van de woorden")
        print(f"  Ongebruikte definities  {len(tv['ongebruikte_definities'])} → {len(tn['ongebruikte_definities'])}")
        print(f"  Dode verwijzingen       {len(tv['dode_verwijzingen'])} → {len(tn['dode_verwijzingen'])}")
        print("\nPER ARTIKEL (voor → na)")
        na_per = {a["titel"]: a for a in na["artikelen"]}
        zelfde_aantal = len(na["artikelen"]) == len(voor["artikelen"])
        for i, a in enumerate(voor["artikelen"]):
            b = na_per.get(a["titel"]) or (na["artikelen"][i] if zelfde_aantal else None)
            if b:
                print(f"  {a['titel'][:45]:<46}{a['vuilscore']:>3} {balk(a['vuilscore'], 5)} → {b['vuilscore']:>3} {balk(b['vuilscore'], 5)}")
            else:
                print(f"  {a['titel'][:45]:<46}{a['vuilscore']:>3} {balk(a['vuilscore'], 5)} → (kop gewijzigd of verwijderd)")
        return
    print(f"  Vuilscore      {tv['vuilscore']} / 100  {balk(tv['vuilscore'])}   {tv['oordeel']}")
    print(f"  Woorden {tv['woorden']} · zinnen {tv['zinnen']} · {tv['woorden_per_zin']} woorden per zin · "
          f"{tv['lange_zinnen']} lange zinnen · {tv['passieve_zinnen']} passief · Flesch-Douma {tv['flesch_douma']}")
    print(f"  Wolwoorden ({tv['wolwoorden']}): {', '.join(tv['wolwoorden_lijst']) or '-'}")
    print(f"  Ongebruikte definities: {', '.join(tv['ongebruikte_definities']) or '-'}")
    if tv["verwijzingen_gecontroleerd"]:
        dv = ", ".join(f"{x['verwijzing']} (p{x['alinea']})" for x in tv["dode_verwijzingen"])
        print(f"  Dode verwijzingen: {dv or '-'}")
    else:
        print("  Dode verwijzingen: niet gecontroleerd (geen artikelnummering gevonden)")
    print("\nPER ARTIKEL")
    for a in sorted(voor["artikelen"], key=lambda x: -x["vuilscore"]):
        print(f"  {a['titel'][:45]:<46}{a['vuilscore']:>3} {balk(a['vuilscore'], 5)}  "
              f"{a['woorden_per_zin']} w/zin, wol: {', '.join(a['wolwoorden_lijst'][:5]) or '-'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("document")
    ap.add_argument("--na", help="het schoongespoten document (redline) om mee te vergelijken")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    voor = meet_document(args.document)
    na = meet_document(args.na) if args.na else None
    if args.json:
        print(json.dumps({"voor": voor, "na": na} if na else voor, ensure_ascii=False, indent=1))
    else:
        druk_af(voor, na)


if __name__ == "__main__":
    main()
