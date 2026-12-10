#!/usr/bin/env python3
"""Maak van een document + wijzigingen.json een Word-bestand met echte track changes.

Gebruik:
    python scripts/spuit_redline.py contract.docx wijzigingen.json --out contract-schoongespoten.docx

- Het origineel blijft ongewijzigd. De uitvoer is een kopie met revisies (w:ins/w:del)
  op naam van "Juridische hogedrukspuit" en bij elke wijziging een opmerking met de
  reden (de 'emmer vuilwater').
- Binnen een alinea wordt per woord vergeleken, zodat de redline laat zien wat er
  precies is weggespoten. De opmaak van bestaande tekst (vet, cursief) blijft behouden.
- Werkt ook met .txt/.md: die worden eerst omgezet naar een eenvoudig .docx.
- Alinea's met velden, voetnootverwijzingen, hyperlinks of bestaande revisies worden
  niet herschreven. Het voorstel komt dan als opmerking in de kantlijn, zodat er
  niets ongemerkt sneuvelt.
- Na afloop controleert het script dat 'alle wijzigingen accepteren' precies de
  nieuwe tekst oplevert.

Formaat van wijzigingen.json: zie references/wijzigingen-json.md.
"""
import argparse
import copy
import datetime as dt
import difflib
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from docbron import open_als_docx, genummerde_alineas, alinea_tekst  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

SOORTEN = {
    "wollig": "Wollig",
    "dubbelop": "Dubbelop",
    "dood-hout": "Dood hout",
    "verwijzing": "Verwijzing hersteld",
    "definitie": "Definitie",
    "wetsherhaling": "Herhaalt de wet",
    "b1": "Kärcher (B1)",
    "laten-staan": "Niet weggespoten",
    "let-op": "Let op",
}
TOEGESTAAN_IN_P = {qn("w:pPr"), qn("w:r"), qn("w:proofErr"), qn("w:bookmarkStart"),
                   qn("w:bookmarkEnd"), qn("w:permStart"), qn("w:permEnd")}
TOEGESTAAN_IN_R = {qn("w:rPr"), qn("w:t"), qn("w:tab"), qn("w:br"), qn("w:cr"),
                   qn("w:lastRenderedPageBreak"), qn("w:noBreakHyphen"), qn("w:softHyphen")}
TOKEN_RE = re.compile(r"\s+|\w+|[^\w\s]")


class Teller:
    def __init__(self, start):
        self.n = start

    def __call__(self):
        self.n += 1
        return str(self.n)


def norm(t):
    return re.sub(r"\s+", " ", (t or "")).strip()


def kan_herschrijven(p):
    for kind in p:
        if kind.tag not in TOEGESTAAN_IN_P:
            return False
        if kind.tag == qn("w:r"):
            for rk in kind:
                if rk.tag not in TOEGESTAAN_IN_R:
                    return False
    return True


def oude_runs(p):
    """[(tekst, rPr)] van de directe runs."""
    uit = []
    for r in p.findall(qn("w:r")):
        rpr = r.find(qn("w:rPr"))
        delen = []
        for el in r:
            if el.tag == qn("w:t"):
                delen.append(el.text or "")
            elif el.tag == qn("w:tab"):
                delen.append("\t")
            elif el.tag in (qn("w:br"), qn("w:cr")):
                delen.append("\n")
        uit.append(("".join(delen), rpr))
    return uit


def maak_run(tekst, rpr, verwijderd):
    r = OxmlElement("w:r")
    if rpr is not None:
        nieuw_rpr = copy.deepcopy(rpr)
        for oud in nieuw_rpr.findall(qn("w:ins")) + nieuw_rpr.findall(qn("w:del")):
            nieuw_rpr.remove(oud)
        r.append(nieuw_rpr)
    for stuk in re.split(r"(\t|\n)", tekst):
        if stuk == "":
            continue
        if stuk == "\t":
            r.append(OxmlElement("w:tab"))
        elif stuk == "\n":
            r.append(OxmlElement("w:br"))
        else:
            t = OxmlElement("w:delText" if verwijderd else "w:t")
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            t.text = stuk
            r.append(t)
    return r


