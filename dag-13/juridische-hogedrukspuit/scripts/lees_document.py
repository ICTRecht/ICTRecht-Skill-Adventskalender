#!/usr/bin/env python3
"""Toon een document als genummerde alinea's, zodat je wijzigingen per alinea kunt opgeven.

Gebruik:
    python scripts/lees_document.py contract.docx            # leesbare lijst
    python scripts/lees_document.py contract.docx --json     # als JSON

Elke alinea krijgt een nummer [p12]. Die nummers gebruik je in wijzigingen.json.
Koppen (artikeltitels) zijn gemarkeerd met ###. Lege alinea's worden overgeslagen
in de weergave, maar tellen wel mee in de nummering.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from docbron import open_als_docx, genummerde_alineas  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("document")
    ap.add_argument("--json", action="store_true", help="uitvoer als JSON")
    args = ap.parse_args()

    d, pad = open_als_docx(args.document)
    alineas = genummerde_alineas(d)
    if args.json:
        print(json.dumps([{k: v for k, v in a.items() if k != "element"} for a in alineas],
                         ensure_ascii=False, indent=1))
        return
    if pad.name != Path(args.document).name:
        print(f"(tekstbestand omgezet naar {pad} – gebruik dit .docx voor de redline)\n")
    for a in alineas:
        if not a["tekst"].strip():
            continue
        prefix = "### " if a["kop"] else ""
        tabel = " (tabel)" if a["in_tabel"] else ""
        print(f"[p{a['nr']}]{tabel} {prefix}{a['tekst']}")


if __name__ == "__main__":
    main()
