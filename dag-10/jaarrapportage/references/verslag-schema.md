# Schema van verslag.json

Het bouwscript leest één JSON-bestand en maakt daar het hele document van. Alle opmaak zit in het script; jij levert alleen inhoud. Een volledig, werkend voorbeeld staat in `assets/voorbeeld-verslag.json`. Het vult vijf pagina's: gebruik het als maatstaf voor lengte en toon en vervang alle inhoud.

Inhoud van dit bestand:

1. Overzicht en richtwaarden
2. Opmaak binnen tekst
3. Onderdelen in detail
4. Vaste teksten aanpassen
5. Veelgemaakte fouten

## 1. Overzicht en richtwaarden

| Sleutel | Verplicht | Wordt in het verslag | Richtwaarde |
|---|---|---|---|
| `meta` | ja | Titelvlak en voettekst | |
| `inleiding` | aanbevolen | "Het jaar in het kort" op de openingspagina | 2 alinea's, samen hooguit 150 woorden |
| `hoogtepunten` | aanbevolen | Kaarten naast elkaar op de openingspagina | 3 of 4, elk hooguit 30 woorden |
| `themas` | ja | Het werk, een hoofdstuk per thema | 3 tot 5 thema's |
| `themas[].onderwerpen` | | Uitgewerkte onderwerpen | 10 tot 12 in totaal, elk 40 tot 90 woorden plus een resultaat van hooguit 30 |
| `themas[].verder` | | Lijst met kleinere onderwerpen | elk hooguit 25 woorden |
| `vooruitblik` | nee | Slothoofdstuk | hooguit 100 woorden |

Het hele verslag telt hooguit vijf pagina's. Dat komt neer op ongeveer 1200 woorden: de openingspagina en vier pagina's werk. Het script telt de woorden per deel, waarschuwt bij een overschreden richtwaarde en telt na het bouwen de pagina's. De pagina's zijn de harde grens, de richtwaarden helpen je er te komen.

Er zijn geen andere onderdelen. Een tijdlijn, cijfers, grafieken, een verantwoording of een analyse van het jaar horen niet in dit verslag; het script slaat ze over en meldt dat.

## 2. Opmaak binnen tekst

In elk tekstveld werkt:

- `**vet**` voor een enkel kernbegrip. Spaarzaam.
- `[CHECK: wat te controleren]` voor iets wat je wel schrijft maar niet zeker weet.
- `[AANVULLEN: wat er ontbreekt]` voor iets wat alleen de gebruiker weet en wat voor het verhaal nodig is.
- `[KEUZE: optie A of optie B]` voor een beslispunt dat de gebruiker moet nemen.

De markeringen krijgen een lichte achtergrond en het script drukt ze af als lijst, zodat je ze bij het opleveren kunt noemen. Hooguit vijf in het hele verslag. Gebruik geen andere opmaak: geen koppen, geen lijsttekens en geen regeleinden in een tekstveld. Waar een veld "tekst of lijst" accepteert, wordt elk item van de lijst een eigen alinea.

## 3. Onderdelen in detail

### meta

```json
"meta": {
  "jaar": 2026,
  "naam": "Voornaam Achternaam",
  "functie": "Functietitel",
  "organisatie": "Organisatie",
  "periode": "1 januari t/m 14 december 2026"
}
```

`jaar` en `naam` zijn verplicht. `periode` loopt tot en met vandaag als het jaar nog niet om is; laat het veld weg bij een afgesloten kalenderjaar.

### inleiding

```json
"inleiding": [
  "Eerste alinea: de grote lijn van het jaar. Waar lag het zwaartepunt, wat veranderde er in het werk.",
  "Tweede alinea: wat nieuw was of erbij kwam."
]
```

Dit is het stuk dat iedereen leest. Het vat het werk samen, in de ik-vorm, en noemt de twee of drie grootste onderwerpen bij naam. Geen opsomming van alles en geen beschouwing over de eigen manier van werken.

### hoogtepunten

```json
"hoogtepunten": [
  { "titel": "Kort en concreet, hooguit acht woorden", "tekst": "Eén zin: wat was het en wat ligt er." }
]
```

Drie staan naast elkaar op één rij, vier in twee rijen van twee. Kies op gewicht, niet op volgorde in het jaar: een afgerond traject, iets nieuws dat is gelanceerd, iets wat anderen zijn gaan gebruiken. Elk hoogtepunt komt ook terug als uitgewerkt onderwerp. Beschrijf wat het was; laat het prijzen achterwege.

