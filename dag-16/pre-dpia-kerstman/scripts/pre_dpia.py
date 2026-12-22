#!/usr/bin/env python3
"""Pre-DPIA voor een kerstcadeau, met de Kerstman als schakel in de keten.

Past de regels uit references/regels.json toe op de antwoorden en geeft:
- een leesbaar rapport (standaard),
- de uitkomst als JSON (--json),
- of de pre-DPIA-kaart als HTML (--uit, samen met --tekst).

Voorbeelden:
  python scripts/pre_dpia.py --cadeau "AI-knuffel" --merkt zegt_doet --doet ai cloud \\
      --voor kind --weet lettertjes --kerstman rapport
  python scripts/pre_dpia.py --cadeau "Boek" --merkt niets
  python scripts/pre_dpia.py ... --tekst tekst.json --uit pre-dpia-kerstman.html
"""
import argparse
import json
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
SKILL = HIER.parent
REGELS = SKILL / "references" / "regels.json"
SJABLOON = SKILL / "assets" / "pre-dpia-kaart.html"
PLAATSHOUDER = "/*__PREDPIA_DATA__*/null"

ERNST = {"laag": 0, "gemiddeld": 1, "hoog": 2, "zeer hoog": 3}
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]")


def fout(msg):
    print(f"Fout: {msg}", file=sys.stderr)
    sys.exit(2)


# ---------------------------------------------------------------- antwoorden

def normaliseer(regels, a):
    """Maakt van de ruwe antwoorden een vaste set, met de zwaarste lezing bij 'onbekend'."""
    v = regels["vragen"]
    notities = []
    merkt = [m for m in (a["merkt"] or []) if m != "onbekend"]
    if not merkt:
        fout("geef bij --merkt minstens één keuze (of 'niets')")
    if "niets" in merkt and len(merkt) > 1:
        fout("'niets' bij --merkt gaat niet samen met andere keuzes")
    for m in merkt:
        if m not in v["merkt"]["opties"]:
            fout(f"onbekende keuze bij --merkt: {m}")

    doet = [d for d in (a["doet"] or []) if d != "onbekend"]
    for d in doet:
        if d not in v["doet"]["opties"]:
            fout(f"onbekende keuze bij --doet: {d}")
    if merkt != ["niets"] and not doet:
        doet = list(v["doet"]["onbekend"])
        notities.append("Niet bekend wat het cadeau ermee doet: we nemen aan dat het naar een app of de cloud gaat.")
    if "lokaal" in doet and ({"cloud", "online"} & set(doet)):
        doet.remove("lokaal")
        notities.append("'Blijft op het cadeau' gaat niet samen met een app, cloud of online praten: die laatste tellen.")

    def een(naam):
        w = a.get(naam)
        if w in (None, "onbekend"):
            return v[naam]["onbekend"]
        if w not in v[naam]["opties"]:
            fout(f"onbekende keuze bij --{naam}: {w}")
        return w

    ant = {
        "cadeau": (a.get("cadeau") or "").strip() or "het cadeau",
        "merkt": merkt,
        "doet": doet,
        "voor": een("voor"),
        "weet": een("weet"),
        "kerstman": een("kerstman"),
        "biometrie": een("biometrie"),
        "lichaam": een("lichaam"),
    }
    if merkt != ["niets"] and "ai" in ant["doet"] and not ({"cloud", "lokaal"} & set(ant["doet"])):
        notities.append("AI zonder 'blijft op het cadeau': we nemen aan dat de AI bij de fabrikant draait.")
    if ant["kerstman"] == "inlog" and "cloud" not in ant["doet"]:
        ant["doet"] = [d for d in ant["doet"] if d != "lokaal"] + ["cloud"]
        notities.append("Een inlog betekent een app of account: dat telt als 'naar een app of de cloud'.")
    return ant, notities


