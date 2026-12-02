# Schema van glazenbol.json

Het bouwscript leest één JSON-bestand en maakt daar het hele document van. Alle opmaak zit in het script; jij levert alleen inhoud. Een volledig, werkend voorbeeld staat in `assets/voorbeeld-glazenbol.json`: gebruik dat als maatstaf voor lengte en toon en vervang alle inhoud. Alle feiten, data, regelingen en bronnen in dat voorbeeld zijn verzonnen; neem er niets uit over.

Inhoud van dit bestand:

1. Overzicht van de onderdelen
2. Opmaak binnen tekst
3. Onderdelen in detail
4. Huisstijl en aanpassingen
5. Veelgemaakte fouten

## 1. Overzicht

| Sleutel | Verplicht | Wordt in het document |
|---|---|---|
| `meta` | ja | Voorblad en voettekst |
| `kerncijfers` | nee | Maximaal 4 tegels bovenaan hoofdstuk 1 |
| `stelling` | aanbevolen | Eén zin die het hele document samenvat, groot in hoofdstuk 1 |
| `visie` | aanbevolen | De kern in twee tot vier alinea's, hoofdstuk 1 |
| `terugblik` | aanbevolen | Hoofdstuk 2: wat het afgelopen jaar liet zien |
| `themas` | ja | Hoofdstuk 3: de eigenlijke glazen bol, één blok per thema |
| `radar` | nee | Compacte tabel "Ook op de radar" aan het eind van hoofdstuk 3 |
| `bewegingen`, `wildcards` | aanbevolen | Hoofdstuk 4: de grote lijnen en wat het beeld kan omgooien |
| `agenda` | aanbevolen | Hoofdstuk 5: kalender per thema en lijst per kwartaal |
| `koers` | aanbevolen | Hoofdstuk 6: wat de gebruiker ermee gaat doen |
| `bronnen` | zodra je een feit noemt | Bijlage met genummerde bronnen |
| `verantwoording` | aanbevolen | Bijlage: basis, dekking, beperkingen |

Drie onderdelen maakt het script zelf:

- **De belangrijkste verwachtingen** in hoofdstuk 1: alle verwachtingen met `"kern": true` (maximaal 10). Markeer je er geen, dan komt de eerste verwachting van elk thema in de tabel.
- **Nog aan te vullen**: elke `[AANVULLEN: ...]`, `[KEUZE: ...]` en `[CHECK: ...]` uit de tekst, met de plek waar die staat.
- **Scorekaart** (bijlage): alle verwachtingen met hun nummer en drie lege vakjes, om eind volgend jaar na te lopen.

Verwachtingen worden vanzelf genummerd als `thema.volgnummer` (2.1, 2.2). De inhoudsopgave en de hoofdstuknummers ontstaan ook vanzelf. Een onderdeel dat je weglaat, verschijnt niet.

## 2. Opmaak binnen tekst

In elk tekstveld werkt:

- `**vet**` voor een enkel kernbegrip. Spaarzaam.
- `[AANVULLEN: wat er ontbreekt]` voor iets wat alleen de gebruiker weet: een cijfer uit de eigen praktijk, een voorbeeld dat gedeeld mag worden, een ambitie.
- `[CHECK: wat te controleren]` voor iets wat je wel schrijft maar niet zeker weet: "De leidraad is aangekondigd voor het voorjaar. [CHECK: is de consultatieversie al verschenen?]"
- `[KEUZE: optie A of optie B]` voor een standpunt of beslissing die van de gebruiker is.
- `[bron:id]` voor een verwijzing naar een bron uit de lijst `bronnen`. Wordt in het document een klikbaar nummer. Meerdere mag: `[bron:id1, id2]`.

De eerste drie krijgen een lichte achtergrond en komen in het hoofdstuk "Nog aan te vullen". Gebruik geen andere opmaak (geen markdown-koppen, geen lijsttekens in tekst, geen regeleinden). Waar een veld "tekst of lijst" accepteert, wordt elk item van de lijst een eigen alinea of punt.

## 3. Onderdelen in detail

### meta

```json
"meta": {
  "jaar": 2027,
  "basisjaar": 2026,
  "naam": "Voornaam Achternaam",
  "functie": "Functietitel",
  "organisatie": "Organisatie",
  "vakgebied": "Het vakgebied in een paar woorden",
  "basis": "Mijn werk van 1 januari t/m 26 november 2026",
  "datum": "26 november 2026",
  "ondertitel": "Trends en verwachtingen voor mijn vakgebied",
  "status": "Concept, nog na te lopen"
}
```

