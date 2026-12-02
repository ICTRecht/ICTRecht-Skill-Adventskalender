#!/usr/bin/env python3
"""Termijncalculator: Algemene termijnenwet, Verordening 1182/71 en contracten.

Voorbeelden:
  python termijn.py --regime atw --start 2026-11-13 --aantal 6 --eenheid weken \
      --titel "Bezwaar tegen besluit gemeente"
  python termijn.py --regime eu --start 2026-12-24 --tijd 16:30 --aantal 72 --eenheid uren
  python termijn.py --regime contract --start 2026-12-31 --aantal 1 --eenheid maanden \
      --richting voor --titel "Opzegging SaaS-overeenkomst"

Uitvoer: leesbaar Nederlands rapport (standaard) of JSON (--json).
Extra: --ics BESTAND (agenda-item) en --kalender BESTAND (HTML-maandkalender).
"""
import argparse
import calendar
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from feestdagen import KB_BEKEND_TOT, Kalender  # noqa: E402

DAGNAMEN = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli",
           "augustus", "september", "oktober", "november", "december"]


def fmt(d: date) -> str:
    return f"{DAGNAMEN[d.weekday()]} {d.day} {MAANDEN[d.month - 1]} {d.year}"


def fmt_dt(dt: datetime) -> str:
    return f"{fmt(dt.date())} om {dt:%H:%M}"


def plus_maanden(d: date, n: int) -> date:
    """Zelfde datum n maanden later/eerder; bestaat die niet, dan de laatste dag van de maand."""
    m = d.month - 1 + n
    jaar, maand = d.year + m // 12, m % 12 + 1
    dag = min(d.day, calendar.monthrange(jaar, maand)[1])
    return date(jaar, maand, dag)


def kale_einddatum(start: date, aantal: int, eenheid: str, teken: int, kal: Kalender) -> date:
    if eenheid == "dagen":
        return start + timedelta(days=teken * aantal)
    if eenheid == "weken":
        return start + timedelta(days=teken * 7 * aantal)
    if eenheid == "maanden":
        return plus_maanden(start, teken * aantal)
    if eenheid == "jaren":
        return plus_maanden(start, teken * 12 * aantal)
    if eenheid == "werkdagen":
        d, geteld = start, 0
        while geteld < aantal:
            d += timedelta(days=teken)
            if kal.is_werkdag(d):
                geteld += 1
        return d
    raise ValueError(eenheid)


def werkdagen_tussen(a: date, b: date, kal: Kalender, incl_b: bool) -> int:
    """Werkdagen na a tot (en met, als incl_b) b. a < b."""
    n, d = 0, a + timedelta(days=1)
    while d < b or (incl_b and d == b):
        if kal.is_werkdag(d):
            n += 1
        d += timedelta(days=1)
    return n


def termijn_in_dagen(start: date, eind: date) -> int:
    return abs((eind - start).days)


def atw_uitgezonderd(aantal: int, eenheid: str, start: date, eind: date):
    """Art. 4 sub a Atw: uren, > 90 dagen, > 12 weken, > 3 maanden, of 1 of meer jaren."""
    if eenheid == "uren":
        return "de termijn is in uren uitgedrukt (art. 4 sub a Atw)"
    if eenheid == "dagen" and aantal > 90:
        return "de termijn is langer dan 90 dagen (art. 4 sub a Atw)"
    if eenheid == "weken" and aantal > 12:
        return "de termijn is langer dan twaalf weken (art. 4 sub a Atw)"
    if eenheid == "maanden" and aantal > 3:
        return "de termijn is langer dan drie maanden (art. 4 sub a Atw)"
    if eenheid == "jaren" and aantal >= 1:
        return "de termijn is in een of meer jaren uitgedrukt (art. 4 sub a Atw)"
    return None


def pas_verlenging_toe(start, kaal, richting, kal, regels, stappen, min_dagen):
    """Generieke verlenging.

    regels: dict met
      'einde_niet_op_vrije_dag': (bool, artikelnaam)  -- alleen bij 'na'
      'twee_werkdagen': (bool, artikelnaam)
    min_dagen: minimale termijnduur (in dagen) waarvoor de twee-werkdagenregel geldt.
    """
    teken = 1 if richting == "na" else -1
    eind = kaal
    duur = termijn_in_dagen(start, kaal)
    for _ in range(60):
        gewijzigd = False
        tw_aan, tw_art = regels["twee_werkdagen"]
        if tw_aan and duur >= min_dagen:
            if richting == "na":
                n = werkdagen_tussen(start, eind, kal, incl_b=True)
            else:  # terugrekening: dagen strikt tussen deadline en moment (voorzichtig)
                n = werkdagen_tussen(eind, start, kal, incl_b=False)
            if n < 2:
                nieuw = eind + timedelta(days=teken)
                stappen.append(f"{tw_art}: in de termijn liggen maar {n} werkdag(en); "
                               f"termijn verlengd naar {fmt(nieuw)}.")
                eind, gewijzigd = nieuw, True
        ev_aan, ev_art = regels["einde_niet_op_vrije_dag"]
        if ev_aan and richting == "na" and not kal.is_werkdag(eind):
            oud = eind
            while not kal.is_werkdag(eind):
                eind += timedelta(days=1)
            stappen.append(f"{ev_art}: de termijn eindigt op {fmt(oud)} ({kal.omschrijving(oud)}); "
                           f"verlengd tot en met {fmt(eind)}.")
            gewijzigd = True
        if not gewijzigd:
            break
    return eind


