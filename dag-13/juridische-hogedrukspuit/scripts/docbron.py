"""Gedeelde hulpfuncties: een document inlezen als genummerde alinea's.

Werkt met .docx (de echte alinea's van het Word-bestand) en met .txt/.md
(die eerst worden omgezet naar een eenvoudig Word-bestand, zodat de redline
altijd op een .docx kan worden gemaakt).
"""
import re
from pathlib import Path

import docx
from docx.oxml.ns import qn

KOP_RE = re.compile(
    r"^\s*(artikel|art\.)\s*\d+[a-z]?\b|^\s*\d+(\.\d+)*\.?\s+[A-ZÀ-Ý][^.]{0,80}$",
    re.IGNORECASE,
)


def is_kop(tekst: str, stijl: str) -> bool:
    """Is deze alinea een kop (artikel- of hoofdstuktitel)?"""
    s = (stijl or "").lower()
    if s.startswith("heading") or s.startswith("kop") or s == "title" or s == "titel":
        return True
    t = tekst.strip()
    if not t or len(t) > 90:
        return False
    if re.match(r"^\s*(artikel|art\.)\s*\d+", t, re.IGNORECASE):
        return True
    # "3. Aansprakelijkheid" als korte regel zonder eindpunt
    if re.match(r"^\d+\.?\s+[A-ZÀ-Ý]", t) and not t.endswith(".") and len(t.split()) <= 8:
        return True
    return False


def alinea_tekst(p_elm) -> str:
    """Tekst van een w:p zoals die in Word zichtbaar is (zonder verwijderde tekst)."""
    delen = []
    for el in p_elm.iter():
        if el.tag == qn("w:t"):
            # tekst binnen w:del telt niet mee (komt als w:delText voor), dus w:t is ok
            delen.append(el.text or "")
        elif el.tag == qn("w:tab"):
            delen.append("\t")
        elif el.tag in (qn("w:br"), qn("w:cr")):
            delen.append("\n")
    return "".join(delen)


def tekst_naar_docx(pad: Path, doel: Path) -> Path:
    """Zet een .txt of .md om naar een eenvoudig .docx (één alinea per regel)."""
    d = docx.Document()
    regels = pad.read_text(encoding="utf-8").splitlines()
    for regel in regels:
        r = regel.rstrip()
        if not r.strip():
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", r)
        if m:
            d.add_heading(m.group(2).strip(), level=len(m.group(1)))
        elif is_kop(r, ""):
            d.add_heading(r.strip(), level=2)
        else:
            d.add_paragraph(r.strip())
    d.save(doel)
    return doel


def open_als_docx(pad: str, werkmap: Path | None = None):
    """Open een document. Geeft (Document, pad_van_docx) terug."""
    p = Path(pad)
    if p.suffix.lower() == ".docx":
        return docx.Document(str(p)), p
    if p.suffix.lower() in (".txt", ".md"):
        werkmap = werkmap or p.parent
        doel = werkmap / (p.stem + ".docx")
        tekst_naar_docx(p, doel)
        return docx.Document(str(doel)), doel
    raise SystemExit(f"Bestandstype {p.suffix} wordt niet ondersteund. Gebruik .docx, .txt of .md.")


def alle_alineas(document):
    """Alle w:p's in leesvolgorde, ook in tabellen (niet in kop-/voetteksten)."""
    body = document.element.body
    return [p for p in body.iter(qn("w:p"))]


def genummerde_alineas(document):
    """Lijst van dicts: nr, tekst, stijl, kop, in_tabel, element."""
    uit = []
    for i, p in enumerate(alle_alineas(document), start=1):
        stijl = ""
        ppr = p.find(qn("w:pPr"))
        if ppr is not None:
            ps = ppr.find(qn("w:pStyle"))
            if ps is not None:
                stijl = ps.get(qn("w:val")) or ""
        # stijl-id omzetten naar naam als dat kan
        try:
            stijl_naam = document.styles.get_by_id(stijl, 1).name if stijl else ""
        except Exception:
            stijl_naam = stijl
        tekst = alinea_tekst(p)
        in_tabel = any(a.tag == qn("w:tc") for a in p.iterancestors())
        uit.append({
            "nr": i,
            "tekst": tekst,
            "stijl": stijl_naam or stijl,
            "kop": is_kop(tekst, stijl_naam or stijl),
            "in_tabel": in_tabel,
            "element": p,
        })
    return uit


def artikelen(alineas):
    """Deel de alinea's op in artikelen/secties op basis van koppen.

    Geeft lijst van dicts: titel, alineas (lijst van alinea-dicts, inclusief kop).
    """
    secties = []
    huidig = {"titel": "(begin van het document)", "alineas": []}
    for a in alineas:
        if a["kop"] and a["tekst"].strip():
            if huidig["alineas"]:
                secties.append(huidig)
            huidig = {"titel": a["tekst"].strip(), "alineas": [a]}
        else:
            huidig["alineas"].append(a)
    if huidig["alineas"]:
        secties.append(huidig)
    return secties