def revisie(tag, rid, auteur, datum):
    el = OxmlElement(tag)
    el.set(qn("w:id"), rid())
    el.set(qn("w:author"), auteur)
    el.set(qn("w:date"), datum)
    return el


def stukken_oud(runs, a, b):
    """Splits oud tekstbereik [a,b) op runs: [(tekst, rPr)]."""
    uit, pos = [], 0
    for tekst, rpr in runs:
        s, e = pos, pos + len(tekst)
        lo, hi = max(a, s), min(b, e)
        if lo < hi:
            uit.append((tekst[lo - s:hi - s], rpr))
        pos = e
    return uit


def rpr_op(runs, pos):
    p0 = 0
    laatste = runs[0][1] if runs else None
    for tekst, rpr in runs:
        if p0 <= pos < p0 + len(tekst):
            return rpr
        if p0 + len(tekst) <= pos:
            laatste = rpr
        p0 += len(tekst)
    return laatste


def diff_blokken(oud, nieuw):
    """Woordniveau-diff als lijst (soort, oud_bereik, nieuwe_tekst), leesbaar samengevoegd."""
    to, tn = TOKEN_RE.findall(oud), TOKEN_RE.findall(nieuw)
    sm = difflib.SequenceMatcher(a=to, b=tn, autojunk=False)
    if sm.ratio() < 0.5:
        return [("vervang", (0, len(oud)), nieuw)]
    offs = [0]
    for t in to:
        offs.append(offs[-1] + len(t))
    blokken = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        bereik = (offs[i1], offs[i2])
        blokken.append(["gelijk" if op == "equal" else "vervang", bereik, "".join(tn[j1:j2]),
                        "".join(to[i1:i2])])
    # kleine gelijke stukjes tussen twee wijzigingen opslokken (leesbaarder)
    samengevoegd = []
    for i, blok in enumerate(blokken):
        klein = (blok[0] == "gelijk" and 0 < i < len(blokken) - 1
                 and len(re.findall(r"\w+", blok[3])) <= 2 and len(blok[3]) <= 16)
        if klein:
            blok = ["vervang", blok[1], blok[3], blok[3]]
        if samengevoegd and samengevoegd[-1][0] == "vervang" and blok[0] == "vervang":
            vorige = samengevoegd[-1]
            vorige[1] = (vorige[1][0], blok[1][1])
            vorige[2] += blok[2]
            vorige[3] += blok[3]
        else:
            samengevoegd.append(blok)
    return [(b[0], b[1], b[2]) for b in samengevoegd]


def herschrijf_alinea(p, nieuw, rid, auteur, datum):
    runs = oude_runs(p)
    oud = "".join(t for t, _ in runs)
    nieuwe_elementen = []
    for soort, (a, b), tekst in diff_blokken(oud, nieuw):
        if soort == "gelijk":
            for stuk, rpr in stukken_oud(runs, a, b):
                nieuwe_elementen.append(maak_run(stuk, rpr, False))
            continue
        if a < b:
            d = revisie("w:del", rid, auteur, datum)
            for stuk, rpr in stukken_oud(runs, a, b):
                d.append(maak_run(stuk, rpr, True))
            nieuwe_elementen.append(d)
        if tekst:
            ins = revisie("w:ins", rid, auteur, datum)
            ins.append(maak_run(tekst, rpr_op(runs, max(0, a - 1)), False))
            nieuwe_elementen.append(ins)
    for el in list(p):
        if el.tag in (qn("w:r"), qn("w:proofErr")):
            p.remove(el)
    for el in nieuwe_elementen:
        p.append(el)
    return nieuwe_elementen


def markeer_alineamerk(p, tag, rid, auteur, datum):
    ppr = p.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        p.insert(0, ppr)
    rpr = ppr.find(qn("w:rPr"))
    if rpr is None:
        rpr = OxmlElement("w:rPr")
        ppr.append(rpr)
    rpr.insert(0, revisie(tag, rid, auteur, datum))


