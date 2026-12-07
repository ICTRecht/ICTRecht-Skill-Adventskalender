"""Gedeelde helpers: laden van de analyse, onderwerpen en het opmaken van waarden."""
import json
import re
import unicodedata
from pathlib import Path

HIER = Path(__file__).resolve().parent
ONDERWERPEN = {k: v for k, v in json.loads((HIER.parent / "references" / "onderwerpen.json").read_text(encoding="utf-8")).items()
               if not k.startswith("_")}

TYPES = {
    "conflict_onopgelost": ("Onopgelost conflict", "rood"),
    "ketengat": ("Ketengat", "rood"),
    "hiaat": ("Hiaat", "oker"),
    "verwijzing": ("Ontbrekend stuk", "oker"),
    "definitie": ("Definitieverschil", "oker"),
    "overlap": ("Overlap", "petrol"),
    "conflict_opgelost": ("Opgelost conflict", "groen"),
}
ERNST = {"hoog": 0, "midden": 1, "laag": 2}


def laad(pad):
    return json.loads(Path(pad).read_text(encoding="utf-8"))


def bewaar(pad, data):
    Path(pad).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def label(onderwerp):
    return ONDERWERPEN.get(onderwerp, {}).get("label", onderwerp.replace("_", " "))


def normaliseer(tekst):
    """Maakt tekst vergelijkbaar: unicode, aanhalingstekens, markdown en witruimte gelijkgetrokken."""
    t = unicodedata.normalize("NFKC", tekst or "")
    t = t.replace("­", "")
    t = re.sub(r"-\n(?=\w)", "", t)  # afbreekstreepjes aan regeleinde
    for a, b in (("“", '"'), ("”", '"'), ("„", '"'), ("‘", "'"), ("’", "'"), (" ", " ")):
        t = t.replace(a, b)
    t = re.sub(r"[*_#>`]", "", t)
    return re.sub(r"\s+", " ", t).strip()


def getal(n, decimalen=0):
    s = f"{n:,.{decimalen}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s


def fmt(b, kaal=False):
    """Formatteert een bepaling voor weergave; kaal=True negeert waarde_tekst."""
    if b is None:
        return "niet geregeld"
    if b.get("waarde_tekst") and not kaal:
        return b["waarde_tekst"]
    if b.get("onbeperkt"):
        return b.get("waarde_tekst") or "onbepaalde tijd"
    w = b.get("waarde")
    if w is None or isinstance(w, str):
        return b.get("waarde_tekst") or (w if isinstance(w, str) else "niet gekwantificeerd")
    eenheid = ONDERWERPEN.get(b.get("onderwerp"), {}).get("eenheid", "")
    if eenheid == "EUR":
        return f"€ {getal(w)}"
    if eenheid == "%":
        return f"{getal(w, 1)}%"
    nummer = getal(w, 0 if float(w).is_integer() else 1)
    return f"{nummer} {eenheid}".strip()