def kenmerken(ant):
    m, d = set(ant["merkt"]), set(ant["doet"])
    k = {
        "niets": m == {"niets"},
        "zegt_doet": "zegt_doet" in m,
        "herkennen": "wie_voelt" in m and ant["biometrie"] in ("gezicht", "vingerafdruk", "herkennen", "beide"),
        "emotie": "wie_voelt" in m and ant["biometrie"] in ("emotie", "beide"),
        "gezondheid": "lichaam_plek" in m and ant["lichaam"] in ("gezondheid", "beide"),
        "locatie": "lichaam_plek" in m and ant["lichaam"] in ("locatie", "beide"),
        "ai": "ai" in d,
        "cloud": "cloud" in d,
        "online": "online" in d,
        "lokaal": "lokaal" in d and not ({"cloud", "online"} & d),
        "kwetsbaar": ant["voor"] in ("kind", "oma"),
        "weet_nee": ant["weet"] == "nee",
        "weet_lettertjes": ant["weet"] == "lettertjes",
        "inlog": ant["kerstman"] == "inlog",
        "rapport": ant["kerstman"] == "rapport",
    }
    k["verlaat"] = (not k["lokaal"]) or ant["kerstman"] != "klaar"
    k["verwerkt"] = (not k["niets"]) and k["verlaat"]
    return k


def past(als, k):
    if not als:
        return True
    return any(all(k.get(key) == val for key, val in optie.items()) for optie in als)


def vul(tekst, ont):
    return (tekst.replace("{ontvanger}", ont["lang"]).replace("{Ontvanger}", ont["Lang"])
            .replace("{ontvanger_kort}", ont["kort"]))


# ---------------------------------------------------------------- toets

def oordeel(aantal, ap):
    crit = f"voldoet aan {aantal} van de 9 EDPB-criteria (vanaf twee is een DPIA in de regel verplicht)"
    if ap or aantal >= 2:
        if ap:
            lijst = ", ".join(f"nr. {a['nr']} {a['naam'].lower()}" for a in ap)
            zin = f"de keten staat op de AP-lijst ({lijst})" + (f" en {crit}" if aantal >= 2 else "")
        else:
            zin = f"de keten {crit}"
        return "verplicht", "DPIA verplicht: " + zin + "."
    if aantal == 1:
        return "aanbevolen", "DPIA aanbevolen: één EDPB-criterium. Niet verplicht, wel verstandig."
    return "niet_verplicht", "DPIA niet verplicht. Vrijwillig doen kan altijd."


def toets(regels, ant):
    """De kern: geeft uitkomst, criteria, AP-lijst en risico's voor één set antwoorden."""
    k = kenmerken(ant)
    ont = regels["ontvanger"][ant["voor"]]
    if not k["verwerkt"]:
        soort = "niets" if k["niets"] else "lokaal"
        return {"verwerkt": False, "soort": soort,
                "uitkomst": "inpakken" if soort == "niets" else "niet_verplicht",
                "onderbouwing": vul(regels["geen_verwerking"][soort], ont),
                "criteria": [], "aantal_criteria": 0, "ap": [], "risicos": [], "kenmerken": k}

    criteria = []
    for c in regels["criteria"]:
        ja = past(c["als"], k)
        if c["id"] == "kwetsbaar" and ja:
            uitleg = c["ja_oma"] if ant["voor"] == "oma" else c["ja_kind"]
        elif ja and "delen" in c:
            frag = [vul(f, ont) for key, f in c["delen"].items() if k[key]]
            uitleg = c["ja"].replace("{delen}", zin_lijst(frag))
        else:
            uitleg = c["ja"] if ja else c["nee"]
        criteria.append({"id": c["id"], "naam": c["naam"], "geraakt": ja, "uitleg": vul(uitleg, ont)})
    aantal = sum(c["geraakt"] for c in criteria)
    ap = [{"nr": a["nr"], "naam": a["naam"], "waarom": vul(a["waarom"], ont)}
          for a in regels["ap_lijst"] if past(a["als"], k)]
    uitkomst, onderbouwing = oordeel(aantal, ap)

    risicos = []
    for i, r in enumerate(regels["risicos"]):
        if not past(r["als"], k):
            continue
        ernst = r.get("ernst_kwetsbaar", r["ernst"]) if k["kwetsbaar"] else r["ernst"]
        signaal = vul(r["signaal"], ont)
        if r.get("extra_kind") and ant["voor"] == "kind":
            signaal += " " + r["extra_kind"]
        risicos.append({"id": r["id"], "bron": r["bron"], "naam": r["naam"], "ernst": ernst,
                        "signaal": signaal, "maatregel": vul(r["maatregel"], ont),
                        "_volgorde": i})
    return {"verwerkt": True, "soort": "verwerkt", "uitkomst": uitkomst, "onderbouwing": onderbouwing,
            "criteria": criteria, "aantal_criteria": aantal, "ap": ap, "risicos": risicos, "kenmerken": k}


