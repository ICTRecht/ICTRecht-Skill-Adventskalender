# Invoerformaat voor `scripts/vrijcheck.py`

Eén JSON-bestand per lied, of één bestand met een lijst liederen (voor een hele playlist). Alle jaren
zijn gehele getallen.

```json
{
  "lied": "Let It Snow! Let It Snow! Let It Snow!",
  "jaar": 1945,
  "land_van_oorsprong": "US",
  "thema": "kerst",
  "samen_gemaakt": true,
  "onderdelen": [
    {"soort": "muziek", "makers": [{"naam": "Jule Styne", "overleden": 1994, "eu": false}]},
    {"soort": "tekst",  "makers": [{"naam": "Sammy Cahn", "overleden": 1993, "eu": false}]},
    {"soort": "vertaling", "titel": "Nederlandse versie", "makers": [{"naam": "Verzonnen Vertaler", "leeft": true}]},
    {"soort": "opname", "titel": "Dean Martin", "jaar": 1959}
  ],
  "bronnen": ["https://… (pagina waar makers en sterfjaren vandaan komen)"]
}
```

## Velden op liedniveau
| Veld | Verplicht | Betekenis |
|---|---|---|
| `lied` | ja | Titel zoals de gebruiker hem kent |
| `jaar` | aanbevolen | Jaar van eerste publicatie van het lied. Nodig voor art. 42 Aw (VS) en anonieme werken |
| `land_van_oorsprong` | aanbevolen | ISO-landcode van eerste publicatie (`US`, `GB`, `NL`, `DE`, `AT` …). Leeg laten als onbekend |
| `thema` | aanbevolen | Waar het lied over gaat, voor het kerstgehalte: `kerst`, `winter` (sneeuw, kou, geen kerst), `feest` (feest, oud en nieuw) of `geen`. Beoordeel de inhoud, niet de titel. Standaard `kerst` |
| `samen_gemaakt` | nee | `false` als tekst en muziek los van elkaar zijn ontstaan (bestaand gedicht later op muziek gezet). Standaard `true` |
| `onderdelen` | ja | Lijst met de cadeautjes, zie hieronder |
| `bronnen` | aanbevolen | URL's of omschrijvingen van de bronnen voor makers en sterfjaren |
| `waarschuwingen` | nee | Extra aandachtspunten die jij wilt tonen (bijvoorbeeld omstreden credits) |

## Onderdelen
| Veld | Betekenis |
|---|---|
| `soort` | `muziek`, `tekst`, `lied` (muziek en tekst door dezelfde maker(s)), `vertaling`, `arrangement`, `bewerking` of `opname` |
| `titel` | Optioneel: welke vertaling, welk arrangement, welke opname |
| `makers` | Lijst met makers (niet bij `opname`) |
| `jaar` | Bij `opname`: jaar van eerste uitbreng. Bij anoniem/traditioneel: jaar van eerste openbaarmaking |
| `traditioneel` | `true` voor traditionele liederen zonder bekende maker |
| `anoniem` | `true` als de maker onbekend is maar het werk niet eeuwenoud is |
| `telt_mee` | Of dit onderdeel meetelt voor het hoofdoordeel. Standaard alleen muziek, tekst en lied. Zet op `true` voor een vertaling of arrangement als de gebruiker juist naar die versie vraagt |
| `notitie` | Korte extra uitleg die op het kaartje in de show verschijnt |

Schrijft één persoon muziek én tekst, gebruik dan één onderdeel `lied`. Dan geldt gewoon art. 37 lid 1.

## Makers
| Veld | Betekenis |
|---|---|
| `naam` | Naam zoals gecrediteerd |
| `overleden` | Sterfjaar (getal) |
| `leeft` | `true` als de maker nog leeft (dan geen `overleden`) |
| `onbekend` | `true` als het sterfjaar niet te vinden is (uitkomst wordt ❓) |
| `overleden_tussen` | `[vroegst, laatst]` als het sterfjaar onzeker is. Het script geeft een marge en rekent met de laatste datum |
| `eu` | `true` als de maker onderdaan is van een EU/EER-land, `false` als niet, weglaten als onbekend. Alleen relevant voor art. 42 Aw |
| `geboren` | Optioneel, alleen ter info |

Let op: een maker zonder `overleden`, zonder `leeft` en zonder `onbekend` wordt als levend behandeld.
Vul dus altijd het sterfjaar in als je het hebt.

## Uitvoer
- Tekst op stdout met per onderdeel de vrijdatum, het artikel en de uitleg.
- `--json uitkomst.json`: het volledige resultaat, met `oordeel.status` (`vrij`, `ingepakt`, `levend`,
  `onzeker`), `oordeel.vrij_vanaf`, `oordeel.dagen_tot_vrij`, `art40a`, `art42` en `waarschuwingen`.
- `--html show.html`: de cadeautjesshow (één bestand, werkt offline). Met meerdere liederen krijgt de
  show knoppen om te wisselen.
- `--peildatum JJJJ-MM-DD`: rekenen voor een andere dag dan vandaag (bijvoorbeeld kerstavond).

## Kerstgehalte (voor de lol)
Het script maakt met vaste regels een percentage, zodat hetzelfde lied altijd dezelfde score krijgt:
- staat de titel in `bekende-kerstliederen.md` (de liedtabellen): **100%**
- anders een basis per `thema`: kerst 90, winter 40, feest 25, geen 0 tot 5 (vast getal per titel)
- een kerstwoord in de titel (kerst, christmas, snow, bells, Santa, sleigh …) geeft 9 punten extra, tot 99%

Banden: 100 🎅, 75–99 🎄, 30–74 ⛄, 15–29 🥂, 0–14 🙈, elk met een vaste grap. Het kerstgehalte telt
nooit mee voor het juridische oordeel.