`jaar` is het horizonjaar: het jaar waarover de glazen bol gaat. Het komt groot op het voorblad, achter "Jouw glazen bol voor", en is verplicht, net als `naam`. `basisjaar` is het jaar waarop het is gebaseerd (standaard `jaar` min één); het komt terug in koppen als "Wat ik in 2026 zag". `basis` staat op het voorblad achter "Gebaseerd op". Laat `status` op "Concept, nog na te lopen" tot de gebruiker het document heeft nagelopen: de verwachtingen dragen zijn naam.

### kerncijfers

```json
"kerncijfers": [
  { "waarde": "6", "label": "thema's uitgewerkt" },
  { "waarde": "17", "label": "verwachtingen voor 2027" }
]
```

Maximaal vier. Alleen getallen die je hebt geteld, of een schatting met "±". Goede kandidaten: aantal thema's, aantal verwachtingen, aantal momenten op de agenda, aantal teruggeziene gesprekken. Geen marktcijfers of percentages uit bronnen: die horen met bron in de tekst.

### stelling en visie

```json
"stelling": "Eén zin. De these van het hele document.",
"visie": ["Alinea 1.", "Alinea 2.", "Alinea 3."]
```

De **stelling** is de zin die iemand onthoudt en waar hij het mee oneens kan zijn. Geen samenvatting van alle thema's, maar de beweging die erdoorheen loopt. Schrijf haar als laatste, als de thema's af zijn.

De **visie** is het stuk dat iedereen leest: twee tot vier alinea's in de ik-vorm. Eerst wat het afgelopen jaar liet zien, dan waar het komend jaar heen gaat, dan wat dat voor het eigen werk betekent. Geen opsomming van thema's.

### terugblik

```json
"terugblik": {
  "tekst": ["Een of twee alinea's: waar ging het jaar over en waarom deze thema's."],
  "grafiek": {
    "titel": "Waar mijn jaar over ging",
    "toelichting": "Wat het getal wel en niet zegt.",
    "eenheid": "gesprekken",
    "items": [{ "label": "Korte themanaam", "waarde": 62 }]
  },
  "vorige": [
    { "verwachting": "Wat ik vorig jaar verwachtte", "uitkomst": "uitgekomen", "toelichting": "Waar dat uit blijkt." }
  ]
}
```

Kort houden: dit hoofdstuk verantwoordt waar de thema's vandaan komen, het is geen jaarrapportage. De grafiek is een set horizontale staven, drie tot acht, geschaald op de grootste waarde. Gebruik alleen getallen die je hebt geteld.

`vorige` vul je alleen als de gebruiker een eerdere glazen bol of een ingevulde scorekaart heeft aangeleverd. Waarden voor `uitkomst`: "uitgekomen", "deels", "niet uitgekomen", "nog open". Wees hier even eerlijk als bij de rest: een gemiste verwachting is leerzamer dan een geslaagde.

Heeft een thema het veld `basis` (zie hieronder), dan maakt het script in dit hoofdstuk ook de tabel "Waar de thema's op steunen".

### themas

```json
"themas": [{
  "titel": "Volledige naam van het thema",
  "kort": "Korte naam",
  "basis": "Waar ik het tegenkwam: soort werk, aantal trajecten.",
  "stelling": "Eén zin: mijn these voor dit thema.",
  "gezien": ["Observatie uit mijn eigen werk.", "Nog een."],
  "vaststaand": [
    { "wanneer": "1 juli 2027", "tekst": "Wat er dan gebeurt.", "bron": "id-van-de-bron" }
  ],
  "verwachtingen": [
    {
      "tekst": "Toetsbare uitspraak over het komende jaar.",
      "omdat": "De redenering: een signaal uit het eigen werk plus een ontwikkeling van buiten.",
      "zekerheid": "middel",
      "termijn": "eind 2027",
      "kern": true,
      "bron": "id-van-de-bron"
    }
  ],
  "betekenis": [
    { "titel": "Voor opdrachtgevers", "tekst": "Wat zij ermee moeten." },
    { "titel": "Voor mijn werk", "tekst": "Wat ik ermee moet." }
  ],
  "signalen": ["Waaraan ik zie dat het deze kant op gaat."],
  "aanvullen": ["Losse vraag aan de gebruiker over dit thema."]
}]
```

`titel` en minstens één verwachting zijn verplicht. Het script waarschuwt als `gezien` ontbreekt, als een verwachting geen `zekerheid` of `omdat` heeft en als een vaststaand punt geen bron heeft.

