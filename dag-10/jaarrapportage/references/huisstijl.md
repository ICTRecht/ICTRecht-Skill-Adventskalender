# Huisstijl van het jaarverslag

Eén vaste stijl, bedoeld voor iedereen: geen logo, geen bedrijfskleuren, alleen letters en kleuren die op elke computer met Word aanwezig zijn. De stijl is vastgelegd in `scripts/bouw_verslag.js` (object `S`). Dit bestand beschrijft haar, zodat je er ook buiten het script aan vasthoudt, bijvoorbeeld als de gebruiker om een pdf, een doc in de app of een versie in de chat vraagt.

Het karakter: redactioneel en rustig. Veel wit, één donkere kleur die het werk doet, één warm accent dat spaarzaam terugkomt. De tekst is het verslag; er zijn geen grafieken, tijdlijnen of cijfertegels.

## Kleuren

| Rol | Naam | Kleur | Gebruik |
|---|---|---|---|
| Hoofdkleur | Nachtblauw | `#1B2A41` | Titelvlak, koppen, lijn boven de hoogtepunten |
| Accent | Terracotta | `#B5482A` | Hoofdstuknummers, labels in kapitalen, periodes, opsommingstekens, accentlijnen |
| Accent op donker | Licht terracotta | `#E58D6F` | Alleen de accentlijn op het nachtblauwe titelvlak |
| Vlak | Zand | `#F6F2EA` | Hoogtepuntkaarten en resultaatkaders |
| Tekst | Antraciet | `#22262B` | Lopende tekst |
| Secundair | Leigrijs | `#5B6470` | Rol en opdrachtgever, periodes onder "Verder", voettekst |
| Lijn | Warmgrijs | `#D8D3C8` | Haarlijnen in de lijst "Verder" en boven de voettekst |
| Markering | Lichtgeel | `#FFF1C2` | Alleen achter `[AANVULLEN]`, `[CHECK]` en `[KEUZE]` |

Verhouding: het wit van de pagina overheerst, nachtblauw draagt de structuur, terracotta is nooit meer dan een lijn, een nummer of een label. Kleur draagt geen betekenis die niet ook in tekst staat.

Contrast (WCAG): alle tekstcombinaties halen ten minste 4,5:1. Nachtblauw op wit 14,4:1, terracotta op wit 5,4:1 en op zand 4,8:1, leigrijs op wit 6,0:1, wit op nachtblauw 14,4:1.

## Letters

| Letter | Rol | Waar |
|---|---|---|
| Georgia | Koppen | Hoofdstuktitels (18 pt, normaal), onderwerptitels (11,5 pt, vet), naam in het titelvlak |
| Calibri | Tekst | Lopende tekst (10,5 pt), "Het jaar in het kort" (11,5 pt), lijsten, labels, voettekst |
| Calibri Light | Grote cijfers | Het jaartal in het titelvlak |

Georgia en Calibri staan op elke computer met Word, op Windows en Mac. Ontbreekt een letter (bijvoorbeeld in LibreOffice), dan valt het document terug op een letter met dezelfde maten en blijft de opmaak staan.

Labels staan in kleine vette kapitalen met wat extra letterafstand, in terracotta: "HOOGTEPUNTEN", "RESULTAAT", "VERDER".

## Vaste elementen

- **Titelvlak**: een nachtblauw vlak bovenaan de eerste pagina met een korte terracotta lijn, het woord "Jaarverslag" in kapitalen, het jaartal groot, daaronder naam, functie en organisatie en de periode. Er is geen los voorblad: de eerste pagina is meteen inhoud.
- **Openingspagina**: onder het titelvlak "Het jaar in het kort" en de hoogtepunten. De pagina is op zichzelf leesbaar als samenvatting.
- **Hoogtepunten**: zandkleurige kaarten naast elkaar onder één nachtblauwe lijn, met een vette titel en één zin.
- **Hoofdstukkop**: een korte terracotta lijn met het volgnummer ("02"), daaronder de titel in Georgia. Het eerste thema begint op pagina 2; daarna lopen de hoofdstukken door zonder nieuwe pagina.
- **Onderwerp**: titel in Georgia, daaronder één regel met periode (terracotta), rol en opdrachtgever (grijs), dan de tekst.
- **Resultaatkader**: zandkleurig vlak met een terracotta lijn links, het label "Resultaat" en één zin. Alleen voor resultaten.
- **Verder**: lijst in twee kolommen zonder gekleurde vlakken, links titel en periode, rechts één zin, gescheiden door haarlijnen.
- **Voettekst**: titel en naam links, paginanummer rechts, boven een haarlijn. Niet op de eerste pagina.

## Wat je niet doet

- Geen logo's, iconen, emoji's, foto's, grafieken of illustraties.
- Geen extra kleuren en geen verlopen of schaduwen.
- Terracotta niet voor lopende tekst of hele vlakken.
- Geen onderstrepingen en geen tekst in hoofdletters buiten de labels.
- Letter, marges en regelafstand niet verkleinen om tekst passend te krijgen.

## Buiten Word

Lever je dezelfde inhoud in een andere vorm, houd dan de volgorde (openingspagina, thema's, vooruitblik), de kleuren, de rolverdeling van de letters en het maximum van vijf pagina's aan. Kan de omgeving geen Georgia of Calibri tonen, kies dan een schreefletter voor koppen en een schreefloze voor tekst. In de chat vervallen kleur en letter; de opbouw en de markeringen tussen blokhaken blijven.