def grootste(risicos, n=3):
    """Hooguit n risico's, zwaarste eerst. Zit er een Kerstman-risico bij dat buiten de top valt,
    dan schuift het zwaarste daarvan in, zodat zichtbaar blijft wat de Kerstman toevoegt."""
    srt = sorted(risicos, key=lambda r: (-ERNST[r["ernst"]], r["_volgorde"]))
    top = srt[:n]
    if not any(r["bron"] == "kerstman" for r in top):
        kerst = next((r for r in srt if r["bron"] == "kerstman"), None)
        if kerst and top:
            top = top[:-1] + [kerst]
    return top


# ---------------------------------------------------------------- keten en analyse

def keten_en_analyse(regels, ant, k):
    ont = regels["ontvanger"][ant["voor"]]
    kt = regels["keten"]
    stappen = [vul(kt["ontvanger"], ont), ant["cadeau"]]
    if not k["niets"]:
        if k["lokaal"] and ant["kerstman"] == "klaar":
            stappen.append(kt["lokaal"])
        else:
            if k["cloud"]:
                stappen.append(kt["cloud"])
            elif k["ai"] and not k["lokaal"]:
                stappen.append(kt["ai"])
            if k["online"]:
                stappen.append(kt["online"])
            if ant["kerstman"] in ("inlog", "rapport"):
                stappen.append(kt[ant["kerstman"]])

    an = regels["analyse"]
    if k["niets"]:
        merkt = vul(an["niets"], ont)
        heen = "Nergens: er zijn geen persoonsgegevens."
        kerst = an["kerstman"]["klaar"]
    else:
        sleutel = {"herkennen": ant["biometrie"] if ant["biometrie"] in ("gezicht", "vingerafdruk") else "herkennen"}
        delen = [vul(an["merkt"][sleutel.get(x, x)], ont)
                 for x in ("zegt_doet", "herkennen", "emotie", "gezondheid", "locatie") if k[x]]
        merkt = hoofd(zin_lijst(delen)) + "."
        if k["lokaal"] and ant["kerstman"] == "klaar":
            heen = an["heen"]["lokaal"]
        else:
            h = []
            if k["cloud"]:
                h.append(an["heen"]["cloud"])
            elif k["ai"] and not k["lokaal"]:
                h.append(an["heen"]["ai"])
            if k["online"]:
                h.append(an["heen"]["online"])
            if ant["kerstman"] in ("inlog", "rapport"):
                h.append("naar de Kerstman")
            heen = (hoofd(zin_lijst(h)) + ".") if h else an["heen"]["lokaal"]
        kerst = an["kerstman"][ant["kerstman"]]
    return stappen, {"merkt": merkt, "heen": heen, "kerstman": kerst}


def hoofd(s):
    return s[:1].upper() + s[1:]


def zin_lijst(delen):
    if len(delen) <= 1:
        return "".join(delen)
    return ", ".join(delen[:-1]) + " en " + delen[-1]