- **titel**: een ontwikkeling, geen project en geen klant. "Verzoeken die met AI zijn geschreven", niet "Opdracht gemeente X".
- **kort**: maximaal ongeveer 28 tekens. Komt in tabellen, de kalender en de scorekaart. Gebruik in `agenda[].thema` exact dezelfde tekst.
- **basis**: één regel over waar de gebruiker het thema tegenkwam. Soorten werk en aantallen, geen klantnamen als het document de organisatie uit gaat.
- **stelling**: de these voor dit thema. Stellig, in één zin, en zo dat een vakgenoot het ermee oneens kan zijn.
- **gezien**: twee tot vier observaties uit het eigen werk van het basisjaar. Dit is wat de glazen bol persoonlijk maakt: niet wat iedereen in de krant las, maar wat de gebruiker zelf aan tafel zag. Alleen wat uit de gesprekken blijkt.
- **vaststaand**: nul tot vier feiten over het komende jaar: een wet die in werking treedt, een deadline, een aangekondigde publicatie, een contract dat afloopt. Elk met `wanneer` en `bron`. Geen bron gevonden, dan `[CHECK: ...]` in de tekst of weglaten. Is er niets wat vaststaat, laat het veld dan weg: dat is ook informatie.
- **verwachtingen**: twee tot vier per thema. Zie SKILL.md, stap 8, voor wat een goede verwachting is.
  - `tekst`: de uitspraak, in één zin, toetsbaar aan het eind van het jaar.
  - `omdat`: één of twee zinnen. De redenering, geen herhaling.
  - `zekerheid`: `"hoog"` (vrijwel zeker, ruim acht op de tien), `"middel"` (waarschijnlijk, zes à acht op de tien) of `"laag"` (mogelijk, drie à zes op de tien).
  - `termijn`: kort. "Q2", "eerste helft", "eind 2027", "heel 2027".
  - `kern`: `true` voor de verwachtingen die in het overzicht van hoofdstuk 1 moeten. Vijf tot acht in het hele document.
  - `bron` of `bronnen`: optioneel, als de redenering op een bron leunt.
- **betekenis**: twee of drie punten, als tekst of als `{ titel, tekst }`. Wat volgt hieruit voor klanten, voor de organisatie, voor het eigen werk. Komt in een kader.
- **signalen**: twee of drie dingen waaraan de gebruiker in de loop van het jaar kan zien of de verwachting uitkomt. Concreet en waarneembaar.
- **aanvullen**: losse vragen aan de gebruiker. Elk item wordt een gemarkeerde regel.

Volgorde: het thema waar de gebruiker het meest mee bezig was of waar het meest gaat gebeuren eerst.

### radar

```json
"radar": [{ "titel": "Onderwerp", "verwachting": "Eén zin.", "zekerheid": "middel", "termijn": "eerste helft" }]
```

Voor thema's die de gebruiker wel heeft gekozen maar die geen eigen blok dragen, en voor alles boven de acht thema's. Eén zin per onderwerp. Deze verwachtingen komen niet op de scorekaart.

### bewegingen en wildcards

```json
"bewegingen": [{ "titel": "Van regels naar werkwijzen", "tekst": "Wat over meerdere thema's heen terugkomt." }],
"wildcards": [{ "titel": "Een gebeurtenis die het beeld omgooit", "tekst": "Wat er dan verandert en voor welke verwachtingen." }]
```

- **bewegingen**: twee tot vier patronen die door de thema's heen lopen. Dit hoofdstuk moet iets zeggen wat niet al in hoofdstuk 3 staat.
- **wildcards**: twee tot vier gebeurtenissen met een kleine kans en een groot gevolg, of onzekerheden waarvan je niet weet welke kant ze op vallen. Noem per wildcard welke verwachtingen dan niet meer kloppen. Dit maakt het document eerlijker en de rest geloofwaardiger.

### agenda

```json
"agenda": [
  { "maand": 7, "wanneer": "1 juli", "wat": "Wat er gebeurt.", "thema": "Korte naam", "status": "vast", "bron": "id" },
  { "kwartaal": 2, "wanneer": "voorjaar", "wat": "Wat er wordt verwacht.", "thema": "Korte naam", "status": "verwacht" },
  { "wat": "Iets waarvan het moment onbekend is.", "thema": "Korte naam", "status": "onzeker" }
]
```

De momenten van het komende jaar op een rij: inwerkingtredingen, deadlines, aangekondigde publicaties, besluiten, congressen. Het script maakt er een kalender per thema van en een lijst per kwartaal.

