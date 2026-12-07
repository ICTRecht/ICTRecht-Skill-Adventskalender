"""Deterministische vergelijking van een contractpakket.

Gebruik: python compare.py analyse.json [--tekst <tekstmap>] [--write] [--check]

Berekent uit de bepalingen en de rangorde:
  effectief   per relatie en onderwerp de geldende afspraak (of 'onbeslist')
  kandidaten  verschillen, definitieverschillen, hiaten, ontbrekende bijlagen, ketengaten
  keten       per onderwerp wat elke partij belooft tegenover wat zij kan verhalen
  dekking     welke kandidaten nog geen bevinding of afwijzing hebben
--write schrijft dit naar analyse.json onder "berekend".
--check geeft exitcode 1 als het schema niet klopt of kandidaten ongedekt zijn.
"""
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

from common import ONDERWERPEN, bewaar, fmt, getal, laad, normaliseer

fouten = []


def valideer(a):
    docs = {d["id"]: d for d in a["documenten"]}
    rel = {r["id"] for r in a["relaties"]}
    for d in a["documenten"]:
        if d.get("relatie") not in rel:
            fouten.append(f"document {d['id']}: onbekende relatie {d.get('relatie')}")
    ids = set()
    for b in a["bepalingen"]:
        for k in ("id", "relatie", "document", "onderwerp", "vindplaats", "citaat"):
            if k not in b:
                fouten.append(f"bepaling {b.get('id', '?')}: veld '{k}' ontbreekt")
        if b.get("onderwerp") not in ONDERWERPEN:
            fouten.append(f"bepaling {b.get('id')}: onbekend onderwerp {b.get('onderwerp')}")
        if b.get("document") in docs and docs[b["document"]]["relatie"] != b.get("relatie"):
            fouten.append(f"bepaling {b['id']}: document {b['document']} hoort niet bij relatie {b['relatie']}")
        if b.get("id") in ids:
            fouten.append(f"bepaling {b['id']}: dubbel id")
        ids.add(b.get("id"))
    for f in a.get("bevindingen", []):
        for bid in f.get("bepalingen", []):
            if bid not in ids:
                fouten.append(f"bevinding {f['id']}: verwijst naar onbekende bepaling {bid}")
        if not f.get("kandidaten") and not f.get("eigen_waarneming"):
            fouten.append(f"bevinding {f['id']}: geen kandidaten gekoppeld en niet gemarkeerd als eigen_waarneming")
        if not f.get("bepalingen") and not f.get("bronnen"):
            fouten.append(f"bevinding {f['id']}: geen bepalingen of bronnen, dus niet herleidbaar")


def dominantie(relatie):
    """Transitieve sluiting van de rangorde: dom[a] = documenten waar a boven gaat."""
    dom = defaultdict(set)
    for p in relatie.get("rangorde", {}).get("paren", []):
        dom[p["hoger"]].add(p["lager"])
    gewijzigd = True
    while gewijzigd:
        gewijzigd = False
        for a in list(dom):
            extra = set().union(*(dom[b] for b in dom[a] if b in dom)) - dom[a]
            if extra:
                dom[a] |= extra
                gewijzigd = True
    return dom


def sleutel(b):
    if b.get("onbeperkt"):
        return ("onbeperkt",)
    w = b.get("waarde")
    if isinstance(w, (int, float)):
        return ("getal", float(w))
    return ("tekst", normaliseer(w if isinstance(w, str) else b.get("waarde_tekst", "")).lower())


def sterkte(b, richting):
    """Hoe zwaar de verplichting voor de leverancier is: hoger is strenger."""
    if b is None:
        return -math.inf
    if b.get("onbeperkt"):
        return math.inf
    w = b.get("waarde")
    if not isinstance(w, (int, float)):
        return -math.inf
    return -w if richting == "lager_strenger" else w


def groep(b):
    return (b["onderwerp"], b.get("term")) if b["onderwerp"] == "definitie" else (b["onderwerp"], None)


