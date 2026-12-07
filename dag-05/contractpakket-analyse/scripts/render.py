"""Maakt van analyse.json een dashboard (HTML) en/of een rapport (PDF).

Gebruik: python render.py analyse.json --uit <map> [--formaat dashboard|pdf|beide] [--vorige oud.json]

Draai eerst verify_citations.py --write en compare.py --write: dit script leest
"berekend" en de verificatiestatus van de citaten. Beide uitvoervormen komen uit
dezelfde HTML-opbouw, zodat ze inhoudelijk nooit van elkaar afwijken.
"""
import json
import sys
from collections import defaultdict
from html import escape as e
from pathlib import Path

from common import ERNST, ONDERWERPEN, TYPES, getal, label, laad

HIER = Path(__file__).resolve().parent
TYPEVOLGORDE = list(TYPES)
DISCLAIMER = ("Deze analyse is opgesteld met hulp van AI en ondersteunt de beoordeling door een jurist. "
              "Elk citaat is automatisch tegen de brontekst gecontroleerd; de juridische duiding vraagt om menselijke toetsing.")


def badge(tekst, kleur):
    return f'<span class="badge b-{kleur}">{e(tekst)}</span>'


def sorteer(bev):
    return sorted(bev, key=lambda f: (ERNST.get(f.get("ernst"), 9), TYPEVOLGORDE.index(f["type"]) if f["type"] in TYPEVOLGORDE else 99, f["id"]))