- `maand` (1 t/m 12) als je de maand weet, anders `kwartaal` (1 t/m 4), anders geen van beide: het punt komt dan onder "Nog zonder datum".
- `wanneer`: de tekst in de eerste kolom ("1 juli", "voorjaar", "Q3").
- `thema`: exact de `kort` van het thema, anders krijgt het punt een eigen rij in de kalender.
- `status`: `"vast"` (officieel vastgesteld, met bron), `"verwacht"` (aangekondigd of aannemelijk) of `"onzeker"`. Het script waarschuwt bij "vast" zonder bron.

### koers

```json
"koers": {
  "inleiding": "Optioneel, één alinea.",
  "inzetten": [{ "titel": "Kort", "tekst": "Waar ik op inzet en waarom." }],
  "loslaten": ["Wat ik minder of niet meer doe."],
  "leren": ["Wat ik moet leren of uitzoeken.", "[AANVULLEN: eigen leerpunten]"],
  "vragen": ["Een vraag die ik nu nog niet kan beantwoorden."]
}
```

De koers is van de gebruiker. Neem op wat logisch uit de thema's volgt en wat hij zelf in gesprekken als plan of wens heeft genoemd. Vul de rest met `[AANVULLEN: ...]` en leg echte keuzes voor met `[KEUZE: ...]`. Elk blok twee tot vier punten; een blok dat je weglaat, verschijnt niet.

### bronnen

```json
"bronnen": [
  { "id": "korte-sleutel", "titel": "Titel van het stuk", "uitgever": "Wie het publiceerde", "datum": "12 september 2026", "url": "https://...", "geraadpleegd": "26 november 2026" }
]
```

Elke bron die je aanhaalt. Het script nummert ze in de volgorde van de lijst en maakt van elke `[bron:id]` en elk veld `bron` een klikbaar nummer. `id` is een korte sleutel zonder spaties. `geraadpleegd` is de dag waarop je de bron zelf hebt geopend: data en plannen verschuiven, de lezer moet kunnen zien van wanneer je kennis is.

Het script stopt bij een verwijzing naar een bron die niet in de lijst staat en waarschuwt bij een bron die nergens wordt aangehaald. Neem alleen bronnen op die je in deze sessie hebt geraadpleegd; verzin geen titels of adressen.

### verantwoording

```json
"verantwoording": {
  "methode": "Hoe het document tot stand kwam.",
  "basis": ["Welk materiaal is gebruikt."],
  "dekking": "Hoeveel gesprekken, over welke periode, en wat niet is gezien.",
  "beperkingen": ["Wat het document daardoor niet laat zien."],
  "niet_opgenomen": ["Thema's of categorieën die er bewust niet in staan."]
}
```

Altijd invullen. De lezer moet kunnen zien dat dit een beeld is vanuit het werk dat via het AI-systeem liep, dat de verwachtingen een voorstel van het AI-systeem zijn dat de gebruiker heeft nagelopen, en op welke dag de bronnen zijn geraadpleegd. Noem in `dekking` de werkelijke aantallen en de vroegste datum die je hebt teruggezien.

## 4. Huisstijl en aanpassingen

Het script past één vaste huisstijl toe; zie `references/huisstijl.md`. Er valt niets te kiezen aan kleur, letter of logo.

Wat je wel kunt aanpassen zijn de vaste teksten, via `meta.labels`. Het label `rapport` is de regel boven het jaartal op het voorblad; samen met het jaartal vormt het de titel ("Jouw glazen bol voor" plus 2027) en zo staat het ook in de voettekst. Wil de gebruiker het document in zijn eigen naam delen, dan kan dat "Mijn glazen bol voor" worden.

```json
"labels": { "rapport": "Onze glazen bol voor", "koers": "Onze koers", "gezien": "Wat we in 2026 zagen" }
```

Alle labels die je kunt overschrijven staan in `scripts/bouw_glazenbol.js` (object `L`). Gebruik dit voor een teamversie (wij-vorm), een andere horizon of een andere taal.

## 5. Veelgemaakte fouten

- Een thema zonder verwachtingen: het script stopt. Een thema waar je niets over durft te zeggen hoort op de radar of nergens.
- `agenda[].thema` wijkt af van de `kort` van het thema: het punt krijgt een eigen rij in de kalender.
- Een `"` binnen tekst zonder backslash, of een komma na het laatste item: ongeldige JSON.
- Regeleinden in een tekstveld: gebruik een lijst.
- Em dashes: het script waarschuwt. Vervang ze door een komma, dubbele punt of nieuwe zin.
- Alle verwachtingen op "middel": het script waarschuwt. Een glazen bol zonder spreiding zegt niets over waar de schrijver zeker van is.
- Een verwachting die niet mis kan gaan ("AI wordt belangrijker") of die niet te toetsen is ("er komt meer aandacht voor").
- Een feit over volgend jaar uit het geheugen, zonder bron van vandaag.