# ---------------------------------------------------------------- wat als

def scenarios(regels, ant, k):
    """Eén ding anders: wat doet dat met de uitkomst? Vooraf berekend, zodat de kaart klopt met de regels."""
    uit = []
    b = toets(regels, ant)
    basis = (b["uitkomst"], b["aantal_criteria"], [a["nr"] for a in b["ap"]])

    def maak(label, wijzig):
        nieuw = json.loads(json.dumps(ant))
        wijzig(nieuw)
        if nieuw["kerstman"] == "inlog" and "cloud" not in nieuw["doet"]:
            nieuw["doet"] = [d for d in nieuw["doet"] if d != "lokaal"] + ["cloud"]
        t = toets(regels, nieuw)
        if (t["uitkomst"], t["aantal_criteria"], [a["nr"] for a in t["ap"]]) == basis:
            return
        uit.append({"label": label, "uitkomst": t["uitkomst"], "aantal_criteria": t["aantal_criteria"],
                    "ap": [a["nr"] for a in t["ap"]], "verwerkt": t["verwerkt"],
                    "kort": regels["kort_geen"].get(t["soort"], "")})

    if k["niets"]:
        def met_app(n):
            n["merkt"] = ["zegt_doet"]; n["doet"] = ["cloud"]
            n["kerstman"] = "klaar"; n["weet"] = "lettertjes"
        maak("Als het ook luistert en een app heeft", met_app)
        def met_locatie(n):
            n["merkt"] = ["lichaam_plek"]; n["lichaam"] = "locatie"; n["doet"] = ["cloud"]
            n["kerstman"] = "klaar"; n["weet"] = "ja"
        maak("Als het bijhoudt waar je bent, via een app", met_locatie)
        return uit

    if ant["kerstman"] != "klaar":
        maak("Als de Kerstman enkel inpakt", lambda n: n.update(kerstman="klaar"))
    if ant["weet"] != "ja":
        maak("Als het groot op de doos staat", lambda n: n.update(weet="ja"))
    if ant["voor"] != "volwassene":
        maak("Als het voor een volwassene is", lambda n: n.update(voor="volwassene"))
    if len(ant["merkt"]) > 1:
        for m in ant["merkt"]:
            kort = {"zegt_doet": "Als het geen microfoon of camera heeft",
                    "wie_voelt": "Als het niemand herkent en geen emotie leest",
                    "lichaam_plek": "Als het geen lichaam of locatie bijhoudt"}[m]
            maak(kort,
                 lambda n, m=m: n.update(merkt=[x for x in n["merkt"] if x != m]))
    if not k["lokaal"] or ant["kerstman"] != "klaar":
        maak("Als alles op het cadeau blijft",
             lambda n: n.update(doet=[d for d in n["doet"] if d == "ai"] + ["lokaal"], kerstman="klaar"))
    if k["lokaal"]:
        maak("Als het toch naar een app of de cloud gaat",
             lambda n: n.update(doet=[d for d in n["doet"] if d != "lokaal"] + ["cloud"]))
    maak("Als het niets opmerkt", lambda n: n.update(merkt=["niets"]))
    return uit


# ---------------------------------------------------------------- alles samen

def twijfelt(regels, a, uitkomst):
    """Twijfel: het oordeel hangt af van een 'weet ik niet'. We rekenen dan ook met de lichtste lezing."""
    if uitkomst == "aanbevolen":
        return True
    licht = dict(a)
    doet = [d for d in (a.get("doet") or []) if d != "onbekend"]
    if not doet:
        licht["doet"] = ["lokaal"]
    if a.get("kerstman") in (None, "onbekend"):
        licht["kerstman"] = "klaar"
    if licht == a:
        return False
    ant, _ = normaliseer(regels, licht)
    return toets(regels, ant)["uitkomst"] != uitkomst