class Rapport:
    def __init__(self, a, pdf, vorige=None):
        self.a, self.pdf, self.vorige = a, pdf, vorige
        self.docs = {d["id"]: d for d in a["documenten"]}
        self.bep = {b["id"]: b for b in a["bepalingen"]}
        self.ber = a.get("berekend") or sys.exit("Geen 'berekend' in analyse.json: draai eerst compare.py --write")
        self.bev = sorteer(a.get("bevindingen", []))
        self.rel = {r["id"]: r for r in a["relaties"]}
        self.per_kandidaat = {k: f for f in self.bev for k in f.get("kandidaten", [])}

    # bouwstenen -------------------------------------------------------
    def citaat(self, c, kop=None):
        d = self.docs.get(c["document"], {})
        vink = {True: '<span class="ok-vink" title="Letterlijk teruggevonden">&#10003;</span>',
                False: '<span class="niet-ok" title="Niet teruggevonden in de bron">niet geverifieerd</span>'}.get(c.get("geverifieerd"), "")
        bron = f'{e(d.get("titel", c["document"]))} · {e(c.get("vindplaats", ""))} {vink}'
        waarde = f'<div><b>{e(kop)}</b></div>' if kop else ""
        return f'<div class="citaat"><div class="bron">{bron}</div>{waarde}<q>{e(c["citaat"])}</q></div>'

    def partij_kort(self, naam):
        return naam.replace(" B.V.", "").replace(" Hosting GmbH", "").replace("Gemeente ", "Gem. ")

    # secties ---------------------------------------------------------
    def kop(self):
        dos = self.a["dossier"]
        n_docs = len(self.docs)
        meta = f'Perspectief: {e(dos.get("perspectief_partij", ""))} · {n_docs} documenten · {e(dos.get("datum", ""))}'
        kop = f'<div class="kop"><div class="label">Contractpakketanalyse</div><h1>{e(dos["naam"])}</h1><div class="meta">{meta}</div></div>'
        if self.pdf:
            return (f'<section class="omslag">{kop}<div class="onder"><p class="proza">{e(dos.get("toelichting", ""))}</p>'
                    f'<p class="klein" style="margin-top:24px">{e(DISCLAIMER)}</p></div></section>'
                    f'<span class="dossiernaam" style="display:none">{e(dos["naam"])}</span>')
        return kop

    def cijfers(self):
        tel = defaultdict(int)
        for f in self.bev:
            tel[f["type"]] += 1
        wij = self.a["dossier"].get("perspectief_partij")
        bloot = self.ber.get("blootstelling", {}).get(wij, 0)
        items = [
            (tel["conflict_onopgelost"], "Onopgeloste conflicten", "rood"),
            (tel["ketengat"], "Ketengaten", "rood"),
            (tel["hiaat"] + tel["verwijzing"] + tel["definitie"], "Hiaten, definities en ontbrekende stukken", "oker"),
            (f"€ {getal(bloot)}", f"Ongedekte aansprakelijkheid {self.partij_kort(wij or '')}", ""),
        ]
        return '<div class="cijfers">' + "".join(
            f'<div class="cijfer {k}"><div class="n">{n}</div><div class="t">{e(t)}</div></div>' for n, t, k in items) + "</div>"

    def samenvatting(self):
        vm = viewmodel(self.a)
        k = self.a.get("managementsamenvatting", {})
        wij = vm["dossier"]["wij"]
        strook = ""
        for i, p in enumerate(vm["partijen"]):
            if i:
                l = vm["links"][i - 1]
                n = sum(1 for t in vm["taken"] if t["groep"] != "kennis" and l["idx"] in t["links"])
                strook += f'<div class="schakel{" gat" if n else ""}"><span>{n} taken</span></div>' if n else '<div class="schakel"><span>sluit aan</span></div>'
            kort = p.replace(" B.V.", "").replace(" Hosting GmbH", "").replace("Gemeente ", "")
            strook += f'<div class="spartij{" wij" if p == wij else ""}">{e(kort)}</div>'
        c = vm["cijfers"]
        nu = [t for t in vm["taken"] if t["groep"] == "nu"][:3]
        eerst = "".join(f'<tr><td><b>{e(t["actie"])}</b><br><span class="proza">{e(t["samenvatting"])}</span></td><td class="klein" style="white-space:nowrap">{e(t["wederpartij"])}</td></tr>' for t in nu)
        acties = "".join(f'<tr><td class="klein">{"Nu" if t["groep"] == "nu" else "Daarna"}</td><td><a href="#{t["id"]}">{e(t["actie"])}</a></td>'
                         f'<td class="klein">{e(t["onderwerp"])}</td><td class="klein">{e(t["wederpartij"])}</td></tr>'
                         for t in vm["taken"] if t["groep"] != "kennis")
        return (f'<section class="ms"><div class="mskern"><div class="klein">Managementsamenvatting</div>'
                f'<h1>{e(k.get("kernboodschap", ""))}</h1><p>{e(k.get("toelichting", ""))}</p></div>'
                f'<div class="sstrook">{strook}</div>'
                f'<div class="mscijfers"><div><b>€ {c["bloot"]}</b><span>aansprakelijkheid per jaar die {e(wij)} niet kan verhalen</span></div>'
                f'<div><b>{c["ketengaten"]}</b><span>punten waarop {e(wij)} meer belooft dan het heeft ingekocht</span></div>'
                f'<div><b>{c["onopgelost"]}</b><span>tegenstrijdigheden die het contract zelf niet beslist</span></div></div>'
                f'<h3>Eerst regelen</h3><table class="eerst">{eerst}</table></section>'
                f'<h2 class="nieuwe-pagina">Actielijst</h2><table><tr><th style="width:12%">Wanneer</th><th>Actie</th><th style="width:26%">Onderwerp</th><th style="width:18%">Met</th></tr>{acties}</table>')

    def rangorde(self):
        uit = ['<h2>Rangorde</h2><p class="klein">Welk document gaat voor, en op grond waarvan.</p>']
        for r in self.a["relaties"]:
            ro = r.get("rangorde", {})
            docs = [d for d in self.docs.values() if d["relatie"] == r["id"]]
            verworpen = {v["document"]: v for v in ro.get("verworpen", [])}
            paren = ro.get("paren", [])
            in_paar = {p["hoger"] for p in paren} | {p["lager"] for p in paren}
            niveau = {}
            for d in in_paar:  # langste pad vanaf de top
                def diepte(x, gezien=()):
                    boven = [p["hoger"] for p in paren if p["lager"] == x and p["hoger"] not in gezien]
                    return 0 if not boven else 1 + max(diepte(b, gezien + (x,)) for b in boven)
                niveau[d] = diepte(d)
            uit.append(f'<div class="relatiekop">{e(r["leverancier"])} <span>levert aan</span> {e(r["afnemer"])}</div>')
            grond = {p["lager"]: p for p in paren}
            for d in sorted(in_paar, key=lambda x: niveau[x]):
                g = grond.get(d)
                toel = f'<span class="klein">{e(g["grond"])} ({e(g["bron"]["vindplaats"])} {e(self.docs[g["bron"]["document"]]["id"])})</span>' if g else badge("hoogste in rang", "petrol")
                uit.append(f'<div class="stap"><div class="nr">{niveau[d] + 1}</div><div><b>{e(self.docs[d]["titel"])}</b> '
                           f'<span class="klein">{e(self.docs[d].get("datum", ""))}</span><br>{toel}</div></div>')
            for d in docs:
                if d["id"] not in in_paar and d["id"] not in verworpen:
                    tekst = "enig document" if len(docs) == 1 else "niet in de rangorde opgenomen"
                    uit.append(f'<div class="stap"><div class="nr">&#8211;</div><div><b>{e(d["titel"])}</b> '
                               f'<span class="klein">{e(d.get("datum", ""))}</span> {badge(tekst, "grijs" if len(docs) == 1 else "rood")}</div></div>')
            for d, v in verworpen.items():
                uit.append(f'<div class="stap verworpen"><div class="nr">&#215;</div><div><b>{e(self.docs[d]["titel"])}</b></div></div>'
                           f'<p class="klein" style="margin-left:32px">Niet van toepassing: {e(v["grond"])} ({e(v["bron"]["vindplaats"])} {e(v["bron"]["document"])})</p>')
            for o in ro.get("onbeslist", []):
                cit = "".join(self.citaat(c) for c in o.get("bronnen", []))
                uit.append(f'<div class="waarschuwing"><b>Rangorde beslist niet tussen {e(" en ".join(o["documenten"]))}.</b> '
                           f'<span class="proza">{e(o["toelichting"])}</span><div class="citaten">{cit}</div></div>')
        return "".join(uit)

    def status(self, relatie, onderwerp, term, eff_status):
        sleutels = ([f"definitie|{relatie}|{term}"] if onderwerp == "definitie" else
                    [f"verschil|{relatie}|{onderwerp}", f"hiaat|{relatie}|{onderwerp}"])
        f = next((self.per_kandidaat[s] for s in sleutels if s in self.per_kandidaat), None)
        if f:
            naam, kleur = TYPES[f["type"]]
            return f'<a href="#{f["id"]}">{badge(naam, kleur)}</a>'
        return badge("onbeslist", "rood") if eff_status == "onbeslist" else badge("helder", "grijs")

    def afspraken(self):
        uit = ['<h2>Geconsolideerde afspraken</h2><p class="klein">Per relatie wat er na toepassing van de rangorde geldt.</p>']
        per_rel = defaultdict(list)
        for x in self.ber["effectief"]:
            per_rel[x["relatie"]].append(x)
        for r in self.a["relaties"]:
            rijen = []
            gezien = set()
            for x in sorted(per_rel[r["id"]], key=lambda x: list(ONDERWERPEN).index(x["onderwerp"])):
                gezien.add(x["onderwerp"])
                onderwerp = f'Definitie "{x["term"]}"' if x["onderwerp"] == "definitie" else label(x["onderwerp"])
                bron = ", ".join(f'{self.bep[b]["document"]} {self.bep[b]["vindplaats"]}' for b in x["bepalingen"])
                rijen.append((onderwerp, e(x["weergave"]), e(bron), self.status(r["id"], x["onderwerp"], x["term"], x["status"])))
            for f in self.bev:
                if f["type"] == "hiaat" and f.get("relatie") == r["id"] and f["onderwerp"] not in gezien:
                    rijen.append((label(f["onderwerp"]), "<i>niet geregeld</i>", "", f'<a href="#{f["id"]}">{badge("Hiaat", "oker")}</a>'))
            trs = "".join(f"<tr><td>{e(a)}</td><td>{b}</td><td class='klein'>{c}</td><td>{d}</td></tr>" for a, b, c, d in rijen)
            uit.append(f'<div class="relatiekop">{e(r["leverancier"])} <span>levert aan</span> {e(r["afnemer"])}</div>'
                       f'<div class="scroll"><table><tr><th style="width:26%">Onderwerp</th><th>Geldt</th><th style="width:24%">Bron</th><th style="width:16%">Status</th></tr>{trs}</table></div>')
        return "".join(uit)

    def keten(self):
        keten = self.ber.get("keten", [])
        partijen = self.ber.get("keten_partijen", [])
        if not keten:
            return ""
        wij = self.a["dossier"].get("perspectief_partij")
        boxen = '<span class="pijl">&#8592;</span>'.join(
            f'<span class="partij{" wij" if p == wij else ""}">{e(p)}</span>' for p in partijen)
        eff = {(x["relatie"], x["onderwerp"]): x for x in self.ber["effectief"] if not x.get("term")}
        rel = keten[0]["relaties"]
        kop = "<th>Onderwerp</th>"
        for i, rid in enumerate(rel):
            r = self.rel[rid]
            kop += f'<th>{e(self.partij_kort(r["leverancier"]))} &#8594; {e(self.partij_kort(r["afnemer"]))}</th>'
            if i < len(rel) - 1:
                kop += f'<th class="knoop">gat bij {e(self.partij_kort(r["leverancier"]))}</th>'
        rijen = ""
        for k in keten:
            f = self.per_kandidaat.get(f"ketengat|{k['onderwerp']}")
            naam = f'<a href="#{f["id"]}">{e(label(k["onderwerp"]))}</a>' if f else e(label(k["onderwerp"]))
            rij = f"<td><b>{naam}</b></td>"
            for i, rid in enumerate(rel):
                x = eff.get((rid, k["onderwerp"]))
                rij += f'<td>{e(x["weergave"]) if x else "<i>niet geregeld</i>"}</td>'
                if i < len(rel) - 1:
                    n = k["knopen"][i]
                    if n.get("gat"):
                        rij += f'<td class="knoop gat">{e(n.get("verschil_tekst") or n.get("reden", "gat"))}</td>'
                    else:
                        rij += f'<td class="knoop ok">{"&#10003;" if n.get("belofte") else "&#8211;"}</td>'
            rijen += f"<tr>{rij}</tr>"
        return (f'<h2>Ketenkaart</h2><p class="klein">Wat elke partij naar beneden belooft, tegenover wat zij naar boven kan verhalen. '
                f'Bij een onbeslist conflict rekent de kaart met de ongunstigste uitkomst.</p><div class="partijen">{boxen}</div>'
                f'<div class="scroll"><table class="keten"><tr>{kop}</tr>{rijen}</table></div>')

    def bevinding(self, f):
        naam, kleur = TYPES.get(f["type"], (f["type"], "grijs"))
        ernst = badge(f"ernst: {f.get('ernst', '?')}", {"hoog": "rood", "midden": "oker"}.get(f.get("ernst"), "grijs"))
        waar = badge(f["relatie"], "grijs") if f.get("relatie") else ""
        cit = "".join(self.citaat(self.bep[b], kop=f'{self.bep[b]["document"]}: {self.bep[b].get("waarde_tekst") or self.fmt_kort(self.bep[b])}')
                      for b in f.get("bepalingen", []))
        cit += "".join(self.citaat(c) for c in f.get("bronnen", []))
        detail = (f'<div class="subkop">Wat de documenten zeggen</div><div class="citaten">{cit}</div>'
                  f'<div class="subkop">Analyse</div><p class="proza">{e(f.get("analyse", ""))}</p>')
        for i, o in enumerate(f.get("opties", [])):
            tekst = f'<p class="proza clausule">{e(o["tekst"])}</p>' if o.get("tekst") else ""
            detail += (f'<div class="voorstel"><div class="subkop" style="margin:0">Route {chr(65 + i)}: {e(o["titel"])}</div>'
                       f'<p>{e(o.get("toelichting", ""))}</p>{tekst}</div>')
        if f.get("voorstel") and not f.get("opties"):
            detail += f'<div class="voorstel"><div class="subkop" style="margin:0">Voorstel</div><p class="proza">{e(f["voorstel"])}</p></div>'
        if f.get("vraag_wederpartij"):
            detail += f'<div class="vraag"><div class="subkop" style="margin:0">Vraag aan de wederpartij</div><p class="proza">{e(f["vraag_wederpartij"])}</p></div>'
        if f.get("eigen_waarneming"):
            detail += '<p class="klein">Gevonden in de juridische analyse, niet door de automatische vergelijking.</p>'
        kop = (f'<div class="regel"><span class="klein">{e(f["id"])}</span>{badge(naam, kleur)}{ernst}{waar}</div>'
               f'<h3>{e(f.get("actie") or f["titel"])}</h3><p class="proza">{e(f["samenvatting"])}</p>')
        if self.pdf:
            return f'<div class="bevinding {kleur}" id="{e(f["id"])}">{kop}{detail}</div>'
        open_ = " open" if f.get("ernst") == "hoog" else ""
        return (f'<details class="bevinding {kleur}" id="{e(f["id"])}" data-type="{e(f["type"])}"{open_}>'
                f'<summary>{kop}<div class="meer">Toon citaten, analyse en voorstel</div></summary>{detail}</details>')

    def fmt_kort(self, b):
        from common import fmt
        return fmt(b)

    def bevindingen(self):
        knoppen = ""
        if not self.pdf:
            aanwezig = [t for t in TYPES if any(f["type"] == t for f in self.bev)]
            knoppen = '<div class="filters"><button class="aan" data-f="alle">Alle</button>' + "".join(
                f'<button data-f="{t}">{e(TYPES[t][0])}</button>' for t in aanwezig) + "</div>"
        kop = "<h2>Bevindingen</h2>"
        return kop + knoppen + "".join(self.bevinding(f) for f in self.bev)

    def afgewezen(self):
        af = self.a.get("afgewezen", [])
        if not af:
            return ""
        li = "".join(f'<li><code>{e(x["kandidaat"])}</code>: <span class="proza">{e(x["reden"])}</span></li>' for x in af)
        return f'<h3>Bewust afgewezen signalen</h3><p class="klein">Door de vergelijking gevonden, na beoordeling niet relevant.</p><ul>{li}</ul>'

    def wijzigingen(self):
        if not self.vorige:
            return ""
        sl = lambda f: f'{f["type"]}|{f["onderwerp"]}|{f.get("relatie", "")}|{f.get("term", "")}'
        oud = {sl(f): f for f in self.vorige.get("bevindingen", [])}
        nieuw = {sl(f): f for f in self.bev}
        rij = lambda f, s: f'<li>{badge(s, {"nieuw": "rood", "vervallen": "groen"}[s])} {e(f["titel"])}</li>'
        items = [rij(nieuw[k], "nieuw") for k in nieuw if k not in oud] + [rij(oud[k], "vervallen") for k in oud if k not in nieuw]
        gelijk = len(set(nieuw) & set(oud))
        datum = self.vorige.get("dossier", {}).get("datum", "vorige analyse")
        return (f'<h2>Wijzigingen sinds {e(datum)}</h2><p class="klein">{gelijk} bevindingen ongewijzigd.</p>'
                f'<ul>{"".join(items) or "<li>Geen nieuwe of vervallen bevindingen.</li>"}</ul>')

    def bronnen(self):
        rijen = "".join(f'<tr><td>{e(d["id"])}</td><td>{e(d["titel"])}</td><td>{e(d.get("datum", ""))}</td><td>{e(d["relatie"])}</td>'
                        f'<td class="klein">{e(d["bestand"])}</td></tr>' for d in self.docs.values())
        alle = [b for b in self.a["bepalingen"]] + [c for f in self.bev for c in f.get("bronnen", [])]
        ok = sum(1 for c in alle if c.get("geverifieerd"))
        return (f'<h2>Bronnen</h2><p class="klein">{ok} van {len(alle)} citaten in bepalingen en bevindingen letterlijk teruggevonden in de brontekst.</p>'
                f'<div class="scroll"><table><tr><th>Id</th><th>Document</th><th>Datum</th><th>Relatie</th><th>Bestand</th></tr>{rijen}</table></div>')

    def html(self):
        css = (HIER.parent / "assets" / "stijl.css").read_text(encoding="utf-8")
        script = "" if self.pdf else """<script>
document.querySelectorAll('.filters button').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('.filters button').forEach(x => x.classList.toggle('aan', x === b));
  document.querySelectorAll('.bevinding').forEach(k => { k.style.display = (b.dataset.f === 'alle' || k.dataset.type === b.dataset.f) ? '' : 'none'; });
}));
</script>"""
        cijfers = "" if self.pdf else self.cijfers()
        romp = (self.kop() + '<main class="inhoud">' + cijfers + self.samenvatting() + self.wijzigingen() + self.keten()
                + self.rangorde() + self.afspraken() + self.bevindingen() + self.afgewezen() + self.bronnen()
                + f'<div class="voet">{e(DISCLAIMER)}</div></main>')
        return (f'<!DOCTYPE html><html lang="nl" class="{"pdf" if self.pdf else "dash"}"><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>Contractpakketanalyse: {e(self.a["dossier"]["naam"])}</title>'
                f'<style>{css}</style></head><body>{romp}{script}</body></html>')