def december_signalen(start: date, eind: date, kal: Kalender, eenheid: str):
    """Feitelijke signalen voor de kerstperiode; de skill maakt er een knipoog van."""
    s = []
    lo, hi = min(start, eind), max(start, eind)
    d = lo
    gezien = set()
    while d <= hi:
        if d != start and d.month == 12 and d.day in (24, 31) and kal.feestdag(d) is None \
                and d.weekday() < 5:
            key = f"{d.day}dec"
            if key not in gezien:
                gezien.add(key)
                naam = "Kerstavond" if d.day == 24 else "Oudejaarsdag"
                s.append(f"{naam} ({fmt(d)}) is géén officiële feestdag: die dag telt "
                         f"gewoon mee als werkdag.")
        d += timedelta(days=1)
    # Termijn raakt de kerstvakantieperiode (praktisch signaal, geen juridisch)
    kerstperiode = any(
        (x.month == 12 and x.day >= 20) or (x.month == 1 and x.day <= 6)
        for x in (lo + timedelta(days=i) for i in range((hi - lo).days + 1))
    )
    if kerstperiode:
        vrij = sum(1 for i in range((hi - lo).days + 1)
                   if not kal.is_werkdag(lo + timedelta(days=i)))
        s.append(f"De termijn loopt door de kerstperiode: {vrij} van de {(hi - lo).days + 1} "
                 f"kalenderdagen zijn weekend of feestdag. Vakantie verlengt niets.")
    if eind.month == 12 and eind.day == 24:
        s.append("De deadline valt op kerstavond. Reken niet op een snelle reactie van de wederpartij.")
    if eind.month == 12 and eind.day == 31:
        s.append("De deadline valt op oudejaarsdag. Verstuur ruim voor de oliebollen.")
    for jaar in {lo.year, hi.year}:
        if jaar > KB_BEKEND_TOT:
            s.append(f"Voor {jaar} zijn nog geen bij KB gelijkgestelde dagen (brugdagen) bekend; "
                     f"controleer de Staatscourant.")
    return s


def veilig_bij_terugrekenen(eind: date, richting: str, kal: Kalender, stappen) -> date:
    """Bij terugrekenen schuift niets op; valt de datum op een vrije dag, dan is de
    laatste werkdag ervóór de praktisch veilige datum."""
    if richting != "voor" or kal.is_werkdag(eind):
        return eind
    v = eind
    while not kal.is_werkdag(v):
        v -= timedelta(days=1)
    stappen.append(f"De uiterste datum valt op een {kal.omschrijving(eind)} en schuift niet op. "
                   f"Praktisch veilig: uiterlijk {fmt(v)} versturen.")
    return v


def dora_weekendregel(einddag: date, a, stappen, kal: Kalender):
    """Art. 5 lid 4-6 Gedelegeerde Verordening (EU) 2025/301 (DORA-incidentrapportage).

    Valt de termijn op een weekend of feestdag, dan mag tot 12:00 uur op de eerstvolgende
    werkdag worden gemeld. Niet voor de initiële melding en het tussentijdse rapport van
    kredietinstellingen, CTP's, handelsplatformen en NIS2-essentiële/belangrijke entiteiten.
    Geeft de nieuwe deadline (datetime) terug, of None.
    """
    if kal.is_werkdag(einddag):
        stappen.append("DORA-weekendregel niet nodig: de termijn eindigt op een werkdag.")
        return None
    if a.dora == "uitgezonderd":
        stappen.append(f"De termijn eindigt op {fmt(einddag)} ({kal.omschrijving(einddag)}). De "
                       f"DORA-weekendregel geldt niet voor deze entiteit/dit rapport (art. 5 lid 5 "
                       f"Gedelegeerde Verordening 2025/301): geen verlenging.")
        return None
    d = einddag
    while not kal.is_werkdag(d):
        d += timedelta(days=1)
    stappen.append(f"De termijn eindigt op {fmt(einddag)} ({kal.omschrijving(einddag)}). DORA-"
                   f"weekendregel (art. 5 lid 4 Gedelegeerde Verordening 2025/301): melden mag tot "
                   f"12:00 uur op de eerstvolgende werkdag.")
    return datetime(d.year, d.month, d.day, 12, 0)


