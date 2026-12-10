# Het interactieve rapport: analyse.json

`scripts/maak_rapport.py` maakt van jouw analyse en de meting één zelfstandig HTML-bestand in
ICTRecht-stijl (`assets/rapport.html` is het sjabloon). Jij schrijft alleen de inhoud als JSON; de
vormgeving, de vergelijker en de interactie zitten in het sjabloon. Volg de inhoud van
`assets/rapport-sjabloon.md`: dezelfde onderdelen, nu als velden.

Teksten mogen eenvoudige opmaak bevatten: `**vet**`, `*cursief*` en een witregel (`\n\n`) voor een
nieuwe alinea. Geen HTML.

## Velden

| Veld | Verplicht | Inhoud |
|---|---|---|
| `titel` | ja | Korte titel: "[A] ↔ [B]" |
| `soort` | nee | `tekst`, `2D-beeld`, `3D-vorm` of `gemengd` |
| `A`, `B` | nee | Objecten met `omschrijving`, `maker`, `datum` (alles optioneel) |
| `uitgangspunt` | nee | Wie A en wie B is, of dat dit een aanname is |
| `aannames` | nee | Lijst met aannames die de uitkomst raken |
| `in_het_kort` | ja | 3 tot 5 zinnen, mag in twee alinea's |
| `inschatting` | ja | `hoog`, `middel`, `laag` of `onzeker` |
| `inschatting_reden` | nee | Eén zin waarom |
| `meting_toelichting` | nee | 1 tot 3 bullets over wat de meting wel en niet zegt |
| `elementen` | ja | Lijst, zie hieronder |
| `b_voegt_toe` | nee | Lijst: wat B zelf toevoegt |
| `ontlening` | nee | `{ "voor": [...], "tegen": [...] }` |
| `duiding` | ja | Object met `beschermd`, `overgenomen`, `ontlening`, `uitzonderingen`, `wie_kan_optreden` (tekst) en `andere_routes` (lijst). Laat weg wat niet speelt |
| `kan_veranderen` | nee | Lijst: informatie die de inschatting kan veranderen |
| `vervolgstappen` | nee | 2 tot 4 concrete stappen (de lezer kan ze afvinken) |
| `kerstoordeel` | nee | `{ "ballen": 1-5, "zin": "..." }`. Laat weg of zet op `null` voor een zakelijk rapport: dan verdwijnen alle kerstelementen |
| `disclaimer` | nee | Standaard staat de disclaimer uit het sjabloon erin |

### Elementen

```json
{ "id": "E1",
  "element": "Kerstboom opgebouwd uit 21 ronde bollen in zes rijen",
  "status": "C",
  "in_b": "identiek",
  "toelichting": "Zelfde aantal bollen en rijen; alleen gespiegeld.",
  "juridisch": "Optioneel: waarom dit element wel of niet beschermd is. Verschijnt als de lezer op de rij klikt." }
```

- `status`: `C` creatief · `S` standaard · `T` technisch · `I` idee/stijl · `D` derden/publiek domein · `?` onbekend
- `in_b`: `identiek` · `herkenbaar` · `verwant` · `afwezig` · `onbekend`

Het rapport telt zelf hoeveel C-elementen identiek of herkenbaar terugkomen en toont dat als balk.
Zorg dus dat de statussen kloppen met je juridische duiding.

## Wat het script zelf toevoegt

- **Teksten** (`--tekst A.txt B.txt`): beide teksten naast elkaar. Letterlijk gedeelde passages zijn
  oker gemarkeerd, parafrases petrol onderstreept. Klik op een markering en de tegenhanger licht op.
  Gebruik `--min-woorden 4` bij korte teksten, net als bij de meting.
- **Beelden** (`--beeld-a ... --beeld-b ...`): per gekoppeld paar de modi naast elkaar, schuif,
  doorzicht, verschil en knipperen, een knop om B te spiegelen (staat al aan als B gespiegeld is), de
  meetcijfers en de hoofdkleuren. Niet-gekoppelde beelden van B krijgen een rode stippellijn.
- De datum van vandaag.

## Voorbeeld

`assets/voorbeeld-analyse.json` is een volledig ingevulde analyse van de kerstkaart-testcase.