def bereken(regels, ant, notities, ruw=None):
    t = toets(regels, ant)
    k = t["kenmerken"]
    stappen, analyse = keten_en_analyse(regels, ant, k)
    top = grootste(t["risicos"]) if t["verwerkt"] else []
    for r in top:
        r["ernst_label"] = "mogelijk " + r["ernst"]
        r.pop("_volgorde", None)
    ont = regels["ontvanger"][ant["voor"]]
    labels = regels["vragen"]
    getoetst = []
    if not k["niets"]:
        getoetst = [
            labels["voor"]["opties"][ant["voor"]],
            vul(labels["kerstman"]["opties"][ant["kerstman"]], ont),
        ]
    return {
        "antwoorden": ant,
        "notities": notities,
        "getoetst": getoetst,
        "keten": stappen,
        "analyse": analyse,
        "verwerkt": t["verwerkt"],
        "soort": t["soort"],
        "uitkomst": t["uitkomst"],
        "twijfel": twijfelt(regels, ruw, t["uitkomst"]) if ruw else t["uitkomst"] == "aanbevolen",
        "twijfel_tekst": regels["twijfel"],
        "gezicht_alt": regels["gezicht"]["alt"],
        "uitkomst_tekst": regels["uitkomst_teksten"][t["uitkomst"]],
        "onderbouwing": t["onderbouwing"],
        "criteria": t["criteria"],
        "aantal_criteria": t["aantal_criteria"],
        "ap": t["ap"],
        "risicos": top,
        "wat_als": scenarios(regels, ant, k),
        "grens": regels["grens"]["verwerkt" if t["verwerkt"] else "geen"],
        "uitgangspunt": regels["uitgangspunt"],
        "disclaimer": regels["disclaimer"],
        "huishoudelijk": regels["huishoudelijk"],
        "toets_intro": regels["toets_intro"],
        "geen_dpia": regels["geen_dpia"],
        "uitkomst_teksten": regels["uitkomst_teksten"],
        "kort": regels["kort_geen"].get(t["soort"], ""),
    }


def check_tekst(t):
    for k in ["titel", "kerstoordeel", "omschrijving"]:
        if not isinstance(t.get(k), str) or not t[k].strip():
            fout(f"tekst.json mist '{k}'")
    for k, n in {"titel": 70, "kerstoordeel": 160, "omschrijving": 220}.items():
        if len(t[k]) > n:
            fout(f"'{k}' is te lang ({len(t[k])} tekens, max {n})")
    for k, v in t.items():
        if isinstance(v, str) and EMOJI.search(v):
            fout(f"'{k}' bevat een emoji; de kaart doet het zonder")
    if t["titel"].count("*") not in (0, 2):
        fout("titel: hooguit één accentwoord tussen *sterretjes*")
    return {k: t[k] for k in ["titel", "kerstoordeel", "omschrijving"]}


GETAL = {"nul": 0, "een": 1, "één": 1, "twee": 2, "drie": 3, "vier": 4, "vijf": 5,
         "zes": 6, "zeven": 7, "acht": 8, "negen": 9}


def check_getallen(t, r):
    """Een kersttekst mag geen ander aantal criteria noemen dan het script."""
    for veld in ("titel", "kerstoordeel"):
        for m in re.finditer(r"(\w+) van de (?:9|negen)\b", t[veld].lower()):
            w = m.group(1)
            n = int(w) if w.isdigit() else GETAL.get(w)
            if n is not None and n != r["aantal_criteria"]:
                fout(f"'{veld}' noemt {w} van de negen criteria, maar het zijn er {r['aantal_criteria']}")