def bereken(a, tekstmap):
    docs = {d["id"]: d for d in a["documenten"]}
    bep = {b["id"]: b for b in a["bepalingen"]}
    kandidaten, effectief = [], []
    eff_per = {}  # (relatie, onderwerp) -> lijst bepalingen die gelden

    for r in a["relaties"]:
        verworpen = {v["document"] for v in r.get("rangorde", {}).get("verworpen", [])}
        dom = dominantie(r)
        per = defaultdict(list)
        for b in a["bepalingen"]:
            if b["relatie"] == r["id"] and b["document"] not in verworpen:
                per[groep(b)].append(b)
        for (onderwerp, term), lijst in sorted(per.items(), key=lambda x: (x[0][0], x[0][1] or "")):
            ds = {b["document"] for b in lijst}
            maximaal = {d for d in ds if not any(d in dom.get(e, ()) for e in ds if e != d)}
            geldend = [b for b in lijst if b["document"] in maximaal]
            eenduidig = len({sleutel(b) for b in geldend}) == 1
            effectief.append({
                "relatie": r["id"], "onderwerp": onderwerp, "term": term,
                "status": "eenduidig" if eenduidig else "onbeslist",
                "bepalingen": [b["id"] for b in geldend],
                "overige": [b["id"] for b in lijst if b not in geldend],
                "weergave": fmt(geldend[0]) if eenduidig else " of ".join(dict.fromkeys(fmt(b) for b in geldend)),
            })
            if term is None:
                eff_per[(r["id"], onderwerp)] = geldend
            if len({sleutel(b) for b in lijst}) > 1:
                if onderwerp == "definitie":
                    kandidaten.append({"sleutel": f"definitie|{r['id']}|{term}", "type": "definitie",
                                       "omschrijving": f"Definitie '{term}' verschilt binnen {r['id']}",
                                       "bepalingen": [b["id"] for b in lijst]})
                else:
                    kandidaten.append({"sleutel": f"verschil|{r['id']}|{onderwerp}", "type": "verschil",
                                       "omschrijving": f"{ONDERWERPEN[onderwerp]['label']}: documenten in {r['id']} verschillen"
                                                       + ("" if eenduidig else ", rangorde beslist niet"),
                                       "bepalingen": [b["id"] for b in lijst]})
        for onderwerp, o in ONDERWERPEN.items():
            if o.get("kern") and (onderwerp, None) not in per:
                kandidaten.append({"sleutel": f"hiaat|{r['id']}|{onderwerp}", "type": "hiaat",
                                   "omschrijving": f"{o['label']} is in {r['id']} niet geregeld", "bepalingen": []})

    # ontbrekende bijlagen: verwijzingen in de tekst die binnen de relatie nergens 'bevat' zijn
    if tekstmap:
        aanwezig = defaultdict(set)
        for d in docs.values():
            aanwezig[d["relatie"]] |= {normaliseer(x).lower() for x in d.get("bevat", [])}
        for d in docs.values():
            pad = Path(tekstmap) / f"{Path(d['bestand']).stem}.txt"
            if not pad.exists():
                continue
            gezien = set()
            for m in re.finditer(r"\b(Bijlage|Annex|Appendix)\s+([0-9]+|[A-Z])\b", normaliseer(pad.read_text(encoding="utf-8"))):
                ref = f"{m.group(1)} {m.group(2)}"
                if ref.lower() not in aanwezig[d["relatie"]] and ref not in gezien:
                    gezien.add(ref)
                    kandidaten.append({"sleutel": f"verwijzing|{d['id']}|{ref}", "type": "verwijzing",
                                       "omschrijving": f"{d['id']} verwijst naar {ref}, die niet in het pakket zit",
                                       "bepalingen": []})

    # keten: van de eindafnemer naar boven
    keten_rel = []
    leveranciers = {r["leverancier"] for r in a["relaties"]}
    start = [r for r in a["relaties"] if r["afnemer"] not in leveranciers]
    if start:
        huidig = start[0]
        while huidig and huidig not in keten_rel:
            keten_rel.append(huidig)
            huidig = next((r for r in a["relaties"] if r["afnemer"] == huidig["leverancier"]), None)
    keten = []
    for onderwerp, o in ONDERWERPEN.items():
        if not o.get("keten") or len(keten_rel) < 2:
            continue
        richting = o["richting"]
        if not any((r["id"], onderwerp) in eff_per for r in keten_rel):
            continue
        knopen, gaten = [], []
        for beneden, boven in zip(keten_rel, keten_rel[1:]):
            belofte_l = eff_per.get((beneden["id"], onderwerp), [])
            verhaal_l = eff_per.get((boven["id"], onderwerp), [])
            if not belofte_l:
                knopen.append({"partij": beneden["leverancier"], "gat": False, "reden": "geen belofte naar beneden"})
                continue
            belofte = max(belofte_l, key=lambda b: sterkte(b, richting))
            verhaal = min(verhaal_l, key=lambda b: sterkte(b, richting)) if verhaal_l else None
            gat = sterkte(verhaal, richting) < sterkte(belofte, richting)
            k = {"partij": beneden["leverancier"], "belofte": belofte["id"], "verhaal": verhaal["id"] if verhaal else None,
                 "belofte_tekst": fmt(belofte), "verhaal_tekst": fmt(verhaal) if verhaal else "niet geregeld", "gat": gat}
            if gat:
                k["reden"] = "niet geregeld" if verhaal is None else (
                    "niet gekwantificeerd" if not isinstance(verhaal.get("waarde"), (int, float)) else "lager niveau")
                if verhaal and isinstance(verhaal.get("waarde"), (int, float)) and isinstance(belofte.get("waarde"), (int, float)):
                    d = abs(belofte["waarde"] - verhaal["waarde"])
                    eenheid = o["eenheid"]
                    k["verschil_tekst"] = (f"€ {getal(d)} ongedekt" if eenheid == "EUR" else
                                           f"{getal(d, 1)} procentpunt" if eenheid == "%" else f"{getal(d)} {eenheid} verschil")
                    if o.get("blootstelling"):
                        k["blootstelling"] = belofte["waarde"] - verhaal["waarde"]
                gaten.append(k)
            knopen.append(k)
        keten.append({"onderwerp": onderwerp, "relaties": [r["id"] for r in keten_rel], "knopen": knopen})
        if gaten:
            kandidaten.append({"sleutel": f"ketengat|{onderwerp}", "type": "ketengat",
                               "omschrijving": f"{o['label']}: " + "; ".join(
                                   f"{g['partij']} belooft {g['belofte_tekst']}, verhaalt {g['verhaal_tekst']}" for g in gaten),
                               "bepalingen": [g["belofte"] for g in gaten] + [g["verhaal"] for g in gaten if g["verhaal"]]})

    gedekt = {k for f in a.get("bevindingen", []) for k in f.get("kandidaten", [])} | \
             {x["kandidaat"] for x in a.get("afgewezen", [])}
    alle = {k["sleutel"] for k in kandidaten}
    blootstelling = defaultdict(float)
    for k in keten:
        for n in k["knopen"]:
            if n.get("blootstelling"):
                blootstelling[n["partij"]] += n["blootstelling"]
    return {
        "keten_partijen": [keten_rel[0]["afnemer"]] + [r["leverancier"] for r in keten_rel] if keten_rel else [],
        "effectief": effectief,
        "kandidaten": kandidaten,
        "keten": keten,
        "blootstelling": dict(blootstelling),
        "dekking": {"ongedekt": sorted(alle - gedekt), "onbekend": sorted(gedekt - alle)},
    }


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    pad = sys.argv[1]
    tekstmap = sys.argv[sys.argv.index("--tekst") + 1] if "--tekst" in sys.argv else None
    a = laad(pad)
    valideer(a)
    if fouten:
        print("SCHEMAFOUTEN:\n  " + "\n  ".join(fouten))
        sys.exit(1)
    res = bereken(a, tekstmap)
    print(f"{len(res['effectief'])} afspraken geconsolideerd, {len(res['kandidaten'])} kandidaten gevonden.")
    for k in res["kandidaten"]:
        status = "gedekt " if k["sleutel"] not in res["dekking"]["ongedekt"] else "OPEN   "
        print(f"  {status}{k['sleutel']}: {k['omschrijving']}")
    for partij, bedrag in res["blootstelling"].items():
        print(f"  Ongedekte aansprakelijkheid {partij}: € {getal(bedrag)}")
    if res["dekking"]["onbekend"]:
        print("Bevindingen of afwijzingen met onbekende kandidaat-sleutel: " + ", ".join(res["dekking"]["onbekend"]))
    if "--write" in sys.argv:
        a["berekend"] = res
        bewaar(pad, a)
    if "--check" in sys.argv and res["dekking"]["ongedekt"]:
        print(f"\n{len(res['dekking']['ongedekt'])} kandidaten zonder bevinding of afwijzing.")
        sys.exit(1)


if __name__ == "__main__":
    main()