def bereken(a):
    kal_atw = Kalender(met_kb=True)
    kal_eu = Kalender(met_kb=False)  # zie references: brugdagen niet meetellen = veilige kant
    richting = a.richting
    teken = 1 if richting == "na" else -1
    start = date.fromisoformat(a.start)
    res = {
        "regime": a.regime, "start": a.start, "tijd": a.tijd, "aantal": a.aantal, "eenheid": a.eenheid,
        "richting": richting, "titel": a.titel, "stappen": [], "waarschuwingen": [],
    }
    stappen = res["stappen"]

    # ---- uren ----
    if a.eenheid == "uren":
        tijd = a.tijd or "00:00"
        st = datetime.fromisoformat(f"{a.start}T{tijd}")
        eind_dt = st + timedelta(hours=teken * a.aantal)
        stappen.append(f"Start: {fmt_dt(st)}. {a.aantal} uur {'later' if teken > 0 else 'eerder'}: "
                       f"{fmt_dt(eind_dt)}.")
        if a.regime == "atw":
            stappen.append("De Atw geldt niet voor termijnen in uren (art. 4 sub a Atw): geen verlenging.")
        elif a.regime == "eu":
            stappen.append("Verordening 1182/71 verlengt termijnen in uren niet (art. 3 lid 4 geldt "
                           "alleen voor termijnen die niet in uren zijn uitgedrukt).")
            if st.minute or st.second:
                formeel = (st.replace(minute=0, second=0) + timedelta(hours=1)
                           + timedelta(hours=teken * a.aantal)) if teken > 0 else eind_dt
                stappen.append(f"Formeel telt het uur van de gebeurtenis niet mee (art. 3 lid 1), "
                               f"zodat de termijn pas om {formeel:%H:%M} afloopt. Houd voor de "
                               f"zekerheid {eind_dt:%H:%M} aan.")
        else:
            stappen.append("Contractuele termijn in uren: geen verlenging, tenzij het contract dat regelt.")
        if not a.tijd:
            res["waarschuwingen"].append("Geen tijdstip opgegeven; gerekend vanaf 00:00. Vraag het "
                                         "precieze tijdstip na.")
        dora_verschoven = False
        if a.regime == "eu" and a.dora != "nee":
            nieuw = dora_weekendregel(eind_dt.date(), a, stappen, kal_eu)
            if nieuw:
                stappen.append(f"Oorspronkelijk {fmt_dt(eind_dt)}; nu uiterlijk {fmt_dt(nieuw)}.")
                eind_dt, dora_verschoven = nieuw, True
        res["deadline"] = eind_dt.isoformat(timespec="minutes")
        res["deadline_tekst"] = fmt_dt(eind_dt)
        res["veilige_datum"] = res["deadline"]
        res["waarschuwingen"] += december_signalen(start, eind_dt.date(), kal_atw, a.eenheid)
        if not dora_verschoven and (eind_dt.date().weekday() >= 5 or kal_atw.feestdag(eind_dt.date())):
            res["waarschuwingen"].append(
                f"De deadline valt op een {kal_atw.omschrijving(eind_dt.date())}. Er is geen "
                f"verlenging: regel nu wie dan dienst heeft.")
        return res

    kaal = kale_einddatum(start, a.aantal, a.eenheid, teken, kal_atw)
    res["kale_einddatum"] = kaal.isoformat()
    woord = {"dagen": "dag(en)", "weken": "week/weken", "maanden": "maand(en)",
             "jaren": "jaar", "werkdagen": "werkdag(en)"}[a.eenheid]
    if richting == "na":
        stappen.append(f"Startmoment: {fmt(start)}. De termijn begint de dag erna te lopen.")
        stappen.append(f"{a.aantal} {woord} later: {fmt(kaal)} ({kal_atw.omschrijving(kaal)}).")
    else:
        stappen.append(f"Terugrekenen vanaf {fmt(start)}.")
        stappen.append(f"{a.aantal} {woord} eerder: {fmt(kaal)} ({kal_atw.omschrijving(kaal)}).")
        if a.eenheid in ("dagen", "weken"):
            res["waarschuwingen"].append(
                "Check de formulering: 'uiterlijk op de N-de dag vóór' = deze datum; "
                "'ten minste N volle dagen ertussen' = één dag eerder.")
        else:
            res["waarschuwingen"].append(
                "Check het eindmoment waarvan je terugrekent: eindigt de periode 'op 31 december' "
                "of 'per 1 januari'? Dat scheelt hier een dag (bij maanden soms meer).")

    if a.eenheid == "werkdagen":
        stappen.append("Termijn in werkdagen: weekenden en feestdagen tellen al niet mee, "
                       "dus geen verdere verlenging.")
        if a.regime == "contract":
            res["waarschuwingen"].append(
                "Gerekend met de feestdagen van de Atw. Kijk of het contract 'werkdag' anders "
                "definieert (bijv. collectieve sluiting tussen kerst en oud en nieuw).")
        eind = kaal
        res.update(deadline=eind.isoformat(), deadline_tekst=fmt(eind), veilige_datum=eind.isoformat())
        res["waarschuwingen"] += december_signalen(start, eind, kal_atw, a.eenheid)
        return res

    if a.regime == "atw":
        reden = atw_uitgezonderd(a.aantal, a.eenheid, start, kaal)
        if reden:
            stappen.append(f"Geen verlenging: {reden}.")
            eind = kaal
        else:
            if richting == "voor":
                stappen.append("Terugrekentermijn: art. 1 Atw (verschuiven naar volgende werkdag) "
                               "geldt niet (art. 1 lid 2 Atw). Art. 2 Atw geldt wel.")
            eind = pas_verlenging_toe(
                start, kaal, richting, kal_atw,
                {"einde_niet_op_vrije_dag": (True, "Art. 1 lid 1 Atw"),
                 "twee_werkdagen": (True, "Art. 2 Atw")},
                stappen, min_dagen=3)
        if eind == kaal and not reden:
            stappen.append("De Atw leidt hier niet tot verlenging.")
        res.update(deadline=eind.isoformat(), deadline_tekst=fmt(eind),
                   veilige_datum=veilig_bij_terugrekenen(eind, richting, kal_atw, stappen).isoformat())
        kal = kal_atw

    elif a.regime == "eu" and a.dora != "nee" and richting == "na":
        nieuw = dora_weekendregel(kaal, a, stappen, kal_eu)
        if nieuw:
            res.update(deadline=nieuw.isoformat(timespec="minutes"), deadline_tekst=fmt_dt(nieuw),
                       veilige_datum=nieuw.isoformat(timespec="minutes"))
        else:
            if not kal_eu.is_werkdag(kaal):
                res["waarschuwingen"].append(
                    "Geen DORA-weekendregel, en of art. 3 lid 4 Verordening 1182/71 naast de RTS "
                    "verlenging geeft is onzeker: houd de kale einddatum aan.")
            res.update(deadline=kaal.isoformat(), deadline_tekst=fmt(kaal), veilige_datum=kaal.isoformat())
        kal = kal_eu

    elif a.regime == "eu":
        if richting == "voor":
            stappen.append("Terugrekentermijn: art. 3 lid 4 Verordening 1182/71 geldt niet. "
                           "Art. 3 lid 5 (twee werkdagen) wel.")
        eind = pas_verlenging_toe(
            start, kaal, richting, kal_eu,
            {"einde_niet_op_vrije_dag": (True, "Art. 3 lid 4 Verordening 1182/71"),
             "twee_werkdagen": (True, "Art. 3 lid 5 Verordening 1182/71")},
            stappen, min_dagen=2)
        if eind == kaal:
            stappen.append("Verordening 1182/71 leidt hier niet tot verlenging.")
        # brugdag-check
        d = min(start, eind)
        while d <= max(start, eind):
            if kal_atw.feestdag(d) and not kal_eu.feestdag(d):
                res["waarschuwingen"].append(
                    f"{fmt(d)} is in Nederland een bij KB gelijkgestelde dag. Of die onder "
                    f"Verordening 1182/71 meetelt is niet zeker; hier is hij als werkdag behandeld "
                    f"(veilige kant).")
            d += timedelta(days=1)
        res.update(deadline=eind.isoformat(), deadline_tekst=fmt(eind),
                   veilige_datum=veilig_bij_terugrekenen(eind, richting, kal_eu, stappen).isoformat())
        kal = kal_eu

    else:  # contract
        kal = kal_atw
        if a.atw_contract == "ja":
            stappen.append("Het contract verklaart de Atw van toepassing: Atw-regels toegepast.")
            reden = atw_uitgezonderd(a.aantal, a.eenheid, start, kaal)
            if reden:
                stappen.append(f"Geen verlenging: {reden}.")
                eind = kaal
            else:
                eind = pas_verlenging_toe(
                    start, kaal, richting, kal_atw,
                    {"einde_niet_op_vrije_dag": (True, "Art. 1 lid 1 Atw (contractueel)"),
                     "twee_werkdagen": (True, "Art. 2 Atw (contractueel)")},
                    stappen, min_dagen=3)
            res.update(deadline=eind.isoformat(), deadline_tekst=fmt(eind),
                       veilige_datum=eind.isoformat())
        else:
            stappen.append("De Atw geldt alleen voor termijnen in een wet of AMvB (art. 1 en 5 Atw), "
                           "niet automatisch voor contractuele termijnen. Uitgangspunt is dus de "
                           "kale einddatum.")
            eind = kaal
            # Ter info: wat als de Atw wél (analoog) zou gelden?
            info = []
            if richting == "na" and not atw_uitgezonderd(a.aantal, a.eenheid, start, kaal):
                alt = pas_verlenging_toe(
                    start, kaal, richting, kal_atw,
                    {"einde_niet_op_vrije_dag": (True, "Atw"), "twee_werkdagen": (True, "Atw")},
                    info, min_dagen=3)
                if alt != kaal:
                    res["als_atw_wel_geldt"] = alt.isoformat()
                    stappen.append(f"Ter info: als de Atw wél zou gelden, schuift de termijn naar "
                                   f"{fmt(alt)}. Reken daar niet op zonder afspraak.")
            veilig = kaal
            if richting == "na":
                while not kal_atw.is_werkdag(veilig):
                    veilig -= timedelta(days=1)
                if veilig != kaal:
                    stappen.append(f"Praktisch veilige datum: {fmt(veilig)}, de laatste werkdag op of "
                                   f"vóór de einddatum (banken en postkamers zijn op "
                                   f"{kal_atw.omschrijving(kaal)} dicht).")
            else:
                while not kal_atw.is_werkdag(veilig):
                    veilig -= timedelta(days=1)
                if veilig != kaal:
                    stappen.append(f"De einddatum valt op een {kal_atw.omschrijving(kaal)}. "
                                   f"Praktisch veilig: uiterlijk {fmt(veilig)} versturen en laten "
                                   f"bevestigen.")
            res.update(deadline=eind.isoformat(), deadline_tekst=fmt(eind),
                       veilige_datum=veilig.isoformat())
            if a.atw_contract == "onbekend":
                res["waarschuwingen"].append(
                    "Niet bekend of het contract de Atw van toepassing verklaart. Zoek naar een "
                    "bepaling als 'Op de in deze overeenkomst genoemde termijnen is de Algemene "
                    "termijnenwet van toepassing'.")

    res["waarschuwingen"] += december_signalen(start, date.fromisoformat(res["deadline"][:10]), kal, a.eenheid)
    vandaag = date.today()
    v = date.fromisoformat(res["veilige_datum"][:10])
    if v < vandaag:
        res["waarschuwingen"].insert(0, f"LET OP: deze datum ligt al in het verleden (vandaag is {fmt(vandaag)}).")
    elif (v - vandaag).days <= 3:
        res["waarschuwingen"].insert(0, f"LET OP: nog maar {(v - vandaag).days} dag(en) tot de deadline.")
    return res


