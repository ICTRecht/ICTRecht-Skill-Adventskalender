"""Controleert of elk citaat in analyse.json letterlijk in het brondocument staat.

Gebruik: python verify_citations.py analyse.json <tekstmap> [--write]

Elk object met de sleutels "document" en "citaat" wordt gecontroleerd tegen
<tekstmap>/<bestand-stem>.txt, waarbij "bestand" uit de documentenlijst komt.
Witruimte, aanhalingstekens en markdown-opmaak tellen niet mee. Een weglating
schrijf je als [...]: de delen moeten dan in volgorde voorkomen.
Met --write krijgt elk citaat "geverifieerd": true/false.
Exitcode 1 als er een citaat niet gevonden is.
"""
import difflib
import sys
from pathlib import Path

from common import bewaar, laad, normaliseer


def citaten(obj):
    if isinstance(obj, dict):
        if "document" in obj and "citaat" in obj:
            yield obj
        for v in obj.values():
            yield from citaten(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from citaten(v)


def gevonden(citaat, bron):
    pos = 0
    for deel in normaliseer(citaat).split("[...]"):
        deel = deel.strip()
        if not deel:
            continue
        i = bron.find(deel, pos)
        if i < 0:
            return False
        pos = i + len(deel)
    return True


def dichtstbij(citaat, bron):
    c = normaliseer(citaat)
    m = difflib.SequenceMatcher(None, bron, c, autojunk=False).find_longest_match(0, len(bron), 0, len(c))
    start = max(0, m.a - m.b)
    return bron[start:start + len(c) + 20]


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    analyse_pad, tekstmap = sys.argv[1], Path(sys.argv[2])
    analyse = laad(analyse_pad)
    bestanden = {d["id"]: Path(d["bestand"]).stem for d in analyse["documenten"]}
    teksten = {}
    fout = 0
    totaal = 0
    for c in citaten({k: v for k, v in analyse.items() if k != "berekend"}):
        totaal += 1
        doc = c["document"]
        if doc not in bestanden:
            print(f"ONBEKEND DOCUMENT {doc}: {c['citaat'][:60]}")
            c["geverifieerd"] = False
            fout += 1
            continue
        if doc not in teksten:
            teksten[doc] = normaliseer((tekstmap / f"{bestanden[doc]}.txt").read_text(encoding="utf-8"))
        ok = gevonden(c["citaat"], teksten[doc])
        c["geverifieerd"] = ok
        if not ok:
            fout += 1
            print(f"NIET GEVONDEN in {doc} ({c.get('vindplaats', '?')}):\n  citaat: {c['citaat']}\n  dichtst: {dichtstbij(c['citaat'], teksten[doc])}\n")
    print(f"{totaal - fout} van {totaal} citaten letterlijk teruggevonden.")
    if "--write" in sys.argv:
        bewaar(analyse_pad, analyse)
    sys.exit(1 if fout else 0)


if __name__ == "__main__":
    main()