def groep_van(f):
    if f["type"] in ("conflict_opgelost", "overlap") or f.get("ernst") == "laag":
        return "kennis"
    return "nu" if f.get("ernst") == "hoog" else "daarna"


def viewmodel(a, vorige=None):
    """Alles wat het dashboard nodig heeft, voorgekookt, zodat de JavaScript alleen hoeft te tonen."""
    from common import fmt
    ber = a.get("berekend") or sys.exit("Geen 'berekend' in analyse.json: draai eerst compare.py --write")
    docs = {d["id"]: d for d in a["documenten"]}
    bep = {b["id"]: b for b in a["bepalingen"]}
    rel = {r["id"]: r for r in a["relaties"]}
    wij = a["dossier"].get("perspectief_partij", "")
    bev = sorteer(a.get("bevindingen", []))
    per_kand = {k: f for f in bev for k in f.get("kandidaten", [])}
    keten = ber.get("keten", [])
    keten_rel = keten[0]["relaties"] if keten else []
    partijen = ber.get("keten_partijen", [])
    links = [{"idx": i, "relatie": r, "afnemer": rel[r]["afnemer"], "leverancier": rel[r]["leverancier"]} for i, r in enumerate(keten_rel)]
    idx_rel = {l["relatie"]: l["idx"] for l in links}
    idx_afnemer = {l["afnemer"]: l["idx"] for l in links}
    keten_per = {k["onderwerp"]: k for k in keten}

    def onderwerp_label(f):
        if f["onderwerp"] == "definitie":
            return f'Definitie "{f.get("term", "")}"'
        if f["onderwerp"] == "verwijzing":
            return f'Ontbrekend stuk: {f.get("term", "")}'
        return label(f["onderwerp"])

    def bron(c, kop=None):
        return {"titel": docs.get(c["document"], {}).get("titel", c["document"]), "vindplaats": c.get("vindplaats", ""),
                "citaat": c["citaat"], "ok": bool(c.get("geverifieerd")), "kop": kop}

    taken = []
    for f in bev:
        if f["type"] == "ketengat" and f["onderwerp"] in keten_per:
            lk = [idx_afnemer[n["partij"]] for n in keten_per[f["onderwerp"]]["knopen"] if n.get("gat") and n["partij"] in idx_afnemer]
        elif f.get("relatie") in idx_rel:
            lk = [idx_rel[f["relatie"]]]
        else:
            lk = [max((idx_rel[bep[b]["relatie"]] for b in f.get("bepalingen", []) if bep[b]["relatie"] in idx_rel), default=0)]
        if f["type"] == "ketengat" and wij in idx_afnemer:  # wat bij ons speelt eerst
            lk = sorted(lk, key=lambda i: i != idx_afnemer[wij])
        opties = f.get("opties") or ([{"titel": "Voorstel", "toelichting": f["voorstel"]}] if f.get("voorstel") and groep_van(f) != "kennis" else [])
        taken.append({
            "id": f["id"], "actie": f.get("actie") or f["titel"], "titel": f["titel"], "samenvatting": f["samenvatting"],
            "analyse": f.get("analyse", ""), "type": f["type"], "typeLabel": TYPES.get(f["type"], (f["type"],))[0],
            "ernst": f.get("ernst"), "groep": groep_van(f), "wederpartij": f.get("wederpartij") or "de wederpartij",
            "onderwerp": onderwerp_label(f), "links": lk, "opties": opties, "vraag": f.get("vraag_wederpartij", ""),
            "eigen": bool(f.get("eigen_waarneming")),
            "bronnen": [bron(bep[b], fmt(bep[b])) for b in f.get("bepalingen", [])] + [bron(c) for c in f.get("bronnen", [])],
        })

    kort = lambda n: n.replace(" B.V.", "").replace(" Hosting GmbH", "").replace("Gemeente ", "")
    eff = {(x["relatie"], x["onderwerp"]): x for x in ber["effectief"] if not x.get("term")}
    koppen = ["Onderwerp"]
    for i, l in enumerate(links):
        koppen.append(f'{kort(l["leverancier"])} aan {kort(l["afnemer"])}')
        if i < len(links) - 1:
            koppen.append(f'Gat bij {kort(l["leverancier"])}')
    rijen = []
    for k in keten:
        cellen = []
        for i, rid in enumerate(keten_rel):
            x = eff.get((rid, k["onderwerp"]))
            cellen.append({"t": x["weergave"] if x else "niet geregeld", "zacht": not x})
            if i < len(keten_rel) - 1:
                n = k["knopen"][i]
                cellen.append({"t": n.get("verschil_tekst") or n.get("reden") or "gat", "gat": True} if n.get("gat")
                              else {"t": "sluit aan" if n.get("belofte") else "geen belofte", "zacht": True})
        f = per_kand.get(f'ketengat|{k["onderwerp"]}')
        rijen.append({"onderwerp": label(k["onderwerp"]), "taak": f["id"] if f else None, "cellen": cellen})

    afspraken = []
    for r in a["relaties"]:
        ro = r.get("rangorde", {})
        paren = ro.get("paren", [])
        lagers = {p["lager"] for p in paren}
        volgorde, huidig = [], [d for d in {p["hoger"] for p in paren} if d not in lagers]
        while huidig:
            d = huidig[0]
            volgorde.append(docs[d]["titel"])
            huidig = [p["lager"] for p in paren if p["hoger"] == d][:1]
        in_paar = {p["hoger"] for p in paren} | lagers
        verworpen = {v["document"]: v for v in ro.get("verworpen", [])}
        r_docs = [d for d in docs.values() if d["relatie"] == r["id"]]
        rijen_a = []
        for x in sorted((x for x in ber["effectief"] if x["relatie"] == r["id"]), key=lambda x: list(ONDERWERPEN).index(x["onderwerp"])):
            sl = [f'definitie|{r["id"]}|{x["term"]}'] if x["onderwerp"] == "definitie" else [f'verschil|{r["id"]}|{x["onderwerp"]}']
            f = next((per_kand[s] for s in sl if s in per_kand), None)
            rijen_a.append({"onderwerp": f'Definitie "{x["term"]}"' if x["onderwerp"] == "definitie" else label(x["onderwerp"]),
                            "geldt": x["weergave"], "bron": ", ".join(f'{docs[bep[b]["document"]]["titel"]} {bep[b]["vindplaats"]}' for b in x["bepalingen"]),
                            "status": TYPES[f["type"]][0] if f else ("Tegenstrijdig" if x["status"] == "onbeslist" else "Helder"),
                            "taak": f["id"] if f else None})
        for f in bev:
            if f["type"] == "hiaat" and f.get("relatie") == r["id"]:
                rijen_a.append({"onderwerp": label(f["onderwerp"]), "geldt": "niet geregeld", "bron": "", "status": "Hiaat", "taak": f["id"]})
        afspraken.append({"afnemer": r["afnemer"], "leverancier": r["leverancier"], "rijen": rijen_a, "rangorde": {
            "volgorde": volgorde,
            "buiten": [d["titel"] for d in r_docs if d["id"] not in in_paar and d["id"] not in verworpen and len(r_docs) > 1],
            "onbeslist": [f'Tussen {" en ".join(docs[d]["titel"] for d in o["documenten"])} beslist de rangorde niet.' for o in ro.get("onbeslist", [])],
            "verworpen": [f'{docs[d]["titel"]} gelden niet: {v["grond"].lower()} ({v["bron"]["vindplaats"]}).' for d, v in verworpen.items()],
        }})

    alle_cit = a["bepalingen"] + [c for f in bev for c in f.get("bronnen", [])]
    kand = {k["sleutel"]: k["omschrijving"] for k in ber.get("kandidaten", [])}
    tel = defaultdict(int)
    for f in bev:
        tel[f["type"]] += 1
    vm = {
        "dossier": {"naam": a["dossier"]["naam"], "datum": a["dossier"].get("datum", ""), "wij": wij, "toelichting": a["dossier"].get("toelichting", "")},
        "kern": a.get("managementsamenvatting"),
        "cijfers": {"bloot": getal(ber.get("blootstelling", {}).get(wij, 0)), "ketengaten": tel["ketengat"], "onopgelost": tel["conflict_onopgelost"]},
        "partijen": partijen, "links": links, "taken": taken,
        "keten": {"koppen": koppen, "rijen": rijen}, "afspraken": afspraken,
        "bronnen": {"ok": sum(1 for c in alle_cit if c.get("geverifieerd")), "totaal": len(alle_cit),
                    "docs": [{"titel": d["titel"], "datum": d.get("datum", ""), "relatie": f'{rel[d["relatie"]]["leverancier"]} aan {rel[d["relatie"]]["afnemer"]}', "bestand": d["bestand"]} for d in docs.values()],
                    "afgewezen": [{"wat": kand.get(x["kandidaat"], x["kandidaat"]), "reden": x["reden"]} for x in a.get("afgewezen", [])]},
        "disclaimer": DISCLAIMER,
    }
    return vm