# ---------------------------------------------------------------- ICS
def ics_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def vouw(regel: str) -> str:
    """RFC 5545: regels langer dan 75 octets vouwen."""
    b = regel.encode("utf-8")
    if len(b) <= 75:
        return regel
    delen, huidig = [], b""
    for ch in regel:
        c = ch.encode("utf-8")
        if len(huidig) + len(c) > (75 if not delen else 74):
            delen.append(huidig.decode("utf-8"))
            huidig = b""
        huidig += c
    delen.append(huidig.decode("utf-8"))
    return "\r\n ".join(delen)


def slug(s: str) -> str:
    """Bestands- en UID-vriendelijke versie van een titel."""
    import re
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40] or "termijn"


def ics_events(res, herinnering_werkdagen: int) -> list:
    """VEVENT-regels voor één berekende termijn (deadline plus eventuele herinnering)."""
    from zoneinfo import ZoneInfo
    titel = res.get("titel") or "Termijn"
    sl = slug(titel)
    stamp = datetime.now(ZoneInfo("UTC")).strftime("%Y%m%dT%H%M%SZ")
    uitleg = "\n".join(res["stappen"] + res["waarschuwingen"])
    regels = []
    kal = Kalender()
    dl = res["veilige_datum"]
    if "T" in dl:
        dt = datetime.fromisoformat(dl).replace(tzinfo=ZoneInfo("Europe/Amsterdam"))
        utc = dt.astimezone(ZoneInfo("UTC"))
        regels += ["BEGIN:VEVENT", f"UID:deadline-{utc:%Y%m%dT%H%M%S}-{sl}@ictrecht", f"DTSTAMP:{stamp}",
                   f"DTSTART:{(utc - timedelta(hours=1)):%Y%m%dT%H%M%SZ}", f"DTEND:{utc:%Y%m%dT%H%M%SZ}",
                   f"SUMMARY:{ics_escape('Deadline: ' + titel)}", f"DESCRIPTION:{ics_escape(uitleg)}",
                   "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{ics_escape('Deadline: ' + titel)}",
                   "TRIGGER:-PT6H", "END:VALARM", "END:VEVENT"]
        d_deadline = dt.date()
    else:
        d = date.fromisoformat(dl)
        regels += ["BEGIN:VEVENT", f"UID:deadline-{d:%Y%m%d}-{sl}@ictrecht", f"DTSTAMP:{stamp}",
                   f"DTSTART;VALUE=DATE:{d:%Y%m%d}", f"DTEND;VALUE=DATE:{(d + timedelta(days=1)):%Y%m%d}",
                   f"SUMMARY:{ics_escape('Deadline: ' + titel)}", f"DESCRIPTION:{ics_escape(uitleg)}",
                   "TRANSP:TRANSPARENT",
                   "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{ics_escape('Vandaag deadline: ' + titel)}",
                   "TRIGGER:-PT15H", "END:VALARM", "END:VEVENT"]
        d_deadline = d
    if herinnering_werkdagen > 0:
        h, n = d_deadline, 0
        while n < herinnering_werkdagen:
            h -= timedelta(days=1)
            if kal.is_werkdag(h):
                n += 1
        if h >= date.today() and (res["richting"] == "voor" or h > date.fromisoformat(res["start"])):
            regels += ["BEGIN:VEVENT", f"UID:herinnering-{h:%Y%m%d}-{sl}@ictrecht", f"DTSTAMP:{stamp}",
                       f"DTSTART;VALUE=DATE:{h:%Y%m%d}", f"DTEND;VALUE=DATE:{(h + timedelta(days=1)):%Y%m%d}",
                       f"SUMMARY:{ics_escape(f'Nog {herinnering_werkdagen} werkdagen: ' + titel)}",
                       f"DESCRIPTION:{ics_escape('Deadline: ' + fmt(d_deadline) + chr(10) + uitleg)}",
                       "TRANSP:TRANSPARENT",
                       "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{ics_escape('Herinnering: ' + titel)}",
                       "TRIGGER:-PT15H", "END:VALARM", "END:VEVENT"]
            res["herinnering"] = h.isoformat()
    return regels


