# wijzigingen.json

Het redlinescript (`scripts/spuit_redline.py`) leest een JSON-bestand met per alinea wat er moet
gebeuren. De alineanummers komen uit `scripts/lees_document.py` ([p12] = `"p": 12`).

```json
{
  "stand": "hoog",
  "wijzigingen": [
    {"p": 14, "oud": "3.1 Leverancier zal zich naar beste vermogen inspannen teneinde ...",
     "nieuw": "3.1 Leverancier spant zich in om de Diensten zorgvuldig uit te voeren ...",
     "soort": "wollig",
     "toelichting": "'teneinde' → 'om', 'onderhavige' → 'deze'. Inspanningsverplichting blijft."},

    {"p": 9, "oud": "1.2 Kerstpakket: ...", "nieuw": "",
     "soort": "definitie", "toelichting": "Begrip komt nergens anders voor."},

    {"na": 22, "nieuw": "Leverancier mag de Diensten dan ook stilleggen.",
     "soort": "b1", "toelichting": "Lange zin opgesplitst."},

    {"p": 12, "soort": "laten-staan",
     "toelichting": "Lijkt boilerplate, maar 'uitdrukkelijk van de hand wijzen' is nodig voor art. 6:225 lid 3 BW."}
  ]
}
```

## Velden

| Veld | Verplicht | Betekenis |
|---|---|---|
| `p` | ja (of `na`) | Nummer van de alinea die verandert. Elke `p` hooguit één keer. |
| `oud` | aanbevolen | De huidige tekst van die alinea. Het script controleert hiermee dat je het juiste nummer hebt. Witruimte telt niet mee. |
| `nieuw` | ja, behalve bij `laten-staan` | De volledige nieuwe tekst van de alinea. `""` = alinea schrappen. Zet ook een nummer als "3.1" weer aan het begin als dat in de oude tekst stond. |
| `na` | – | In plaats van `p`: voeg een nieuwe alinea in ná deze alinea (in dezelfde opmaak). Meerdere `na` met hetzelfde nummer komen in volgorde onder elkaar. |
| `soort` | ja | `wollig`, `dubbelop`, `dood-hout`, `verwijzing`, `definitie`, `wetsherhaling`, `b1`, `laten-staan` of `let-op`. Bepaalt het label in de opmerking. |
| `toelichting` | ja | Eén of twee zinnen voor in de kantlijn: wat en waarom. Bij `laten-staan` en `let-op`: waarom het blijft of waar de lezer op moet letten. Noem het wetsartikel als dat de reden is. |

## Tips
- Geef altijd de héle alinea als `nieuw`, niet alleen het gewijzigde stuk. Het script berekent zelf
  de verschillen per woord, zodat de redline alleen toont wat echt anders is.
- Een alinea zonder wijziging laat je weg uit de lijst.
- `laten-staan` en `let-op` zonder `nieuw` geven alleen een opmerking, geen tekstwijziging.
- Een `let-op` mét `nieuw` mag ook: dan wordt de wijziging doorgevoerd met een waarschuwing erbij.
- Alinea's met velden, voetnoten of links herschrijft het script niet. Je voorstel komt dan in een
  opmerking. Zeg dat in de chat.
