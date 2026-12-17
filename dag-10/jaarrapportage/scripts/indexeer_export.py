#!/usr/bin/env python3
"""Maak een compacte index van alle gesprekken uit een data-export, voor één kalenderjaar.

Gebruik:
    python3 indexeer_export.py <export.zip | conversations.json | map> --jaar 2026 [--uit chat-index-2026.md]

De index bevat per maand: datum, titel, aantal berichten en het begin van de eerste vraag.
Daarmee kun je de inventarisatie doen zonder elk gesprek te openen. Het script leest alleen;
er gaat niets naar buiten.

Het exportformaat kan per aanbieder en per moment verschillen. Het script is daarom
ruimhartig in wat het accepteert en meldt wat het niet herkent. Werkt het niet, bekijk dan
de structuur van het JSON-bestand en pas de veldnamen in VELDEN aan.
"""
import argparse
import io
import json
import os
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import datetime

VELDEN = {
    "titel": ["name", "title", "summary"],
    "gemaakt": ["created_at", "create_time", "createdAt"],
    "bijgewerkt": ["updated_at", "update_time", "updatedAt"],
    "berichten": ["chat_messages", "messages"],
    "afzender": ["sender", "role", "author"],
    "tekst": ["text", "content"],
    "project": ["project", "project_name", "project_uuid"],
}
MENS = {"human", "user"}
MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"]


def eerste(d, sleutels, standaard=None):
    for s in sleutels:
        if isinstance(d, dict) and d.get(s) not in (None, "", []):
            return d[s]
    return standaard


def datum(waarde):
    if waarde is None:
        return None
    if isinstance(waarde, (int, float)):
        try:
            return datetime.fromtimestamp(waarde)
        except (OverflowError, OSError, ValueError):
            return None
    try:
        return datetime.fromisoformat(str(waarde).replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


def als_tekst(waarde):
    if isinstance(waarde, str):
        return waarde
    if isinstance(waarde, list):
        return " ".join(als_tekst(x) for x in waarde)
    if isinstance(waarde, dict):
        if isinstance(waarde.get("name"), str) and "text" not in waarde and "content" not in waarde:
            return waarde["name"]
        return als_tekst(waarde.get("text") or waarde.get("content") or waarde.get("parts") or "")
    return ""


def laad(pad):
    """Geef de lijst met gesprekken terug uit een zip, een json-bestand of een map."""
    if os.path.isdir(pad):
        for wortel, _, bestanden in os.walk(pad):
            for b in bestanden:
                if b.lower() == "conversations.json":
                    return laad(os.path.join(wortel, b))
        sys.exit(f"Geen conversations.json gevonden in {pad}")
    if zipfile.is_zipfile(pad):
        with zipfile.ZipFile(pad) as z:
            kandidaten = [n for n in z.namelist() if n.lower().endswith("conversations.json")]
            if not kandidaten:
                sys.exit("Geen conversations.json in de zip. Inhoud: " + ", ".join(z.namelist()[:20]))
            with z.open(kandidaten[0]) as f:
                data = json.load(io.TextIOWrapper(f, encoding="utf-8"))
    else:
        with open(pad, encoding="utf-8") as f:
            data = json.load(f)
    if isinstance(data, dict):
        data = eerste(data, ["conversations", "items", "data"], [])
    if not isinstance(data, list):
        sys.exit("Onverwachte structuur: verwacht een lijst met gesprekken.")
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pad")
    ap.add_argument("--jaar", type=int, default=datetime.now().year)
    ap.add_argument("--uit")
    ap.add_argument("--fragment", type=int, default=160, help="aantal tekens van de eerste vraag")
    a = ap.parse_args()

    gesprekken = laad(a.pad)
    per_maand = defaultdict(list)
    zonder_datum = 0
    for g in gesprekken:
        if not isinstance(g, dict):
            continue
        berichten = eerste(g, VELDEN["berichten"], []) or []
        d = datum(eerste(g, VELDEN["gemaakt"]))
        if d is None and berichten and isinstance(berichten[0], dict):
            d = datum(eerste(berichten[0], VELDEN["gemaakt"]))
        if d is None:
            zonder_datum += 1
            continue
        laatste = datum(eerste(g, VELDEN["bijgewerkt"])) or d
        if d.year != a.jaar and laatste.year != a.jaar:
            continue
        vraag = ""
        for b in berichten:
            if isinstance(b, dict) and str(als_tekst(eerste(b, VELDEN["afzender"], ""))).lower() in MENS:
                vraag = " ".join(als_tekst(eerste(b, VELDEN["tekst"], "")).split())
                if vraag:
                    break
        maand = d.month if d.year == a.jaar else laatste.month
        per_maand[maand].append({
            "dag": d.strftime("%Y-%m-%d"),
            "tot": laatste.strftime("%Y-%m-%d") if laatste.date() != d.date() else "",
            "titel": " ".join(str(eerste(g, VELDEN["titel"], "(zonder titel)")).split()),
            "n": len(berichten),
            "vraag": vraag[: a.fragment] + ("..." if len(vraag) > a.fragment else ""),
            "project": als_tekst(eerste(g, VELDEN["project"], "")),
        })

    totaal = sum(len(v) for v in per_maand.values())
    regels = [f"# Gespreksindex {a.jaar}", "", f"{totaal} gesprekken in {a.jaar} (van {len(gesprekken)} in de export)."]
    if zonder_datum:
        regels.append(f"{zonder_datum} gesprekken zonder herkenbare datum zijn overgeslagen.")
    regels += ["", "| Maand | Gesprekken |", "|---|---|"]
    regels += [f"| {MAANDEN[m - 1]} | {len(per_maand[m])} |" for m in range(1, 13)]
    for m in range(1, 13):
        if not per_maand[m]:
            continue
        regels += ["", f"## {MAANDEN[m - 1].capitalize()} ({len(per_maand[m])})", ""]
        for r in sorted(per_maand[m], key=lambda x: x["dag"]):
            extra = f" t/m {r['tot']}" if r["tot"] else ""
            proj = f" [project: {r['project']}]" if r["project"] else ""
            regels.append(f"- {r['dag']}{extra} | {r['titel']}{proj} | {r['n']} berichten | {r['vraag']}")
    uit = a.uit or f"chat-index-{a.jaar}.md"
    with open(uit, "w", encoding="utf-8") as f:
        f.write("\n".join(regels) + "\n")
    drukste = Counter({m: len(v) for m, v in per_maand.items()}).most_common(1)
    print(f"{totaal} gesprekken in {a.jaar} geschreven naar {uit}." + (f" Drukste maand: {MAANDEN[drukste[0][0] - 1]} ({drukste[0][1]})." if drukste else ""))
    if totaal == 0:
        print("Niets gevonden. Controleer het jaar en de veldnamen in VELDEN.")


if __name__ == "__main__":
    main()