def verwijder_alinea(p, rid, auteur, datum):
    runs = oude_runs(p)
    d = revisie("w:del", rid, auteur, datum)
    for tekst, rpr in runs:
        if tekst:
            d.append(maak_run(tekst, rpr, True))
    for el in list(p):
        if el.tag in (qn("w:r"), qn("w:proofErr")):
            p.remove(el)
    p.append(d)
    markeer_alineamerk(p, "w:del", rid, auteur, datum)
    return [d]


def voeg_alinea_in(na_p, tekst, rid, auteur, datum):
    nieuw = OxmlElement("w:p")
    ppr = na_p.find(qn("w:pPr"))
    if ppr is not None:
        nieuw_ppr = copy.deepcopy(ppr)
        for oud in nieuw_ppr.findall(qn("w:rPr")):
            nieuw_ppr.remove(oud)
        for oud in nieuw_ppr.findall(qn("w:sectPr")):
            nieuw_ppr.remove(oud)
        nieuw.append(nieuw_ppr)
    runs = oude_runs(na_p)
    rpr = next((r for t, r in runs if t.strip()), None)
    ins = revisie("w:ins", rid, auteur, datum)
    ins.append(maak_run(tekst, rpr, False))
    nieuw.append(ins)
    markeer_alineamerk(nieuw, "w:ins", rid, auteur, datum)
    na_p.addnext(nieuw)
    return nieuw, [ins]


def plak_opmerking(document, p, elementen, tekst, auteur):
    c = document.comments.add_comment(text=tekst, author=auteur, initials="JH")
    cid = str(c.comment_id)
    start = OxmlElement("w:commentRangeStart")
    start.set(qn("w:id"), cid)
    eind = OxmlElement("w:commentRangeEnd")
    eind.set(qn("w:id"), cid)
    ref_run = OxmlElement("w:r")
    ref = OxmlElement("w:commentReference")
    ref.set(qn("w:id"), cid)
    ref_run.append(ref)
    inhoud = [el for el in p if el.tag != qn("w:pPr")]
    eerste = elementen[0] if elementen else (inhoud[0] if inhoud else None)
    laatste = elementen[-1] if elementen else (inhoud[-1] if inhoud else None)
    if eerste is None:
        p.append(start)
        p.append(eind)
    else:
        eerste.addprevious(start)
        laatste.addnext(eind)
    eind.addnext(ref_run)