### themas

```json
"themas": [{
  "naam": "Klantopdrachten",
  "inleiding": "Optioneel: één of twee zinnen over dit thema als geheel.",
  "onderwerpen": [{
    "titel": "Klant of project: wat het was",
    "periode": "februari t/m juni",
    "rol": "projectleider en adviseur",
    "voor": "Naam opdrachtgever, of intern",
    "tekst": "De aanleiding en wat ik heb gedaan, in lopende tekst.",
    "resultaat": "Wat er ligt."
  }],
  "verder": [
    { "titel": "Kleiner onderwerp", "periode": "oktober en november", "tekst": "Eén zin." }
  ]
}]
```

Alleen `naam` en per onderwerp `titel` zijn verplicht; laat een veld weg als je er niets betrouwbaars over weet. Een thema mag ook alleen een lijst `verder` hebben.

- **naam**: een soort werk, zoals de gebruiker het zelf zou noemen. Thema's staan in volgorde van gewicht; meestal klantwerk eerst.
- **titel**: zoals de gebruiker het onderwerp noemt, gevolgd door wat het was. Hooguit een regel.
- **periode**, **rol**, **voor**: komen samen op één regel onder de titel. Houd ze kort. Het jaartal hoeft er niet bij.
- **tekst**: 40 tot 90 woorden, liefst één alinea. Eerst de vraag of aanleiding in één zin, dan wat de gebruiker deed, in werkwoorden: in kaart gebracht, ontworpen, geschreven, getest, begeleid. Noem het team of de samenwerking in een bijzin als dat ertoe doet.
- **resultaat**: één zin over wat er aantoonbaar ligt: een opgeleverd document, een werkend hulpmiddel, een besluit, een gegeven training. Dit veld komt in een kader en valt dus op. Zet er niets in wat niet uit de bronnen blijkt; weet je de afloop niet, laat het veld dan weg of zet er één `[CHECK: ...]` bij.
- **verder**: onderwerpen die het vermelden waard zijn maar geen eigen blok krijgen. Titel, periode en één zin.

Binnen een thema staat het zwaarste onderwerp bovenaan.

### vooruitblik

```json
"vooruitblik": {
  "tekst": "Eén of twee inleidende zinnen.",
  "punten": ["Werk dat doorloopt in het nieuwe jaar.", "Een plan dat de gebruiker zelf heeft genoemd."]
}
```

Optioneel. Alleen werk waarvan uit de bronnen blijkt dat het doorloopt en plannen die de gebruiker zelf heeft uitgesproken. Het gaat over het werk, niet over persoonlijke doelen. Vind je niets, laat het onderdeel dan weg.

## 4. Vaste teksten aanpassen

```json
"meta": { "labels": { "verslag": "Halfjaarverslag", "vooruitblik": "Het tweede halfjaar" } }
```

De labels die je kunt overschrijven: `verslag`, `inKort`, `hoogtepunten`, `resultaat`, `verder` en `vooruitblik`. Gebruik dit voor een andere periode of een andere taal. Een ander maximum aantal pagina's geef je mee met `--max` of met `meta.max_paginas`, alleen als de gebruiker daar zelf om vraagt.

Aan kleur, letter en indeling valt niets te kiezen; zie `references/huisstijl.md`.

## 5. Veelgemaakte fouten

- Te veel willen vertellen. Meer dan twaalf uitgewerkte onderwerpen past niet; de rest hoort onder `verder`.
- Een resultaat dat stelliger is dan de bron: "succesvol afgerond" terwijl alleen blijkt dat eraan gewerkt is.
- Tekst over de bron of de totstandkoming: "in de gesprekken is te zien dat", aantallen gesprekken, of een zin over het gebruik van het AI-systeem. Het verslag gaat alleen over het werk.
- Beschouwingen over de persoon in plaats van het werk: wat goed ging, wat beter kan, wat iemand van plan is te leren.
- Een `"` binnen tekst zonder backslash, of een komma na het laatste item: ongeldige JSON.
- Em dashes: het script waarschuwt. Vervang ze door een komma, dubbele punt of nieuwe zin.
- Inkorten door de opmaak aan te passen. De opmaak ligt vast; kort de tekst in.