def ics_document(events: list) -> str:
    regels = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//ICTRecht//Termijnen rond de feestdagen//NL",
              "CALSCALE:GREGORIAN", "METHOD:PUBLISH"] + events + ["END:VCALENDAR"]
    return "\r\n".join(vouw(r) for r in regels) + "\r\n"


def maak_ics(res, pad: str, herinnering_werkdagen: int):
    Path(pad).write_text(ics_document(ics_events(res, herinnering_werkdagen)), encoding="utf-8")


# ---------------------------------------------------------------- HTML-kalender
def maak_kalender(res, pad: str):
    kal = Kalender()
    start = date.fromisoformat(res["start"])
    deadline = date.fromisoformat(res["veilige_datum"][:10])
    officieel = date.fromisoformat(res["deadline"][:10])
    kaal = date.fromisoformat(res["kale_einddatum"]) if res.get("kale_einddatum") else None
    lo, hi = min(start, deadline), max(start, deadline)
    # standaard minimaal half december t/m half januari tonen als de termijn daar in de buurt ligt
    maanden = []
    y, m = lo.year, lo.month
    while (y, m) <= (hi.year, hi.month):
        maanden.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    if len(maanden) == 1 and maanden[0][1] in (12, 1):
        y, m = maanden[0]
        maanden = [(y, 12), (y + 1, 1)] if m == 12 else [(y - 1, 12), (y, 1)]
    if len(maanden) > 4:
        maanden = [maanden[0], maanden[-1]]

    def cel(d: date):
        if d.month != mm:
            return '<td class="leeg"></td>'
        cls, labels = [], []
        naam = kal.feestdag(d)
        if naam:
            cls.append("feest")
            labels.append(naam.split(" (")[0])
        elif d.weekday() >= 5:
            cls.append("weekend")
        if d.month == 12 and d.day in (24, 31) and not naam:
            labels.append("telt mee!")
            cls.append("let")
        if lo < d < hi or d == hi:
            cls.append("inloop")
        if d == start:
            cls.append("start")
            labels.insert(0, "start")
        if kaal and d == kaal and kaal != deadline:
            cls.append("kaal")
            labels.insert(0, "kale einddatum")
        if d == officieel and officieel != deadline and officieel != kaal:
            cls.append("kaal")
            labels.insert(0, "officieel")
        if d == deadline:
            cls.append("deadline")
            labels.insert(0, "DEADLINE")
        if res.get("herinnering") and d == date.fromisoformat(res["herinnering"]):
            cls.append("herinnering")
            labels.insert(0, "herinnering")
        lab = "".join(f"<span>{l}</span>" for l in labels)
        return f'<td class="{" ".join(cls)}"><b>{d.day}</b>{lab}</td>'

    blokken = []
    for (yy, mm) in maanden:
        rijen = []
        for week in calendar.Calendar(firstweekday=0).monthdatescalendar(yy, mm):
            rijen.append("<tr>" + "".join(cel(d) for d in week) + "</tr>")
        blokken.append(
            f'<div class="maand"><h2>{MAANDEN[mm - 1]} {yy}</h2><table><thead><tr>'
            + "".join(f"<th>{n[:2]}</th>" for n in DAGNAMEN)
            + "</tr></thead><tbody>" + "".join(rijen) + "</tbody></table></div>")

    titel = res.get("titel") or "Termijn"
    regime = {"atw": "Algemene termijnenwet", "eu": "Verordening (EEG) 1182/71",
              "contract": "Contractuele termijn"}[res["regime"]]
    stappen = "".join(f"<li>{s}</li>" for s in res["stappen"])
    waarsch = "".join(f"<li>{s}</li>" for s in res["waarschuwingen"])
    html = f"""<!DOCTYPE html>
<html lang="nl"><head><meta charset="utf-8"><title>{titel} – termijnkalender</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root {{ --groen:#1f4d3a; --rood:#b3261e; --goud:#c99a2e; --grijs:#eef0ee; --tekst:#1d2421; }}
* {{ box-sizing:border-box; }}
body {{ font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color:var(--tekst);
  margin:0; background:#fbfaf6; }}
header {{ background:var(--groen); color:#fff; padding:28px 32px 22px; position:relative; overflow:hidden; }}
header::after {{ content:"✦  ❄  ✦  ❄  ✦"; position:absolute; right:28px; top:22px; color:var(--goud);
  letter-spacing:6px; opacity:.8; }}
h1 {{ margin:0 0 6px; font-size:24px; }}
.sub {{ opacity:.85; font-size:14px; }}
.dl {{ font-size:20px; margin-top:14px; }}
.dl strong {{ background:var(--goud); color:#1d2421; padding:2px 10px; border-radius:6px; }}
main {{ padding:24px 32px 40px; max-width:1100px; }}
.maanden {{ display:flex; flex-wrap:wrap; gap:24px; }}
.maand h2 {{ font-size:16px; text-transform:capitalize; margin:0 0 8px; color:var(--groen); }}
table {{ border-collapse:collapse; }}
th {{ font-size:12px; color:#667; font-weight:600; padding:4px; text-transform:capitalize; }}
td {{ width:74px; height:62px; vertical-align:top; border:1px solid #dde1dd; padding:4px 5px; font-size:12px;
  background:#fff; }}
td b {{ display:block; font-size:13px; }}
td span {{ display:block; font-size:10px; line-height:1.2; margin-top:2px; }}
td.leeg {{ background:transparent; border-color:transparent; }}
td.weekend {{ background:var(--grijs); color:#556; }}
td.feest {{ background:#f8e3e1; color:var(--rood); }}
td.inloop {{ box-shadow: inset 0 -3px 0 #9cc5ae; }}
td.let span {{ color:var(--goud); font-weight:700; }}
td.start {{ outline:2px solid var(--groen); outline-offset:-2px; }}
td.kaal {{ outline:2px dashed #888; outline-offset:-3px; }}
td.herinnering {{ background:#fff6dc; }}
td.deadline {{ background:var(--rood); color:#fff; outline:none; }}
td.deadline span {{ color:#fff; font-weight:700; }}
.legenda {{ font-size:12px; margin:18px 0 0; display:flex; gap:16px; flex-wrap:wrap; }}
.legenda i {{ display:inline-block; width:14px; height:14px; vertical-align:middle; margin-right:5px;
  border:1px solid #ccd; }}
section {{ margin-top:26px; max-width:760px; }}
section h3 {{ font-size:15px; color:var(--groen); margin:0 0 6px; }}
section li {{ margin:3px 0; font-size:14px; line-height:1.45; }}
footer {{ font-size:11px; color:#778; margin-top:28px; }}
@media print {{ header {{ -webkit-print-color-adjust:exact; print-color-adjust:exact; }}
  td {{ -webkit-print-color-adjust:exact; print-color-adjust:exact; }} }}
</style></head><body>
<header><h1>{titel}</h1><div class="sub">{regime} · {res['aantal']} {res['eenheid']} {res['richting']} {fmt(start)}</div>
<div class="dl">{'Praktisch veilige datum' if deadline != officieel else 'Uiterste datum'}: <strong>{res['deadline_tekst'] if 'T' in res['deadline'] else fmt(deadline)}</strong></div></header>
<main>
<div class="maanden">{''.join(blokken)}</div>
<div class="legenda"><span><i style="background:#fff;outline:2px solid #1f4d3a"></i>start</span>
<span><i style="background:#f8e3e1"></i>feestdag (Atw)</span><span><i style="background:#eef0ee"></i>weekend</span>
<span><i style="background:#fff;box-shadow:inset 0 -3px 0 #9cc5ae"></i>termijn loopt</span>
<span><i style="background:#b3261e"></i>deadline</span><span><i style="background:#fff;outline:2px dashed #888"></i>kale einddatum</span><span><i style="background:#fff6dc"></i>herinnering</span></div>
<section><h3>Zo is gerekend</h3><ol>{stappen}</ol></section>
{f'<section><h3>Let op</h3><ul>{waarsch}</ul></section>' if waarsch else ''}
<footer>Gemaakt met de skill 'Termijnen rond de feestdagen' (December skills challenge ICTRecht).
Hulpmiddel, geen vervanging van eigen controle van de toepasselijke regeling.</footer>
</main></body></html>"""
    Path(pad).write_text(html, encoding="utf-8")