def rapport(r):
    out = []
    w = out.append
    a = r["antwoorden"]
    w(f"CADEAU: {a['cadeau']}")
    for n in r["notities"]:
        w(f"Let op: {n}")
    w("Keten: " + " -> ".join(r["keten"]))
    w(f"  Welke gegevens: {r['analyse']['merkt']}")
    w(f"  Waar ze heen gaan: {r['analyse']['heen']}")
    w(f"  Wat de Kerstman toevoegt: {r['analyse']['kerstman']}")
    w("")
    w(f"UITKOMST: {r['uitkomst_tekst']}")
    if r.get("twijfel"):
        w(r["twijfel_tekst"])
    w(r["onderbouwing"])
    if r["verwerkt"]:
        w(f"EDPB-criteria: {r['aantal_criteria']} van 9")
        for c in r["criteria"]:
            w(f"  [{'x' if c['geraakt'] else ' '}] {c['naam']}: {c['uitleg']}")
        w("AP-lijst: " + (", ".join(f"nr. {x['nr']} {x['naam']}" for x in r["ap"]) or "geen match"))
        w("")
        w("MOGELIJKE RISICO'S (de ernst is steeds 'mogelijk'):")
        for x in r["risicos"]:
            bron = "door de Kerstman (die hier zichzelf beoordeelt)" if x["bron"] == "kerstman" else "door het cadeau"
            w(f"- {x['naam']} [{x['ernst_label']}, {bron}]")
            w(f"    {x['signaal']}")
            w(f"    Mogelijke maatregel: {x['maatregel']}")
    w("")
    w("WAT ALS:")
    w(r["grens"])
    for s in r["wat_als"]:
        ap = (", AP-lijst nr. " + ", ".join(map(str, s["ap"]))) if s["ap"] else ""
        crit = f" ({s['aantal_criteria']} van 9 criteria{ap})" if s["verwerkt"] else ""
        w(f"- {s['label']}: {r['uitkomst_teksten'][s['uitkomst']]}{crit}")
    w("")
    w("DISCLAIMER (altijd noemen):")
    w(r["disclaimer"])
    w(r["huishoudelijk"])
    if r["verwerkt"]:
        w(r["uitgangspunt"])
    w(r["geen_dpia"])
    return "\n".join(out)


def main():
    regels = json.loads(REGELS.read_text(encoding="utf-8"))
    v = regels["vragen"]
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cadeau", required=True, help=v["cadeau"])
    p.add_argument("--merkt", nargs="+", required=True, help=v["merkt"]["vraag"] + " " + ", ".join(v["merkt"]["opties"]))
    p.add_argument("--doet", nargs="*", default=[], help=v["doet"]["vraag"] + " " + ", ".join(v["doet"]["opties"]))
    for naam in ["voor", "weet", "kerstman", "biometrie", "lichaam"]:
        p.add_argument("--" + naam, default="onbekend", help=", ".join(v[naam]["opties"]) + " of onbekend")
    p.add_argument("--json", action="store_true", help="uitkomst als JSON")
    p.add_argument("--tekst", help="JSON met titel, kerstoordeel en omschrijving")
    p.add_argument("--uit", help="schrijf de pre-DPIA-kaart (HTML) naar dit pad")
    a = vars(p.parse_args())

    ant, notities = normaliseer(regels, a)
    r = bereken(regels, ant, notities, a)
    r["gezicht"] = "twijfel" if r["twijfel"] else regels["gezicht"][r["uitkomst"]]

    if a["uit"]:
        if not a["tekst"]:
            fout("--uit vraagt ook --tekst")
        r["tekst"] = check_tekst(json.loads(Path(a["tekst"]).read_text(encoding="utf-8")))
        check_getallen(r["tekst"], r)
        sjabloon = SJABLOON.read_text(encoding="utf-8")
        if PLAATSHOUDER not in sjabloon:
            fout("plaatshouder niet gevonden in het sjabloon")
        data = json.dumps(r, ensure_ascii=False).replace("</", "<\\/")
        Path(a["uit"]).write_text(sjabloon.replace(PLAATSHOUDER, data), encoding="utf-8")
        print(f"Kaart geschreven: {a['uit']}")
    elif a["json"]:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(rapport(r))


if __name__ == "__main__":
    main()
