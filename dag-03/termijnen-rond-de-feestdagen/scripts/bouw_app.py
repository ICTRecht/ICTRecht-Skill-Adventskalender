#!/usr/bin/env python3
"""Bouwt de interactieve termijn-app (één HTML-bestand, ICTRecht-huisstijl).

Werkwijze:
  1. Reken elke termijn uit met termijn.py en bewaar de JSON:
       python scripts/termijn.py --regime atw --start 2026-11-13 --aantal 6 --eenheid weken \
           --titel "Bezwaar tegen besluit UWV" --json > bezwaar.json
  2. Schrijf de kersttekst in een klein JSON-bestand (zie SKILL.md):
       {"badge": "Kerst 2026", "titel": "Bezwaar onder de *kerstboom*", "intro": "...",
        "knipoog": "...", "bestand": "deadline-bezwaar-uwv"}
  3. Bouw de app:
       python scripts/bouw_app.py --termijn bezwaar.json --tekst tekst.json --uit termijn-bezwaar.html

Meer termijnen tegelijk (bijvoorbeeld een cyberincident): geef --termijn meerdere keren.
Alle datums, stappen, de kalender en het agenda-item komen uit de berekening; de tekst
alleen uit --tekst.
"""
import argparse
import calendar
import json
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import quote, urlencode

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
from feestdagen import Kalender  # noqa: E402
from termijn import DAGNAMEN, MAANDEN, fmt, ics_document, ics_events, slug  # noqa: E402

TEMPLATE = HIER.parent / "assets" / "termijn-app.html"
REGIMES = {"atw": "Algemene termijnenwet", "eu": "Verordening 1182/71 (EU)", "contract": "Contract"}
EENHEDEN = {"uren": "uur", "dagen": "dagen", "werkdagen": "werkdagen", "weken": "weken",
            "maanden": "maanden", "jaren": "jaar"}
ENKELVOUD = {"dagen": "dag", "werkdagen": "werkdag", "weken": "week", "maanden": "maand"}


def datum_delen(iso: str) -> dict:
    d = date.fromisoformat(iso[:10])
    tijd = iso[11:16] if "T" in iso else ""
    return {"iso": iso, "dag": DAGNAMEN[d.weekday()], "kort": f"{d.day} {MAANDEN[d.month - 1][:3]}",
            "jaar": d.year, "tijd": tijd, "tekst": fmt(d) + (f" om {tijd}" if tijd else "")}


def omschrijving(res: dict) -> str:
    n, e = res["aantal"], res["eenheid"]
    eenheid = ENKELVOUD.get(e, EENHEDEN[e]) if n == 1 else EENHEDEN[e]
    start = fmt(date.fromisoformat(res["start"]))
    if res.get("tijd"):
        start += f" om {res['tijd']}"
    return f"{n} {eenheid} {'na' if res['richting'] == 'na' else 'vóór'} {start}"


def agenda_links(res: dict) -> dict:
    """Links om de deadline toe te voegen in Google Agenda en Outlook (werken ook waar downloads
    geblokkeerd zijn, zoals in een artifact)."""
    from zoneinfo import ZoneInfo
    titel = "Deadline: " + (res.get("titel") or "Termijn")
    details = "\n".join(res["stappen"])
    v = res["veilige_datum"]
    if "T" in v:
        eind = datetime.fromisoformat(v).replace(tzinfo=ZoneInfo("Europe/Amsterdam")).astimezone(ZoneInfo("UTC"))
        begin = eind - timedelta(hours=1)
        google_dates = f"{begin:%Y%m%dT%H%M%SZ}/{eind:%Y%m%dT%H%M%SZ}"
        outlook = {"startdt": f"{begin:%Y-%m-%dT%H:%M:%SZ}", "enddt": f"{eind:%Y-%m-%dT%H:%M:%SZ}"}
    else:
        d = date.fromisoformat(v)
        google_dates = f"{d:%Y%m%d}/{d + timedelta(days=1):%Y%m%d}"
        outlook = {"startdt": d.isoformat(), "enddt": (d + timedelta(days=1)).isoformat(), "allday": "true"}
    return {
        "google": "https://calendar.google.com/calendar/render?" + urlencode({
            "action": "TEMPLATE", "text": titel, "dates": google_dates, "details": details}, quote_via=quote),
        "outlook": "https://outlook.office.com/calendar/0/deeplink/compose?" + urlencode({
            "path": "/calendar/action/compose", "rru": "addevent", "subject": titel, "body": details,
            **outlook}, quote_via=quote),
    }