def rapport(res) -> str:
    regime = {"atw": "Algemene termijnenwet", "eu": "Verordening (EEG, Euratom) 1182/71",
              "contract": "contractuele termijn"}[res["regime"]]
    r = [f"TERMIJN: {res.get('titel') or '(geen titel)'}", f"Regime: {regime}", ""]
    r.append(f"Uiterste datum: {res['deadline_tekst']}")
    if res["veilige_datum"] != res["deadline"]:
        r.append(f"Praktisch veilige datum: {fmt(date.fromisoformat(res['veilige_datum']))}")
    if res.get("als_atw_wel_geldt"):
        r.append(f"(Als de Atw wél geldt: {fmt(date.fromisoformat(res['als_atw_wel_geldt']))})")
    r += ["", "Berekening:"] + [f"  {i}. {s}" for i, s in enumerate(res["stappen"], 1)]
    if res["waarschuwingen"]:
        r += ["", "Signalen:"] + [f"  - {s}" for s in res["waarschuwingen"]]
    if res.get("herinnering"):
        r += ["", f"Herinnering in agenda: {fmt(date.fromisoformat(res['herinnering']))}"]
    return "\n".join(r)


def main():
    p = argparse.ArgumentParser(description="Termijncalculator (Atw / 1182/71 / contract)")
    p.add_argument("--regime", choices=["atw", "eu", "contract"], required=True)
    p.add_argument("--start", required=True, help="YYYY-MM-DD: gebeurtenis of (bij 'voor') het eindmoment")
    p.add_argument("--tijd", help="HH:MM, alleen voor termijnen in uren")
    p.add_argument("--aantal", type=int, required=True)
    p.add_argument("--eenheid", choices=["uren", "dagen", "werkdagen", "weken", "maanden", "jaren"],
                   required=True)
    p.add_argument("--richting", choices=["na", "voor"], default="na")
    p.add_argument("--atw-contract", choices=["ja", "nee", "onbekend"], default="onbekend",
                   help="Alleen bij regime contract: verklaart het contract de Atw van toepassing?")
    p.add_argument("--dora", choices=["nee", "ja", "uitgezonderd"], default="nee",
                   help="Alleen regime eu: DORA-incidentrapportage. 'ja' = weekendregel (12:00 volgende "
                        "werkdag); 'uitgezonderd' = entiteit/rapport valt buiten die regel")
    p.add_argument("--titel", default="")
    p.add_argument("--ics", help="Pad voor .ics-bestand")
    p.add_argument("--herinnering", type=int, default=2, help="Herinnering N werkdagen vooraf (0 = geen)")
    p.add_argument("--kalender", help="Pad voor HTML-kalender")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    res = bereken(a)
    if a.ics:
        maak_ics(res, a.ics, a.herinnering)
    if a.kalender:
        maak_kalender(res, a.kalender)
    print(json.dumps(res, ensure_ascii=False, indent=2) if a.json else rapport(res))


if __name__ == "__main__":
    main()
