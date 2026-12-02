"""Feestdagen voor termijnberekening (Nederland).

Bronnen:
- Algemene termijnenwet (Atw), art. 3 lid 1: Nieuwjaarsdag, Christelijke tweede
  Paas- en Pinksterdag, beide Kerstdagen, Hemelvaartsdag, de dag waarop de
  verjaardag van de Koning wordt gevierd en de vijfde mei.
- Atw art. 3 lid 2: Goede Vrijdag wordt gelijkgesteld.
- Atw art. 3 lid 3: bij KB gelijkgestelde dagen (meestal brugdagen). Zie
  KB_GELIJKGESTELD hieronder, bijgewerkt t/m Stcrt. 2025, 24713.

Let op: 24 en 31 december zijn GEEN algemeen erkende feestdagen, tenzij ze voor
een specifiek jaar bij KB zijn gelijkgesteld (gebeurde o.a. in 2007, 2012, 2018).
"""
from datetime import date, timedelta

# Bij KB (art. 3 lid 3 Atw) gelijkgestelde dagen, met vindplaats.
KB_GELIJKGESTELD = {
    date(2018, 12, 24): "Stcrt. 2016, 58653",
    date(2018, 12, 31): "Stcrt. 2016, 58653",
    date(2019, 5, 31): "Stcrt. 2016, 58653",
    date(2019, 12, 27): "Stcrt. 2016, 58653",
    date(2020, 5, 22): "Stcrt. 2019, 53179",
    date(2021, 5, 14): "Stcrt. 2019, 53179",
    date(2022, 5, 27): "Stcrt. 2019, 53179",
    date(2023, 4, 28): "Stcrt. 2022, 7812",
    date(2023, 5, 19): "Stcrt. 2022, 7812",
    date(2024, 5, 10): "Stcrt. 2022, 7812",
    date(2024, 12, 27): "Stcrt. 2022, 7812",
    date(2025, 5, 30): "Stcrt. 2022, 7812",
    date(2026, 1, 2): "Stcrt. 2025, 24713",
    date(2026, 5, 15): "Stcrt. 2025, 24713",
    date(2027, 5, 7): "Stcrt. 2025, 24713",
    date(2028, 4, 28): "Stcrt. 2025, 24713",
    date(2028, 5, 26): "Stcrt. 2025, 24713",
}
# Tot en met dit jaar is de lijst met KB-dagen bekend (gepubliceerd).
KB_BEKEND_TOT = 2028


def pasen(jaar: int) -> date:
    """Eerste Paasdag (Gregoriaans, anonymous algorithm)."""
    a = jaar % 19
    b, c = divmod(jaar, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    maand = (h + l - 7 * m + 114) // 31
    dag = ((h + l - 7 * m + 114) % 31) + 1
    return date(jaar, maand, dag)


def koningsdag(jaar: int) -> date:
    """27 april; valt die op zondag, dan wordt hij op zaterdag 26 april gevierd."""
    d = date(jaar, 4, 27)
    return d - timedelta(days=1) if d.weekday() == 6 else d


def atw_feestdagen(jaar: int, met_kb: bool = True) -> dict:
    """Algemeen erkende (en gelijkgestelde) feestdagen in de zin van de Atw."""
    p = pasen(jaar)
    dagen = {
        date(jaar, 1, 1): "Nieuwjaarsdag",
        p - timedelta(days=2): "Goede Vrijdag",
        p + timedelta(days=1): "Tweede Paasdag",
        koningsdag(jaar): "Koningsdag",
        date(jaar, 5, 5): "Bevrijdingsdag (5 mei)",
        p + timedelta(days=39): "Hemelvaartsdag",
        p + timedelta(days=50): "Tweede Pinksterdag",
        date(jaar, 12, 25): "Eerste Kerstdag",
        date(jaar, 12, 26): "Tweede Kerstdag",
    }
    if met_kb:
        for d, bron in KB_GELIJKGESTELD.items():
            if d.year == jaar:
                dagen[d] = f"Gelijkgestelde dag (brugdag, {bron})"
    return dagen


class Kalender:
    """Bepaalt of een dag een werkdag is, met cache per jaar."""

    def __init__(self, met_kb: bool = True):
        self.met_kb = met_kb
        self._cache = {}

    def feestdagen(self, jaar: int) -> dict:
        if jaar not in self._cache:
            self._cache[jaar] = atw_feestdagen(jaar, self.met_kb)
        return self._cache[jaar]

    def feestdag(self, d: date):
        return self.feestdagen(d.year).get(d)

    def is_werkdag(self, d: date) -> bool:
        return d.weekday() < 5 and self.feestdag(d) is None

    def omschrijving(self, d: date) -> str:
        naam = self.feestdag(d)
        if naam:
            return naam
        if d.weekday() == 5:
            return "zaterdag"
        if d.weekday() == 6:
            return "zondag"
        return "werkdag"