def kalender(resultaten: list) -> dict:
    kal = Kalender()
    dagen = {}  # iso -> {"c": [...], "i": [...]}

    def zet(d: date, cls: str, regel: str = None):
        x = dagen.setdefault(d.isoformat(), {"c": [], "i": []})
        if cls not in x["c"]:
            x["c"].append(cls)
        if regel and regel not in x["i"]:
            x["i"].append(regel)

    meerdere = len(resultaten) > 1
    lo_alles, hi_alles, eerste_deadline = None, None, None
    for res in resultaten:
        naam = res.get("titel") or "de termijn"
        bij = f" ({naam})" if meerdere else ""
        start = date.fromisoformat(res["start"])
        dl = date.fromisoformat(res["deadline"][:10])
        veilig = date.fromisoformat(res["veilige_datum"][:10])
        lo, hi = min(start, dl, veilig), max(start, dl, veilig)
        lo_alles = lo if lo_alles is None else min(lo_alles, lo)
        hi_alles = hi if hi_alles is None else max(hi_alles, hi)
        eerste_deadline = dl if eerste_deadline is None else min(eerste_deadline, dl)
        d = lo + timedelta(days=1)
        while d < hi:
            zet(d, "loopt")
            d += timedelta(days=1)
        if res["richting"] == "na":
            zet(start, "start", f"Startmoment{bij}. De termijn loopt vanaf de dag erna.")
        else:
            zet(start, "start", f"Het moment waarvan is teruggerekend{bij}.")
        kaal = res.get("kale_einddatum")
        if kaal and kaal[:10] != res["deadline"][:10]:
            zet(date.fromisoformat(kaal), "kaal", f"Hier zou de termijn eindigen zonder verlenging{bij}.")
        tijd = f" om {res['deadline'][11:16]}" if "T" in res["deadline"] else ""
        zet(dl, "deadline", f"Deadline{bij}{tijd}.")
        if veilig != dl:
            zet(veilig, "veilig", f"Praktisch veilige datum{bij}.")
        if res.get("herinnering"):
            zet(date.fromisoformat(res["herinnering"]), "herinnering", f"Herinnering in je agenda{bij}.")

    maanden = []
    y, m = lo_alles.year, lo_alles.month
    while (y, m) <= (hi_alles.year, hi_alles.month):
        maanden.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    if len(maanden) > 14:
        maanden = maanden[:1] + maanden[-13:]

    uit = []
    for (yy, mm) in maanden:
        weken = []
        for week in calendar.Calendar(firstweekday=0).monthdatescalendar(yy, mm):
            rij = []
            for d in week:
                if d.month != mm:
                    rij.append(None)
                    continue
                x = dagen.get(d.isoformat(), {"c": [], "i": []})
                c, i = list(x["c"]), list(x["i"])
                naam = kal.feestdag(d)
                if naam:
                    c.append("feest")
                    i.append(f"{naam}: telt niet als werkdag.")
                elif d.weekday() >= 5:
                    c.append("weekend")
                    i.append("Weekend.")
                elif d.month == 12 and d.day in (24, 31):
                    c.append("let")
                    i.append(("Kerstavond" if d.day == 24 else "Oudejaarsdag")
                             + " is géén feestdag: deze dag telt gewoon mee.")
                rij.append({"d": d.day, "w": fmt(d), "c": c, "i": i})
            weken.append(rij)
        uit.append({"naam": f"{MAANDEN[mm - 1]} {yy}", "weken": weken})
    start_maand = next((k for k, (yy, mm) in enumerate(maanden)
                        if (yy, mm) == (eerste_deadline.year, eerste_deadline.month)), 0)
    return {"maanden": uit, "start": start_maand, "selectie": eerste_deadline.isoformat()}


def main():
    p = argparse.ArgumentParser(description="Bouwt de interactieve termijn-app")
    p.add_argument("--termijn", action="append", required=True,
                   help="JSON-uitvoer van termijn.py --json (meerdere keren mogelijk)")
    p.add_argument("--tekst", help="JSON met badge, titel, intro, knipoog, outro_titel, bestand")
    p.add_argument("--uit", required=True, help="Pad voor het HTML-bestand")
    p.add_argument("--herinnering", type=int, default=2, help="Herinnering N werkdagen vooraf (0 = geen)")
    p.add_argument("--geen-ics", action="store_true", help="Geen los .ics-bestand naast de app schrijven")
    a = p.parse_args()

    resultaten = [json.loads(Path(t).read_text(encoding="utf-8")) for t in a.termijn]
    tekst = json.loads(Path(a.tekst).read_text(encoding="utf-8")) if a.tekst else {}

    events = []
    for res in resultaten:
        events += ics_events(res, a.herinnering)  # zet ook res["herinnering"]
    resultaten.sort(key=lambda r: r["veilige_datum"])

    termijnen = []
    for res in resultaten:
        t = {"titel": res.get("titel") or "Jouw termijn", "regime": REGIMES[res["regime"]],
             "omschrijving": omschrijving(res), "deadline": datum_delen(res["deadline"]),
             "stappen": res["stappen"], "waarschuwingen": res["waarschuwingen"], "links": agenda_links(res)}
        if res["veilige_datum"] != res["deadline"]:
            t["veilig"] = datum_delen(res["veilige_datum"])
        termijnen.append(t)

    bestand = slug(tekst.get("bestand") or "deadline-" + (resultaten[0].get("titel") or "termijn")) + ".ics"
    ics = ics_document(events)
    data = {
        "tekst": tekst,
        "termijnen": termijnen,
        "kalender": kalender(resultaten),
        "ics": ics,
        "bestand": bestand,
    }

    html = TEMPLATE.read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    html, n = re.subn(r'(<script id="termijn-data" type="application/json">)(.*?)(</script>)',
                      lambda m: m.group(1) + "\n" + blob + "\n" + m.group(3), html, count=1, flags=re.S)
    if n != 1:
        sys.exit("Template mist het blok <script id=\"termijn-data\">.")
    Path(a.uit).write_text(html, encoding="utf-8")
    # Het agenda-item ook los: in een artifact zijn downloads vanuit de pagina vaak geblokkeerd.
    ics_pad = Path(a.uit).with_name(bestand)
    if not a.geen_ics:
        ics_pad.write_text(ics, encoding="utf-8")
    print(f"Klaar: {a.uit}" + ("" if a.geen_ics else f"\nAgenda-item: {ics_pad}"))


if __name__ == "__main__":
    main()