def dashboard(a, vorige=None):
    vm = viewmodel(a)
    data = json.dumps(vm, ensure_ascii=False).replace("</", "<\\/")
    css = (HIER.parent / "assets" / "dashboard.css").read_text(encoding="utf-8")
    js = (HIER.parent / "assets" / "dashboard.js").read_text(encoding="utf-8")
    d = vm["dossier"]
    return f"""<!DOCTYPE html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Contractpakketanalyse: {e(d["naam"])}</title><style>{css}</style></head><body>
<header class="balk"><div class="balk-in"><div class="dossier"><b>{e(d["naam"])}</b><span>Analyse voor {e(d["wij"])} · {e(d["datum"])}</span></div>
<nav class="tabs" role="tablist"><button data-tab="overzicht" aria-selected="true">Overzicht</button><button data-tab="taken">Taken<span class="tel num" id="teltaken"></span></button>
<button data-tab="keten">Keten</button><button data-tab="afspraken">Afspraken</button><button data-tab="bronnen">Bronnen</button></nav></div></header>
<main><section id="overzicht"></section><section id="taken" hidden><div class="werk"><div class="lijst" id="lijst"></div><div class="detail" id="detail"></div></div></section>
<section id="keten" hidden></section><section id="afspraken" hidden></section><section id="bronnen" hidden></section></main>
<script type="application/json" id="data">{data}</script><script>{js}</script></body></html>"""


def main():
    if len(sys.argv) < 2 or "--uit" not in sys.argv:
        raise SystemExit(__doc__)
    a = laad(sys.argv[1])
    uit = Path(sys.argv[sys.argv.index("--uit") + 1])
    uit.mkdir(parents=True, exist_ok=True)
    formaat = sys.argv[sys.argv.index("--formaat") + 1] if "--formaat" in sys.argv else "beide"
    vorige = laad(sys.argv[sys.argv.index("--vorige") + 1]) if "--vorige" in sys.argv else None
    if formaat in ("dashboard", "beide"):
        pad = uit / "contractanalyse-dashboard.html"
        pad.write_text(dashboard(a, vorige), encoding="utf-8")
        print(f"Dashboard: {pad}")
    if formaat in ("pdf", "beide"):
        from weasyprint import HTML
        pad = uit / "contractanalyse-rapport.pdf"
        HTML(string=Rapport(a, True, vorige).html(), base_url=str(HIER)).write_pdf(str(pad))
        print(f"Rapport: {pad}")


if __name__ == "__main__":
    main()