def opmerkingstekst(w):
    label = SOORTEN.get(w.get("soort", ""), w.get("soort", "Wijziging").capitalize())
    toel = (w.get("toelichting") or w.get("opmerking") or "").strip()
    return f"{label}: {toel}" if toel else label


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("document")
    ap.add_argument("wijzigingen")
    ap.add_argument("--out", required=True)
    ap.add_argument("--auteur", default="Juridische hogedrukspuit")
    args = ap.parse_args()

    data = json.loads(Path(args.wijzigingen).read_text(encoding="utf-8"))
    wijzigingen = data["wijzigingen"] if isinstance(data, dict) else data
    auteur = (data.get("auteur") if isinstance(data, dict) else None) or args.auteur
    document, _ = open_als_docx(args.document, Path(args.out).resolve().parent)
    alineas = {a["nr"]: a for a in genummerde_alineas(document)}
    datum = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")
    rid = Teller(9000)

    fouten, als_opmerking, verwacht = [], [], {}
    gezien = set()
    stats = Counter()
    woorden_weg = woorden_bij = 0

    for i, w in enumerate(wijzigingen, start=1):
        soort = w.get("soort", "")
        if "na" in w:
            nr = int(w["na"])
            if nr not in alineas:
                fouten.append(f"wijziging {i}: alinea p{nr} bestaat niet")
                continue
            p_na = alineas[nr]["element"]
            # meerdere invoegingen na dezelfde alinea: achter de vorige invoeging plaatsen
            anker = w.get("_anker") or p_na
            nieuw_p, els = voeg_alinea_in(anker, w["nieuw"], rid, auteur, datum)
            for latere in wijzigingen[i:]:
                if latere.get("na") == nr:
                    latere["_anker"] = nieuw_p
            plak_opmerking(document, nieuw_p, els, opmerkingstekst(w), auteur)
            verwacht[id(nieuw_p)] = (nieuw_p, w["nieuw"], f"na p{nr}")
            stats[soort] += 1
            woorden_bij += len(re.findall(r"\w+", w["nieuw"]))
            continue

        nr = int(w["p"])
        if nr not in alineas:
            fouten.append(f"wijziging {i}: alinea p{nr} bestaat niet")
            continue
        if nr in gezien:
            fouten.append(f"wijziging {i}: alinea p{nr} komt twee keer voor; voeg ze samen")
            continue
        gezien.add(nr)
        p = alineas[nr]["element"]
        oud = alinea_tekst(p)
        if w.get("oud") is not None and norm(w["oud"]) != norm(oud):
            fouten.append(f"wijziging {i}: tekst van p{nr} klopt niet met 'oud' (verkeerd alineanummer?)\n"
                          f"   document: {oud[:90]!r}\n   json:     {w['oud'][:90]!r}")
            continue

        if "nieuw" not in w or w.get("soort") == "laten-staan":
            plak_opmerking(document, p, [], opmerkingstekst(w), auteur)
            stats["laten-staan" if soort == "laten-staan" else (soort or "opmerking")] += 1
            continue

        nieuw = w["nieuw"]
        if norm(nieuw) == norm(oud):
            fouten.append(f"wijziging {i}: p{nr} is niet veranderd")
            continue
        if not kan_herschrijven(p):
            tekst = (opmerkingstekst(w) + "\n\nVoorstel (niet automatisch doorgevoerd, de alinea bevat "
                     "velden, voetnoten, links of eerdere revisies):\n" + (nieuw or "[alinea schrappen]"))
            plak_opmerking(document, p, [], tekst, auteur)
            als_opmerking.append(nr)
            stats[soort] += 1
            continue
        if nieuw.strip() == "":
            els = verwijder_alinea(p, rid, auteur, datum)
        else:
            els = herschrijf_alinea(p, nieuw, rid, auteur, datum)
        plak_opmerking(document, p, els, opmerkingstekst(w), auteur)
        verwacht[id(p)] = (p, nieuw, f"p{nr}")
        stats[soort] += 1
        woorden_weg += len(re.findall(r"\w+", oud))
        woorden_bij += len(re.findall(r"\w+", nieuw))

    if fouten:
        print("FOUTEN – niets opgeslagen:\n- " + "\n- ".join(fouten), file=sys.stderr)
        sys.exit(1)

    # controle: accepteren van alles levert precies de nieuwe tekst op
    afwijkingen = []
    for p, nieuw, label in verwacht.values():
        if norm(alinea_tekst(p)) != norm(nieuw):
            afwijkingen.append(f"{label}: verwacht {norm(nieuw)[:60]!r}, kreeg {norm(alinea_tekst(p))[:60]!r}")
    if afwijkingen:
        print("CONTROLE MISLUKT:\n- " + "\n- ".join(afwijkingen), file=sys.stderr)
        sys.exit(2)

    # track changes aanzetten, zodat verdere bewerkingen ook zichtbaar blijven
    settings = document.settings.element
    if settings.find(qn("w:trackRevisions")) is None:
        settings.insert(0, OxmlElement("w:trackRevisions"))

    document.save(args.out)
    print(f"Opgeslagen: {args.out}")
    print(f"Emmer vuilwater: {sum(stats.values())} ingrepen, ~{woorden_weg - woorden_bij} woorden netto weggespoten")
    for soort, n in stats.most_common():
        print(f"  {SOORTEN.get(soort, soort):<22}{n}")
    if als_opmerking:
        print("Als opmerking (niet automatisch doorgevoerd): " + ", ".join(f"p{n}" for n in als_opmerking))
    print("Controle: 'alle wijzigingen accepteren' geeft precies de nieuwe tekst. ✔")


if __name__ == "__main__":
    main()
