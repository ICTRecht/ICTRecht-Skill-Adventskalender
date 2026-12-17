#!/usr/bin/env python3
"""Silent Right – is dit kerstlied al vrij? Rekent exact uit wanneer het auteursrecht op een lied vervalt.

Gebruik:
    python scripts/vrijcheck.py lied.json                      # oordeel als tekst
    python scripts/vrijcheck.py lied.json --json uitkomst.json # ook de uitkomst als JSON
    python scripts/vrijcheck.py lied.json --html show.html     # ook de cadeautjesshow
    python scripts/vrijcheck.py lied.json --peildatum 2030-12-24

Het invoerformaat staat in references/invoer-json.md. De rekenregels (Nederlands recht):
- art. 37 lid 1 Aw: 70 jaar na 1 januari van het jaar na het sterfjaar van de maker
- art. 37 lid 2 Aw: gezamenlijke makers van één onderdeel -> langstlevende telt
- art. 51 Aw: tot 1995 gold 50 jaar. Liep ook de 70 jaar vóór 1 juli 1995 af (langstlevende maker
  overleden vóór 1925), dan was het werk in werkelijkheid al eerder vrij: 50 jaar na overlijden
- art. 40a Aw (Richtlijn 2006/116/EG art. 1 lid 7, zoals gewijzigd door 2011/77/EU):
  muziek met woorden van verschillende makers, speciaal voor elkaar gemaakt -> langstlevende
  van tekstdichter en componist, voor muziek en tekst samen
- art. 38 Aw: anoniem of traditioneel -> 70 jaar na eerste rechtmatige openbaarmaking
- art. 10 lid 2 Aw: vertalingen en arrangementen (muziekschikkingen) zijn zelfstandige werken
- art. 42 Aw: werk uit een land buiten de EER, maker geen EER-onderdaan -> niet langer dan
  in het land van oorsprong (indicatie, alleen uitgerekend voor de VS)
Daarnaast, puur voor de lol: het kerstgehalte (0-100%), met vaste regels uit het thema dat Claude
opgeeft (kerst, winter, feest, geen), een kerstwoord in de titel en de lijst bekende kerstliederen.
Het kerstgehalte heeft geen invloed op het juridische oordeel.
- art. 12 lid 3 en 4 WNR: opnames 70 jaar na eerste publicatie; wat op 1 november 2013 al
  vrij was (uitgebracht in 1962 of eerder) bleef vrij (art. 10 lid 5 Termijnrichtlijn)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SJABLOON = SKILL_DIR / "assets" / "cadeautjes.html"

EER = {
    # EU
    "AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI", "FR", "GR", "HR", "HU", "IE",
    "IT", "LT", "LU", "LV", "MT", "NL", "PL", "PT", "RO", "SE", "SI", "SK",
    # overige EER
    "IS", "LI", "NO",
}
# landen buiten de EER met (voor muziek) dezelfde termijn van 70 jaar na overlijden
LEVEN_PLUS_70 = {"GB": "Het Verenigd Koninkrijk", "UK": "Het Verenigd Koninkrijk", "CH": "Zwitserland"}
ORIGINEEL = {"muziek", "tekst", "melodie", "lied"}
SOORT_NAAM = {
    "muziek": "Melodie",
    "melodie": "Melodie",
    "tekst": "Tekst",
    "lied": "Lied (muziek en tekst)",
    "vertaling": "Vertaling",
    "arrangement": "Arrangement",
    "bewerking": "Bewerking",
    "opname": "Opname",
}


# ---------------------------------------------------------------- labels in kerstsfeer
def kerstlabel(status: str, vrij_vanaf: int | None, peiljaar: int) -> tuple[str, str]:
    """Geeft (emoji, label) bij een status."""
    if status == "vrij":
        if vrij_vanaf is not None and peiljaar - vrij_vanaf >= 100:
            return "❄️", "Vrij als een sneeuwvlok (al meer dan een eeuw)"
        return "❄️", "Vrij als een sneeuwvlok"
    if status == "levend":
        return "🔒", f"Ingepakt met dubbele strik: op z'n vroegst vrij op 1 januari {vrij_vanaf}"
    if status == "onzeker":
        return "❓", "Pakje zonder kaartje: maker of sterfjaar onbekend"
    jaren = (vrij_vanaf or peiljaar) - peiljaar
    if jaren <= 5:
        return "🎁", f"Bijna uitgepakt: nog ingepakt tot 1 januari {vrij_vanaf}"
    if jaren <= 30:
        return "🎀", f"Nog ingepakt tot 1 januari {vrij_vanaf}"
    return "📦", f"Diep onder de boom: nog ingepakt tot 1 januari {vrij_vanaf}"


# ---------------------------------------------------------------- kerstgehalte (voor de lol)
KERSTWOORDEN = ("kerst", "christmas", "xmas", "x-mas", "snow", "sneeuw", "bell", "jingle", "santa", "kerstman",
                "sinterklaas", "noel", "noël", "navidad", "weihnacht", "rudolph", "reindeer", "rendier", "sleigh",
                "slee", "mistletoe", "maretak", "silent night", "stille nacht", "holy night", "tannenbaum", "frosty")
THEMA_BASIS = {"kerst": 90, "winter": 40, "feest": 25, "geen": 0}
THEMA_NAAM = {"kerst": "kerst", "winter": "winter", "feest": "feest of oud en nieuw", "geen": "geen van allen"}
BANDEN = [  # (ondergrens, emoji, grap) – {s} wordt de score
    (100, "🎅", "Echt kerst. De Kerstman knikt goedkeurend."),
    (75, "🎄", "Kerst, zeker weten. De Kerstman zet hem alvast op zijn playlist."),
    (30, "⛄", "Wintersfeer. Mag mee als de sneeuw blijft liggen."),
    (15, "🥂", "Feestnummer. Past beter bij oliebollen dan bij de kerstboom."),
    (0, "🙈", "Juridisch maakt het niet uit, de Kerstman wel."),
]


def _norm(t: str) -> str:
    t = t.lower().split("(")[0].replace("’", "'")
    return " ".join("".join(ch if ch.isalnum() or ch == " " else " " for ch in t).split())


def bekende_titels() -> set[str]:
    """Titels uit references/bekende-kerstliederen.md (alleen de liedtabellen, niet de opnames)."""
    pad = SKILL_DIR / "references" / "bekende-kerstliederen.md"
    titels, actief = set(), False
    for regel in pad.read_text(encoding="utf-8").splitlines():
        if regel.startswith("## "):
            actief = not regel.lower().startswith("## opnames")
        elif actief and regel.startswith("| ") and not regel.startswith("| Lied") and not regel.startswith("|---"):
            titel = _norm(regel.split("|")[1])
            if titel:
                titels.add(titel)
    return titels


def kerstgehalte(invoer: dict) -> dict:
    lied = invoer.get("lied", "")
    n = _norm(lied)
    thema = (invoer.get("thema") or "kerst").lower()
    thema = {"oud en nieuw": "feest", "oudennieuw": "feest", "nieuwjaar": "feest"}.get(thema, thema)
    if thema not in THEMA_BASIS:
        thema = "kerst"
    bekend = bool(n) and any(n == t or n.startswith(t + " ") or t.startswith(n + " ") for t in bekende_titels())
    woord = next((w for w in KERSTWOORDEN if w in lied.lower()), None)
    if bekend:
        score, hoe = 100, "staat in de lijst met bekende kerstliederen"
    else:
        basis = THEMA_BASIS[thema] if thema != "geen" else sum(map(ord, n)) % 6   # vast getal 0-5 per titel
        score = min(99, basis + (9 if woord else 0))
        hoe = f"thema {THEMA_NAAM[thema]}" + (f", plus een kerstwoord in de titel ({woord})" if woord else "")
    emoji, grap = next((e, g) for grens, e, g in BANDEN if score >= grens)
    return {"score": score, "emoji": emoji, "grap": grap.format(s=score), "thema": thema, "uitleg": hoe}


# ---------------------------------------------------------------- rekenen
GRENS_OUD = 1995  # vrij_vanaf <= 1995: de 70 jaar liep af vóór 1 juli 1995, dus geen herleving (art. 51 Aw)

def vrijjaar_makers(makers: list[dict], peiljaar: int) -> tuple:
    """Rekent het jaar uit waarop een onderdeel vrijkomt op basis van zijn makers.

    Geeft (status, vrij_vanaf, toelichting[, marge]). Bij een onzeker sterfjaar (overleden_tussen) is
    marge [vroegst, veilig] en vrij_vanaf de veilige datum. vrij_vanaf is het jaar waarvan 1 januari de
    eerste vrije dag is.
    """
    if not makers:
        return "onzeker", None, "geen makers opgegeven"
    levend = [m for m in makers if m.get("leeft") or (m.get("overleden") is None and not m.get("onbekend")
                                                       and not m.get("overleden_tussen"))]
    onbekend = [m for m in makers if m.get("onbekend")]
    if onbekend:
        namen = ", ".join(m.get("naam", "?") for m in onbekend)
        return "onzeker", None, f"sterfjaar onbekend van {namen}"
    if levend:
        namen = ", ".join(m.get("naam", "?") for m in levend)
        # leeft nog: vroegst mogelijke datum is als de maker dit jaar zou overlijden
        return "levend", peiljaar + 71, f"{namen} {'leeft' if len(levend) == 1 else 'leven'} nog"
    def jaren(m):  # (vroegst, laatst) mogelijke sterfjaar
        if m.get("overleden_tussen"):
            a, b = (int(x) for x in m["overleden_tussen"])
            return min(a, b), max(a, b)
        return int(m["overleden"]), int(m["overleden"])
    lo, hi = max(jaren(m)[0] for m in makers), max(jaren(m)[1] for m in makers)
    if lo != hi:  # sterfjaar onzeker: geef een marge in plaats van schijnzekerheid
        namen = ", ".join(f"{m.get('naam', '?')} ({jaren(m)[0]}-{jaren(m)[1]})" for m in makers if m.get("overleden_tussen"))
        vroegst, veilig = lo + 71, hi + 71
        uitleg = (f"sterfjaar niet zeker: {namen}; daardoor vrij ergens tussen 1 januari {vroegst} en "
                  f"1 januari {veilig}. Reken met de veilige datum")
        if veilig <= peiljaar:
            return "vrij", veilig, uitleg + "; ook in het ongunstigste geval al vrij", [vroegst, veilig]
        if vroegst > peiljaar:
            return "ingepakt", veilig, uitleg + "; in elk geval nu nog beschermd", [vroegst, veilig]
        return "onzeker", veilig, uitleg + "; misschien al vrij, maar dat staat niet vast", [vroegst, veilig]
    laatst = hi
    langst = [m.get("naam", "?") for m in makers if int(m["overleden"]) == laatst]
    if len(makers) == 1:
        uitleg = f"{langst[0]} overleed in {laatst}; 70 jaar vanaf 1 januari {laatst + 1}"
    else:
        uitleg = (f"langstlevende is {' en '.join(langst)} (overleden {laatst}); "
                  f"70 jaar vanaf 1 januari {laatst + 1}")
    return ("vrij" if laatst + 71 <= peiljaar else "ingepakt"), laatst + 71, uitleg


def bereken_onderdeel(o: dict, peiljaar: int) -> dict:
    soort = o.get("soort", "muziek").lower()
    makers = o.get("makers", [])
    res = {
        "id": o.get("id") or soort,
        "soort": soort,
        "soort_naam": SOORT_NAAM.get(soort, soort.capitalize()),
        "titel": o.get("titel", ""),
        "makers": makers,
        "jaar": o.get("jaar"),
        "telt_mee": o.get("telt_mee", soort in ORIGINEEL),
        "notitie": o.get("notitie", ""),
    }

    if soort == "opname":
        jaar = o.get("jaar")
        if jaar is None:
            res.update(status="onzeker", vrij_vanaf=None, artikel="art. 12 lid 3 en 4 WNR",
                       uitleg="jaar van eerste uitbreng onbekend")
        elif int(jaar) <= 1962:
            vv = int(jaar) + 51
            res.update(status="vrij", vrij_vanaf=vv, artikel="art. 12 WNR (oud: 50 jaar); art. 10 lid 5 Richtlijn 2006/116/EG",
                       uitleg=(f"uitgebracht in {jaar}; de toen geldende 50 jaar liep af op 31 december {vv - 1}, "
                               f"vóór de verlenging naar 70 jaar op 1 november 2013, dus het bleef vrij"))
        else:
            vv = int(jaar) + 71
            res.update(status="vrij" if vv <= peiljaar else "ingepakt", vrij_vanaf=vv,
                       artikel="art. 12 lid 3 en 4 WNR",
                       uitleg=f"uitgebracht in {jaar}; rechten van producent en uitvoerende artiesten 70 jaar vanaf 1 januari {int(jaar) + 1}")
        return res

    if o.get("traditioneel") or o.get("anoniem"):
        jaar = o.get("jaar")
        if jaar is None:
            if o.get("traditioneel"):
                res.update(status="vrij", vrij_vanaf=None, artikel="art. 38 lid 1 Aw",
                           uitleg="traditioneel: geen bekende maker en al generaties openbaar")
            else:
                res.update(status="onzeker", vrij_vanaf=None, artikel="art. 38 lid 1 Aw",
                           uitleg="anoniem werk zonder bekend jaar van eerste openbaarmaking")
        else:
            vv = int(jaar) + 71
            res.update(status="vrij" if vv <= peiljaar else "ingepakt", vrij_vanaf=vv, artikel="art. 38 lid 1 Aw",
                       uitleg=f"maker onbekend; 70 jaar vanaf 1 januari na de eerste openbaarmaking in {jaar}")
        return res

    status, vv, uitleg, *marge = vrijjaar_makers(makers, peiljaar)
    if marge:
        res["marge"] = marge[0]
    artikel = "art. 37 lid 2 Aw" if len(makers) > 1 else "art. 37 lid 1 Aw"
    if soort in ("vertaling", "arrangement", "bewerking"):
        artikel = artikel.replace(" Aw", "") + " jo. art. 10 lid 2 Aw"
    res.update(status=status, vrij_vanaf=vv, artikel=artikel, uitleg=uitleg)
    return res


def pas_40a_toe(onderdelen: list[dict], invoer: dict, peiljaar: int) -> dict | None:
    """Art. 40a Aw: muziek met woorden van verschillende makers telt als één termijn."""
    muziek = next((o for o in onderdelen if o["soort"] in ("muziek", "melodie")), None)
    tekst = next((o for o in onderdelen if o["soort"] == "tekst"), None)
    if not muziek or not tekst:
        return None
    samen = invoer.get("samen_gemaakt", True)
    namen_m = {m.get("naam") for m in muziek["makers"]}
    namen_t = {m.get("naam") for m in tekst["makers"]}
    if not namen_m or not namen_t or namen_m == namen_t:
        return None  # dezelfde maker(s): gewoon art. 37
    if not samen:
        return {"toegepast": False,
                "uitleg": ("Tekst en melodie zijn niet speciaal voor elkaar gemaakt (bijvoorbeeld een bestaand gedicht "
                           "dat later op muziek is gezet). Dan heeft elk onderdeel een eigen termijn.")}
    statussen = {muziek["status"], tekst["status"]}
    if any(o["status"] == "onzeker" and not o.get("marge") for o in (muziek, tekst)):
        return None
    # overgangsrecht: alleen als muziek of tekst op 1 november 2013 nog beschermd was
    beide_jaren = [x for x in (muziek["vrij_vanaf"], tekst["vrij_vanaf"]) if x is not None]
    if beide_jaren and max(beide_jaren) <= 2013:
        return {"toegepast": False,
                "uitleg": ("Muziek en tekst waren allebei al vrij vóór 1 november 2013. De samenvoegregel van art. 40a Aw "
                           "geldt dan niet (art. 10 lid 6 Richtlijn 2006/116/EG); er herleeft niets.")}
    marge_deel = next((o for o in (muziek, tekst) if o.get("marge")), None)
    if "levend" in statussen:
        nieuw_status, nieuw_vv = "levend", peiljaar + 71
    elif marge_deel and marge_deel["vrij_vanaf"] == max(beide_jaren):
        nieuw_vv, nieuw_status = max(beide_jaren), marge_deel["status"]
        andere = tekst if marge_deel is muziek else muziek
        ondergrens = max(marge_deel["marge"][0], andere["vrij_vanaf"] or 0)
        for o in (muziek, tekst):
            o["marge"] = [ondergrens, nieuw_vv]
    else:
        nieuw_vv = max(beide_jaren)
        nieuw_status = "vrij" if nieuw_vv <= peiljaar else "ingepakt"
    gewijzigd, herleefd = [], []
    for o in (muziek, tekst):
        if o["vrij_vanaf"] != nieuw_vv or o["status"] != nieuw_status:
            if o["vrij_vanaf"] is not None and o["vrij_vanaf"] <= 2013:
                herleefd.append(o["soort_naam"].lower())
            gewijzigd.append(o["soort_naam"].lower())
            o["eigen_vrij_vanaf"] = o["vrij_vanaf"]
            o["vrij_vanaf"], o["status"] = nieuw_vv, nieuw_status
            o["uitleg"] += (f"; maar door art. 40a Aw telt de langstlevende van tekstdichter en componist, "
                            f"dus samen vrij op 1 januari {nieuw_vv}" if nieuw_status != "levend"
                            else "; door art. 40a Aw blijft dit beschermd zolang de andere maker nog leeft (plus 70 jaar)")
            o["artikel"] = "art. 40a Aw"
    uitleg = ("Muziek en tekst zijn van verschillende makers en voor elkaar gemaakt. Op grond van art. 40a Aw "
              "telt voor beide de langstlevende van tekstdichter en componist.")
    if nieuw_status != "vrij" and gewijzigd:
        uitleg += f" Daardoor komt ook de {' en '.join(gewijzigd)} niet eerder vrij dan het geheel."
    if herleefd:
        uitleg += (f" Op eigen kracht was de {' en '.join(herleefd)} al eerder vrij. Omdat het andere onderdeel op "
                   "1 november 2013 nog beschermd was, geldt de regel toch en kreeg het hele lied dezelfde termijn "
                   "(art. 10 lid 6 Richtlijn 2006/116/EG). Gebruik van vóór 1 november 2013 blijft rechtmatig.")
    return {"toegepast": True, "gewijzigd": gewijzigd, "herleefd": herleefd, "uitleg": uitleg}


def art42_indicatie(invoer: dict, origineel: list[dict], peiljaar: int, eu_vv: int | None) -> dict | None:
    land = (invoer.get("land_van_oorsprong") or "").upper()
    if not land or land in EER:
        return None
    makers = [m for o in origineel for m in o["makers"]]
    if any(m.get("eu") for m in makers):
        return {"van_toepassing": False,
                "uitleg": "Minstens één maker is onderdaan van een EER-land, dus art. 42 Aw (kortere termijn land van oorsprong) geldt niet."}
    if any(m.get("eu") is None for m in makers):
        onbekend = ", ".join(m.get("naam", "?") for m in makers if m.get("eu") is None)
        nationaliteit_noot = f" Nationaliteit niet opgegeven voor {onbekend}; aangenomen dat die buiten de EER ligt."
    else:
        nationaliteit_noot = ""
    jaar = invoer.get("jaar")
    if land == "US" and jaar is not None and int(jaar) < 1978:
        us_vv = int(jaar) + 96
        eerder = eu_vv is not None and us_vv < eu_vv
        return {"van_toepassing": True, "land": "VS", "vrij_vanaf": us_vv, "eerder_dan_eu": eerder,
                "status": "vrij" if us_vv <= peiljaar else "ingepakt",
                "uitleg": (f"In de VS is een werk uit {jaar} beschermd tot en met 95 jaar na publicatie, dus vrij op "
                           f"1 januari {us_vv} (aangenomen: tijdig verlengd). Art. 42 Aw zegt dat je in Nederland geen beroep "
                           f"kunt doen op auteursrecht dat in het land van oorsprong al is verlopen."
                           + nationaliteit_noot +
                           " Indicatie: het land van oorsprong kan ook een ander land zijn (bij gelijktijdige publicatie, "
                           "bijvoorbeeld in Canada of het VK), en dan kan de uitkomst anders zijn.")}
    if land == "US":
        return {"van_toepassing": True, "land": "VS", "vrij_vanaf": None, "eerder_dan_eu": False, "status": "geen verschil",
                "uitleg": ("Voor Amerikaanse werken vanaf 1978 geldt in de VS ook 70 jaar na overlijden van de langstlevende "
                           "maker. Art. 42 Aw levert dan geen eerdere datum op." + nationaliteit_noot)}
    if land in LEVEN_PLUS_70:
        naam = LEVEN_PLUS_70[land]
        return {"van_toepassing": True, "land": naam, "vrij_vanaf": None, "eerder_dan_eu": False, "status": "geen verschil",
                "uitleg": (f"{naam} kent ook 70 jaar na overlijden van de maker. Art. 42 Aw levert dus geen eerdere datum op, "
                           "ook al ligt het land buiten de EER." + nationaliteit_noot)}
    return {"van_toepassing": True, "land": land, "vrij_vanaf": None, "eerder_dan_eu": None, "status": "onzeker",
            "uitleg": (f"Land van oorsprong {land} ligt buiten de EER. Op grond van art. 42 Aw geldt in Nederland nooit een "
                       f"langere termijn dan daar. Dit script rekent alleen de VS uit; check de termijn in {land}."
                       + nationaliteit_noot)}


def bereken(invoer: dict, peildatum: dt.date) -> dict:
    peiljaar = peildatum.year
    onderdelen = [bereken_onderdeel(o, peiljaar) for o in invoer.get("onderdelen", [])]
    if not onderdelen:
        raise SystemExit("Geen onderdelen in de invoer. Zie references/invoer-json.md.")

    regel_40a = pas_40a_toe(onderdelen, invoer, peiljaar)

    for o in onderdelen:
        o["emoji"], o["label"] = kerstlabel(o["status"], o["vrij_vanaf"], peiljaar)
        o["dagen_tot_vrij"] = dagen_tot(o["vrij_vanaf"], peildatum) if o["status"] in ("ingepakt", "levend") else 0

    meetellend = [o for o in onderdelen if o["telt_mee"]] or [o for o in onderdelen if o["soort"] in ORIGINEEL] or onderdelen
    statussen = {o["status"] for o in meetellend}
    jaren = [o["vrij_vanaf"] for o in meetellend if o["vrij_vanaf"] is not None]
    if "onzeker" in statussen:
        # met een marge weten we wel de veilige datum; zonder (sterfjaar of maker onbekend) niet
        met_marge = all(o.get("marge") for o in meetellend if o["status"] == "onzeker")
        status, vv = "onzeker", (max(jaren) if met_marge and jaren else None)
    elif "levend" in statussen:
        status, vv = "levend", max(jaren) if jaren else peiljaar + 71
    elif "ingepakt" in statussen:
        status, vv = "ingepakt", max(jaren)
    else:
        status, vv = "vrij", max(jaren) if jaren else None
    emoji, label = kerstlabel(status, vv, peiljaar)
    marges = [o["marge"] for o in meetellend if o.get("marge")]
    marge = None
    if status == "onzeker" and vv and marges:
        marge = [max((o["marge"][0] if o.get("marge") else (o["vrij_vanaf"] or 0)) for o in meetellend), vv]
    if marge:
        label = f"Pakje met een vraagteken: misschien al vrij, zeker vrij op 1 januari {vv}"

    # Oude termijn (art. 51 Aw): liep de 70 jaar al vóór 1 juli 1995 af, dan heeft de verlenging van 1995
    # niets laten herleven en was het werk onder de oude termijn van 50 jaar nog eerder vrij.
    oud_recht = None
    for o in onderdelen:
        if o["soort"] != "opname" and o["status"] == "vrij" and o["vrij_vanaf"] and o["vrij_vanaf"] <= GRENS_OUD:
            o["oud_recht_vanaf"] = o["vrij_vanaf"] - 20
            o["uitleg"] += (f"; in werkelijkheid al eerder vrij: onder de oude termijn van 50 jaar uiterlijk "
                            f"op 1 januari {o['oud_recht_vanaf']} (art. 51 Aw)")
    if status == "vrij" and vv and vv <= GRENS_OUD and all(o.get("oud_recht_vanaf") for o in meetellend if o["soort"] != "opname"):
        oud = vv - 20
        oud_recht = {"vrij_vanaf": oud, "uitleg": (
            f"Naar huidig recht is het lied uiterlijk sinds 1 januari {vv} vrij. In werkelijkheid was het al eerder vrij. "
            f"Tot 1995 gold in Nederland hooguit 50 jaar na overlijden (Auteurswet 1912; daarvoor was de bescherming nog beperkter), dus het was uiterlijk op "
            f"1 januari {oud} vrij. De verlenging naar 70 jaar in 1995 liet alleen werken herleven die op 1 juli 1995 nog "
            f"ergens in de EU beschermd waren (art. 51 Aw, art. 10 lid 2 Richtlijn 2006/116/EG). Bij dit lied was ook de "
            f"70 jaar toen al verstreken, dus er herleefde niets. Zeg dus liever: al tientallen jaren vrij.")}

    origineel = [o for o in onderdelen if o["soort"] in ORIGINEEL]
    eu_vv = max((o["vrij_vanaf"] for o in origineel if o["vrij_vanaf"] is not None), default=None)
    art42 = art42_indicatie(invoer, origineel, peiljaar, eu_vv) if status in ("ingepakt", "levend") else None

    waarschuwingen = []
    if status != "vrij" and any(o["soort"] == "opname" and o["status"] == "vrij" for o in onderdelen):
        waarschuwingen.append("De opname is vrij, maar het lied zelf niet. Wie de opname openbaar draait of online zet, heeft nog steeds toestemming nodig voor het lied.")
    if any(o["soort"] == "opname" and o["status"] != "vrij" for o in onderdelen):
        waarschuwingen.append("Een opname heeft eigen naburige rechten (WNR). Ook als het lied vrij is, heb je voor die opname toestemming nodig.")
    elif status == "vrij" and not any(o["soort"] == "opname" for o in onderdelen):
        waarschuwingen.append("Het lied is vrij, maar een bestaande opname kan nog beschermd zijn (art. 12 WNR). Zing of speel het zelf, of check het jaar van de opname.")
    if any(o["soort"] in ("vertaling", "arrangement", "bewerking") and o["status"] != "vrij" for o in onderdelen):
        waarschuwingen.append("Een vertaling of arrangement is een zelfstandig werk (art. 10 lid 2 Aw). Gebruik dan de originele versie of een vrije vertaling.")
    if status == "levend":
        waarschuwingen.append("Minstens één maker leeft nog. De echte vrijdatum is pas bekend na overlijden; de datum hier is de vroegst mogelijke.")
    if peildatum < dt.date(2013, 11, 1):
        waarschuwingen.append("Peildatum ligt vóór 1 november 2013; het script rekent met het recht van nu.")

    return {
        "lied": invoer.get("lied", "Onbekend lied"),
        "jaar": invoer.get("jaar"),
        "peildatum": peildatum.isoformat(),
        "oordeel": {
            "status": status, "emoji": emoji, "label": label, "vrij_vanaf": vv,
            "dagen_tot_vrij": dagen_tot(vv, peildatum) if status in ("ingepakt", "levend") else 0,
        },
        "onderdelen": onderdelen,
        "kerstgehalte": kerstgehalte(invoer),
        "marge": marge,
        "rechtenstapel": rechtenstapel(onderdelen),
        "wat_mag_wel": handelingen(status == "vrij", opname_stand(onderdelen, peiljaar)),
        "matrix_varianten": {f"{'vrij' if lv else 'beschermd'}|{op}": handelingen(lv, op)
                             for lv in (True, False) for op in ("vrij", "beschermd", "geen")},
        "lastige_gevallen": lastige_gevallen(invoer, onderdelen),
        "oud_recht": oud_recht,
        "art40a": regel_40a,
        "art42": art42,
        "waarschuwingen": waarschuwingen + list(invoer.get("waarschuwingen", [])),
        "bronnen": invoer.get("bronnen", []),
    }


def opname_stand(onderdelen: list[dict], jaar: int) -> str:
    """'vrij', 'beschermd' of 'geen' (geen opname opgegeven) voor een bepaald jaar."""
    opn = [o for o in onderdelen if o["soort"] == "opname"]
    if not opn:
        return "geen"
    vrij = all(o["status"] == "vrij" or (o.get("vrij_vanaf") and jaar >= o["vrij_vanaf"]) for o in opn)
    return "vrij" if vrij else "beschermd"


LAGEN = [  # (sleutel, naam, soorten, wat het is, als het ontbreekt)
    ("compositie", "Compositie (muziek)", ("muziek", "melodie", "lied"), "de melodie en de harmonie",
     "geen componist opgegeven"),
    ("tekst", "Tekst", ("tekst", "lied"), "de woorden", "geen tekst opgegeven (instrumentaal?)"),
    ("vertaling", "Vertaling", ("vertaling",), "een zelfstandig werk (art. 10 lid 2 Aw)",
     "geen vertaling opgegeven: je gebruikt de originele tekst"),
    ("arrangement", "Arrangement of bewerking", ("arrangement", "bewerking"), "een zelfstandig werk (art. 10 lid 2 Aw)",
     "geen arrangement opgegeven: je speelt het origineel, of je eigen versie"),
    ("artiest", "Uitvoerend kunstenaar", ("opname",), "de zanger(es) en muzikanten op de opname (art. 2 WNR)",
     "geen opname opgegeven: zing of speel je zelf, dan ben jij de uitvoerende kunstenaar"),
    ("producent", "Producent van de opname", ("opname",), "de platenmaatschappij (art. 6 WNR)",
     "geen opname opgegeven: neem je zelf op, dan ben jij de producent"),
]


def rechtenstapel(onderdelen: list[dict]) -> list[dict]:
    """Alle rechten op een rij, van compositie tot opname, elk met een eigen einddatum."""
    stapel = []
    for sleutel, naam, soorten, wat, leeg in LAGEN:
        delen = [o for o in onderdelen if o["soort"] in soorten]
        if not delen:
            stapel.append({"laag": sleutel, "naam": naam, "wat": wat, "aanwezig": False, "uitleg": leeg})
            continue
        for o in delen:
            if o["soort"] == "opname":
                wie = o.get("titel") or "opname"
                artikel = ("art. 2 en 12 lid 3 WNR" if sleutel == "artiest" else "art. 6 en 12 lid 4 WNR")
                if o.get("jaar") and int(o["jaar"]) <= 1962:
                    artikel += "; uitgebracht in 1962 of eerder, dus vrij gebleven"
            else:
                wie = ", ".join(m.get("naam", "?") for m in o.get("makers", [])) or (
                    "traditioneel" if o["status"] == "vrij" else "maker onbekend")
                artikel = o["artikel"]
            stapel.append({"laag": sleutel, "naam": naam, "wat": wat, "aanwezig": True, "wie": wie,
                           "titel": o.get("titel", ""), "status": o["status"], "vrij_vanaf": o.get("vrij_vanaf"),
                           "marge": o.get("marge"), "emoji": o.get("emoji"), "artikel": artikel})
    return stapel


MIJNLICENTIE = "BumaStemra en Sena, samen te regelen via mijnlicentie.nl"


def handelingen(lied_vrij: bool, opname: str) -> list[dict]:
    """Wat mag wél? Per handeling: kleur, welk recht speelt, welke licentie, waarom.

    opname: 'vrij' (de genoemde opname is vrij), 'beschermd' of 'geen' (geen opname genoemd).
    Dezelfde lijst kleurt de gebouwen in het kerstdorp, zodat rapport en dorp hetzelfde zeggen.
    """
    opname_zin = {"vrij": "De opname die je noemde is ook vrij.",
                  "beschermd": "De opname zelf is nog beschermd (art. 12 WNR).",
                  "geen": ("Een bestaande opname kan nog beschermd zijn (art. 12 WNR); opnames die in 1962 of eerder "
                           "zijn uitgebracht, zijn vrij.")}[opname]
    opname_vrij = opname == "vrij"

    def openbaar(plek, rij_id, handeling):
        if not lied_vrij:
            d = dict(kleur="oranje", kort="Licentie nodig", recht="lied en opname",
                     licentie=MIJNLICENTIE,
                     uitleg=(f"{plek} is openbaar: het is geen familie- of vriendenkring (art. 12 lid 4 Aw). Die "
                             "uitzondering is smal: alle gasten moeten een familie- of vriendschapsband hebben, en "
                             "volgens BumaStemra valt een bedrijfsfeest er niet onder. Voor het lied is een licentie "
                             "van BumaStemra nodig. Draai je een opname, dan komt daar een billijke vergoeding via Sena "
                             "bij (art. 7 WNR)" + (", maar de opname die je noemde is zelf vrij" if opname == "vrij" else "") +
                             ". Vraag na of de werkgever of de locatie die al heeft."),
                     art="art. 12 lid 1 onder 4° en lid 4 Aw; art. 7 WNR")
        elif opname_vrij:
            d = dict(kleur="groen", kort="Mag zomaar", recht="geen (lied en opname vrij)", licentie="geen",
                     uitleg=f"{plek} is openbaar, maar het lied is vrij. {opname_zin} Zingen en draaien mag dus zonder licentie.",
                     art="art. 37 Aw; art. 12 WNR")
        else:
            d = dict(kleur="oranje", kort="Zelf zingen mag", recht="opname", licentie="Sena (via mijnlicentie.nl) als je een beschermde opname draait",
                     uitleg=(f"{plek} is openbaar. Het lied is vrij, dus zelf zingen of live spelen mag zomaar. "
                             f"{opname_zin} Draai je een beschermde opname, dan is een billijke vergoeding via Sena nodig "
                             "(art. 7 WNR)."),
                     art="art. 12 lid 4 Aw; art. 7 WNR")
        return dict(id=rij_id, handeling=handeling, **d)

    rijen = [
        dict(id="thuis", handeling="Thuis zingen of draaien met familie en vrienden, zonder entree", kleur="groen",
             kort="Mag zomaar", recht="geen (geen openbaarmaking)", licentie="geen",
             uitleg=("Zingen, draaien en streamen in familie- of vriendenkring, zonder entree, is geen openbaarmaking "
                     "(art. 12 lid 4 Aw). Daar heb je nooit toestemming voor nodig, ook niet voor een beschermd lied."),
             art="art. 12 lid 4 Aw"),
        dict(id="laptop", handeling="Streamen of downloaden voor jezelf", kleur="groen", kort="Uit legale bron",
             recht="lied en opname (thuiskopie)", licentie="geen (thuiskopievergoeding zit in de prijs van apparaten)",
             uitleg=("Luisteren via een legale streamingdienst mag gewoon. Een kopie voor eigen gebruik, zonder "
                     "commercieel doel, mag ook (art. 16c Aw, de thuiskopie; art. 10 WNR voor de opname). Maar niet uit "
                     "een illegale bron: dat is volgens het Hof van Justitie nooit een geoorloofde thuiskopie (ACI Adam, "
                     "C-435/12, 2014). Doorgeven aan anderen mag ook niet (art. 16c lid 7 Aw)."),
             art="art. 16c Aw; HvJ EU C-435/12"),
        dict(id="kerk", handeling="Samen zingen in de kerkdienst", kleur="groen", kort="Mag zomaar",
             recht="lied (uitzondering)", licentie="geen voor gemeentezang",
             uitleg=("Gemeentezang en de instrumentale begeleiding daarvan tijdens een eredienst zijn geen inbreuk "
                     "(art. 17c Aw). Een koorconcert of het afspelen van een opname valt daar niet onder."
                     + (" Het lied is vrij, dus ook dat mag." if lied_vrij else " Dat telt als concert of als openbaar draaien.")),
             art="art. 17c Aw"),
        dict(id="school", handeling="In de les op school", kleur="groen", kort="Mag in de les",
             recht="lied (uitzondering)", licentie="geen in de les",
             uitleg=("Een uitvoering die alleen dient voor het onderwijs, als onderdeel van het leerplan van een school "
                     "van de overheid of zonder winstoogmerk, is niet openbaar (art. 12 lid 5 Aw)."
                     + (" Het lied is vrij, dus ook de kerstmusical voor ouders mag." if lied_vrij
                        else " De kerstmusical voor ouders valt daar niet onder; dan is een licentie nodig.")),
             art="art. 12 lid 5 Aw"),
        openbaar("Een bedrijfsborrel", "kantoor", "Zingen of muziek draaien op de kerstborrel van kantoor"),
        openbaar("Achtergrondmuziek in een winkel, café of op een kerstmarkt", "winkel",
                 "Muziek draaien in een winkel, café of op de kerstmarkt"),
        dict(id="concert", handeling="Kerstconcert met entree", recht="lied (jouw uitvoering)",
             **(dict(kleur="groen", kort="Mag zomaar", licentie="geen voor het lied",
                     uitleg=("Een concert met entree is altijd openbaar, ook voor familie (art. 12 lid 4 Aw). Maar het "
                             "lied is vrij. Let wel op een beschermde vertaling of een beschermd arrangement "
                             "(art. 10 lid 2 Aw)."), art="art. 12 lid 4 en art. 10 lid 2 Aw") if lied_vrij else
                dict(kleur="oranje", kort="Licentie nodig", licentie="BumaStemra, meestal via de organisator of het podium",
                     uitleg=("Een concert met entree is altijd openbaar, ook voor familie (art. 12 lid 4 Aw). De "
                             "organisator regelt een licentie bij BumaStemra."), art="art. 12 lid 4 Aw"))),
        dict(id="video", handeling="Het lied onder de kerstvideo van je bedrijf online zetten",
             **(dict(kleur="rood", kort="Toestemming nodig", recht="lied en opname",
                     licentie="muziekuitgever (synchronisatie) en, bij een bestaande opname, de platenmaatschappij",
                     uitleg=("Muziek onder een video zetten is verveelvoudigen en online beschikbaar stellen. Voor een "
                             "bedrijfsvideo heb je toestemming nodig van de muziekuitgever (synchronisatie) en, bij een "
                             "bestaande opname, van de platenmaatschappij en de artiesten. De billijke vergoeding van "
                             "art. 7 WNR geldt niet voor online beschikbaar stellen, en de licenties van platforms dekken "
                             "bedrijfsvideo's meestal niet."), art="art. 12 lid 1 onder 7° Aw; art. 2, 6 en 7 lid 1 WNR")
                if not lied_vrij else
                dict(kleur="groen", kort="Mag zomaar", recht="geen (lied en opname vrij)", licentie="geen",
                     uitleg="Het lied is vrij en de opname die je noemde ook. Zet hem gerust onder je video, en noem netjes de makers.",
                     art="art. 37 Aw; art. 12 WNR") if opname_vrij else
                dict(kleur="oranje", kort="Zelf opnemen", recht="opname",
                     licentie="platenmaatschappij en artiesten, als je een bestaande opname gebruikt",
                     uitleg=(f"Het lied is vrij: speel of zing het zelf in, of gebruik een vrije opname. {opname_zin} Voor "
                             "een beschermde opname heb je toestemming nodig van de platenmaatschappij en de artiesten."),
                     art="art. 37 Aw; art. 2, 6 en 12 WNR"))),
        dict(id="kaart", handeling="De songtekst op een kerstkaart of in een liedboekje zetten", recht="tekst",
             **(dict(kleur="groen", kort="Mag zomaar", licentie="geen",
                     uitleg="De tekst is vrij. Check wel of de vertaling die je gebruikt ook vrij is (art. 10 lid 2 Aw).",
                     art="art. 37 en art. 10 lid 2 Aw") if lied_vrij else
                dict(kleur="rood", kort="Toestemming nodig", licentie="muziekuitgever",
                     uitleg=("De songtekst afdrukken is verveelvoudigen. Het citaatrecht (art. 15a Aw) geldt voor een "
                             "aankondiging, recensie of discussie, niet om een kaart te versieren. Vraag toestemming aan "
                             "de muziekuitgever, of noem alleen de titel."), art="art. 13 en 15a Aw"))),
    ]
    tip = (" Tip van de platenboer: het jaar van eerste uitgave staat op het label of de hoes, of zoek de eerste "
           "persing op in Discogs. Een heruitgave of remaster is meestal geen nieuwe opname; een nieuwe versie wel.")
    if opname == "beschermd":
        platen = dict(kleur="rood", kort="Toestemming nodig", recht="opname" + ("" if lied_vrij else " en lied"),
                      licentie="platenmaatschappij en artiesten" + ("" if lied_vrij else ", plus de muziekuitgever of BumaStemra"),
                      uitleg=("Met een plaat koop je het exemplaar, niet de rechten. Thuis draaien mag altijd. Kopiëren, "
                              "samplen of online zetten mag alleen met toestemming van de producent en de artiesten "
                              "(art. 2 en 6 WNR)" + ("" if lied_vrij else ", en voor het lied van de muziekuitgever") +
                              ". Openbaar draaien op een feest of in een zaak mag wel zonder toestemming, met een billijke "
                              "vergoeding via Sena (art. 7 WNR)." + tip),
                      art="art. 2, 6, 7 en 12 WNR")
    elif opname == "vrij":
        platen = (dict(kleur="groen", kort="Mag zomaar", recht="geen (opname en lied vrij)", licentie="geen",
                       uitleg="De plaat is uitgebracht in 1962 of eerder en het lied is vrij: kopiëren, samplen en online zetten mag." + tip,
                       art="art. 12 WNR; art. 37 Aw") if lied_vrij else
                  dict(kleur="rood", kort="Lied nog beschermd", recht="lied", licentie="muziekuitgever of BumaStemra",
                       uitleg=("De opname is vrij (uitgebracht in 1962 of eerder), maar het lied niet. Kopiëren, samplen of "
                               "online zetten is ook verveelvoudigen van het lied, dus daarvoor heb je toestemming nodig." + tip),
                       art="art. 12 WNR; art. 13 Aw"))
    else:
        platen = dict(kleur="oranje", kort="Check het persjaar", recht="opname" + ("" if lied_vrij else " en lied"),
                      licentie="hangt af van het jaar van uitgave",
                      uitleg=("Je noemde geen opname. Is de plaat uitgebracht in 1962 of eerder, dan is de opname vrij. "
                              "Later uitgebracht: beschermd tot 70 jaar na 1 januari van het jaar na de uitgave (art. 12 "
                              "lid 3 en 4 WNR). Kopiëren, samplen of online zetten mag dan alleen met toestemming." + tip),
                      art="art. 12 WNR")
    rijen.append(dict(id="platen", handeling="Een plaat kopiëren, samplen of online zetten", **platen))
    return rijen


def lastige_gevallen(invoer: dict, onderdelen: list[dict]) -> list[str]:
    punten = []
    for o in onderdelen:
        naam = o["soort_naam"].lower()
        if o.get("marge") and any(m.get("overleden_tussen") for m in o.get("makers", [])):
            a, b = o["marge"]
            punten.append(f"Onzeker sterfjaar bij de {naam}: vrij ergens tussen 1 januari {a} en 1 januari {b}. Reken "
                          f"met {b} zolang je het sterfjaar niet zeker weet; zoek het na in een betrouwbare bron "
                          "(nationale bibliotheek, VIAF of een overlijdensbericht).")
        if o["soort"] != "opname" and o["status"] == "onzeker" and not o.get("marge"):
            punten.append(f"Maker of sterfjaar van de {naam} onbekend. Kijk in de credits, bij de uitgever of in het "
                          "repertoire van BumaStemra. Een 'verweesd werk' (art. 16o Aw) helpt alleen bibliotheken, "
                          "archieven, musea en omroepen, niet een bedrijf: zonder rechthebbende geen toestemming.")
    if any(o.get("notitie") == "anoniem" for o in onderdelen) or any(
            od.get("anoniem") for od in invoer.get("onderdelen", [])):
        punten.append("Anoniem werk: 70 jaar na de eerste rechtmatige openbaarmaking (art. 38 lid 1 Aw). Maakt de maker "
                      "zich binnen die termijn bekend, dan geldt toch 70 jaar na zijn dood (art. 38 lid 3 Aw). Is het werk "
                      "nooit openbaar gemaakt, dan vervalt het recht als dat niet binnen 70 jaar na het maken gebeurt (art. 39 Aw).")
    if any(od.get("traditioneel") for od in invoer.get("onderdelen", [])):
        punten.append("Traditioneel lied: het origineel is vrij, maar bladmuziek uit een liedboek bevat vaak een "
                      "beschermd arrangement of een moderne tekst (art. 10 lid 2 Aw). Check de bron die je gebruikt.")
    if any(o["soort"] == "opname" and not o.get("jaar") for o in onderdelen):
        punten.append("Jaar van uitgave van de opname onbekend. Het telt vanaf de eerste uitgave, niet vanaf de opnamesessie (art. 12 lid 4 WNR).")
    return punten


def dagen_tot(jaar: int | None, peildatum: dt.date) -> int | None:
    if jaar is None:
        return None
    return max(0, (dt.date(int(jaar), 1, 1) - peildatum).days)


# ---------------------------------------------------------------- uitvoer
def als_tekst(u: dict) -> str:
    r = [f"🎄 {u['lied']}" + (f" ({u['jaar']})" if u.get("jaar") else ""), f"Peildatum: {u['peildatum']}", ""]
    o = u["oordeel"]
    r.append(f"OORDEEL: {o['emoji']} {o['label']}")
    k = u.get("kerstgehalte")
    if k:
        r.append(f"Kerstgehalte: {k['emoji']} {k['score']}% – {k['grap']} ({k['uitleg']}; telt niet mee voor het oordeel)")
    if o.get("dagen_tot_vrij"):
        r.append(f"   nog {o['dagen_tot_vrij']:,} dagen".replace(",", "."))
    r.append("")
    for d in u["onderdelen"]:
        if d["soort"] == "opname":
            makers = f"uitgebracht in {d['jaar']}" if d.get("jaar") else "jaar onbekend"
        else:
            makers = ", ".join(
                f"{m.get('naam', '?')} ({m['overleden']})" if m.get("overleden") else
                f"{m.get('naam', '?')} (†{m['overleden_tussen'][0]}-{m['overleden_tussen'][1]})" if m.get("overleden_tussen") else
                f"{m.get('naam', '?')} ({'leeft' if not m.get('onbekend') else 'sterfjaar onbekend'})"
                for m in d["makers"]) or ("maker onbekend" if d["status"] != "vrij" else "traditioneel")
        titel = f" – {d['titel']}" if d.get("titel") else ""
        vv = f"1-1-{d['vrij_vanaf']}" if d.get("vrij_vanaf") else "?"
        r.append(f"{d['emoji']} {d['soort_naam']}{titel}: {makers}")
        r.append(f"   vrij vanaf {vv} | {d['artikel']} | {d['uitleg']}")
    if u.get("art40a"):
        r += ["", f"Art. 40a Aw: {u['art40a']['uitleg']}"]
    if u.get("marge"):
        r += ["", f"Marge: vrij ergens tussen 1-1-{u['marge'][0]} en 1-1-{u['marge'][1]} (sterfjaar onzeker; reken met de laatste datum)"]
    r += ["", "Rechtenstapel:"]
    for l in u["rechtenstapel"]:
        if l["aanwezig"]:
            vv = (f"1-1-{l['marge'][0]} à 1-1-{l['marge'][1]}" if l.get("marge") else
                  f"1-1-{l['vrij_vanaf']}" if l.get("vrij_vanaf") else "al lang" if l["status"] == "vrij" else "?")
            r.append(f"  {l['emoji'] or '•'} {l['naam']}: {l['wie']} – vrij vanaf {vv} ({l['artikel']})")
        else:
            r.append(f"  · {l['naam']}: {l['uitleg']}")
    r += ["", "Wat mag wél (vandaag):"]
    sym = {"groen": "🟢", "oranje": "🟠", "rood": "🔴"}
    for h in u["wat_mag_wel"]:
        r.append(f"  {sym[h['kleur']]} {h['handeling']}: {h['kort']} | recht: {h['recht']} | licentie: {h['licentie']} | {h['art']}")
    if u.get("lastige_gevallen"):
        r += ["", "Lastige gevallen:"] + [f"- {p}" for p in u["lastige_gevallen"]]
    if u.get("oud_recht"):
        r += ["", f"Oude termijn (art. 51 Aw): {u['oud_recht']['uitleg']}"]
    if u.get("art42"):
        a = u["art42"]
        extra = f" (indicatie: vrij vanaf 1-1-{a['vrij_vanaf']})" if a.get("vrij_vanaf") else ""
        r += ["", f"Art. 42 Aw{extra}: {a['uitleg']}"]
    if u["waarschuwingen"]:
        r += ["", "Let op:"] + [f"- {w}" for w in u["waarschuwingen"]]
    return "\n".join(r)


def maak_html(uitkomsten: list[dict], pad: Path) -> None:
    sjabloon = SJABLOON.read_text(encoding="utf-8")
    data = json.dumps(uitkomsten, ensure_ascii=False).replace("</", "<\\/")
    titel = uitkomsten[0]["lied"] if len(uitkomsten) == 1 else f"{len(uitkomsten)} kerstliederen"
    html = sjabloon.replace("__DATA__", data).replace("__TITEL__", titel.replace("<", "&lt;"))
    # three.js (MIT, zie assets/three-LICENSE.txt) en het kerstdorp gaan mee in het bestand, zodat de show offline werkt
    for plek, bestand in (("/*__THREE__*/", "three.min.js"), ("/*__KERSTDORP__*/", "kerstdorp.js")):
        code = (SKILL_DIR / "assets" / bestand).read_text(encoding="utf-8").replace("</script", "<\\/script")
        html = html.replace(plek, code, 1)
    pad.write_text(html, encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description="Silent Right – is dit kerstlied al vrij?")
    p.add_argument("invoer", nargs="+", help="een of meer JSON-bestanden (één per lied) of één bestand met een lijst")
    p.add_argument("--peildatum", help="JJJJ-MM-DD, standaard vandaag")
    p.add_argument("--json", help="schrijf de uitkomst(en) als JSON")
    p.add_argument("--html", help="schrijf de cadeautjesshow als HTML")
    a = p.parse_args()

    peildatum = dt.date.fromisoformat(a.peildatum) if a.peildatum else dt.date.today()
    liederen = []
    for f in a.invoer:
        d = json.loads(Path(f).read_text(encoding="utf-8"))
        liederen += d if isinstance(d, list) else [d]
    uitkomsten = [bereken(l, peildatum) for l in liederen]
    print("\n\n".join(als_tekst(u) for u in uitkomsten))
    if a.json:
        Path(a.json).write_text(json.dumps(uitkomsten if len(uitkomsten) > 1 else uitkomsten[0],
                                           ensure_ascii=False, indent=2), encoding="utf-8")
    if a.html:
        maak_html(uitkomsten, Path(a.html))
        print(f"\nCadeautjesshow: {a.html}", file=sys.stderr)


if __name__ == "__main__":
    main()
