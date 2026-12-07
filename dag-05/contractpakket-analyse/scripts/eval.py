"""Meet of een analyse de bekende gebreken uit een testdossier vindt.

Gebruik: python eval.py analyse.json verwachting.json
Een gebrek telt als gevonden als er een bevinding is met hetzelfde type en
onderwerp (en dezelfde term, als de verwachting die noemt).
"""
import sys

from common import laad


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    bev = laad(sys.argv[1]).get("bevindingen", [])
    gebreken = laad(sys.argv[2])["gebreken"]
    gevonden = 0
    for g in gebreken:
        hit = next((f for f in bev if f["type"] == g["type"] and f["onderwerp"] == g["onderwerp"]
                    and (not g.get("term") or f.get("term") == g["term"])), None)
        gevonden += bool(hit)
        print(f"{'OK  ' if hit else 'MIST'} {g['id']} {g['type']:<20} {g['onderwerp']:<22} {hit['id'] if hit else g['beschrijving']}")
    print(f"\n{gevonden} van {len(gebreken)} gebreken gevonden; {len(bev)} bevindingen in totaal.")
    sys.exit(0 if gevonden == len(gebreken) else 1)


if __name__ == "__main__":
    main()
