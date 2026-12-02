# Huisstijl van de glazen bol

Eén vaste stijl, bedoeld voor iedereen: geen logo, geen bedrijfskleuren, alleen letters en kleuren die op elke computer met Word aanwezig zijn. De stijl is vastgelegd in `scripts/bouw_glazenbol.js` (object `S`). Dit bestand beschrijft haar, zodat je er ook buiten het script aan vasthoudt, bijvoorbeeld als de gebruiker om een pdf, een doc in de app of een versie in de chat vraagt.

De glazen bol is familie van de jaarrapportage: dezelfde letters, dezelfde opbouw van pagina's, hetzelfde nachtblauw. Waar de jaarrapportage warm is (terracotta en zand, terugkijken), is de glazen bol koel en licht (zeegroen en mist, vooruitkijken). Het enige warme element is de dageraad op het voorblad.

## Kleuren

| Rol | Naam | Kleur | Gebruik |
|---|---|---|---|
| Hoofdkleur | Nachtblauw | `#1B2A41` | Voorblad, koppen, themabalken, staven, tabellijnen |
| Accent | Zeegroen | `#0E6F6B` | Hoofdstuknummers, labels in kapitalen, nummers van verwachtingen, opsommingstekens, zekerheidsmeter, bronverwijzingen |
| Accent op donker | Licht zeegroen | `#7FD1C4` | Accentlijn op het voorblad, het woord "Thema" in de themabalk |
| Vlak | Mist | `#EFF4F2` | Kerncijfertegels en kaders |
| Vlak, donkerder | Donkere mist | `#DDE7E3` | Het lege deel van een staaf of van de zekerheidsmeter |
| Tekst | Antraciet | `#22262B` | Lopende tekst |
| Secundair | Leigrijs | `#5B6470` | Toelichtingen, voettekst, termijnen |
| Lijn | Koelgrijs | `#D3DAD7` | Haarlijnen tussen rijen |
| Markering | Lichtgeel | `#FFF1C2` | Alleen achter `[AANVULLEN]`, `[CHECK]` en `[KEUZE]` |

De horizon op het voorblad loopt in zes stroken van nacht naar dageraad: `#223A55`, `#2B526B`, `#3A7381`, `#5F9D9A`, `#A5CDBF`, `#F2DFA7`. De laatste, lichtgele strook is de enige plek waar die kleur voorkomt.

De kalender gebruikt vier treden: `#EEF2F0` (niets), `#BFD9D3` (onzeker), `#5FA59B` (verwacht), `#1B2A41` (staat vast).

Verhouding: het wit van de pagina overheerst, nachtblauw draagt de structuur, zeegroen is nooit meer dan een lijn, een nummer, een label of een vakje. Kleur draagt geen betekenis die niet ook in tekst staat: naast de zekerheidsmeter staat altijd het woord, in de agenda staat de status ook als tekst.

Contrast (WCAG): alle tekstcombinaties halen ten minste 4,5:1. Nachtblauw op wit 14,4:1, zeegroen op wit 6,0:1 en op mist 5,4:1, leigrijs op wit 6,0:1 en op mist 5,4:1, wit op nachtblauw 14,4:1, licht zeegroen op nachtblauw 8,1:1.

## Letters

| Letter | Rol | Waar |
|---|---|---|
| Georgia | Koppen en stellingen | Hoofdstuktitels (23 pt), tussenkoppen (14 pt, vet), thematitels, naam op het voorblad. Stellingen cursief (13,5 pt, de hoofdstelling 15 pt) |
| Calibri | Tekst | Lopende tekst (10,5 pt), tabellen, labels, voettekst |
| Calibri Light | Grote getallen | Jaartal op het voorblad, kerncijfers, nummers van verwachtingen |

Georgia en Calibri staan op elke computer met Word, op Windows en Mac. Getallen staan altijd in Calibri. Ontbreekt een letter (bijvoorbeeld in LibreOffice), dan valt het document terug op een letter met dezelfde maten en blijft de opmaak staan.

Labels staan in kleine vette kapitalen met wat extra letterafstand, in zeegroen: "WAT IK VERWACHT", "WAT VASTSTAAT".

## Vaste elementen

- **Voorblad**: een nachtblauw vlak met een korte lichtgroene lijn, de regel "Jouw glazen bol voor" in kapitalen en daaronder het jaartal groot, zodat ze samen de titel vormen. Onderaan het vlak de horizon. Naam, functie en kenmerken staan eronder op wit.
- **Horizon**: zes stroken die naar beneden toe lichter en smaller worden en eindigen in een smalle lichtgele strook. Het is het beeldmerk van de stijl: je kijkt vanuit de nacht naar het licht aan de einder.
- **Hoofdstukkop**: een korte zeegroene lijn met het volgnummer ("01"), daaronder de titel in Georgia. Elk hoofdstuk begint op een nieuwe pagina.
- **Themabalk**: nachtblauwe balk over de volle breedte met "Thema 1" in lichtgroene kapitalen, de titel in wit en rechts het aantal verwachtingen. Thema's lopen door; de balk blijft bij de tekst die volgt.
- **Stelling**: één zin in cursieve Georgia met een zeegroene lijn links. Eén per thema en één voor het hele document.
- **Verwachting**: links het nummer (1.2) groot in zeegroen, in het midden de uitspraak vet met daaronder "Omdat:", rechts de zekerheidsmeter met het woord en de termijn.
- **Zekerheidsmeter**: drie vakjes naast elkaar. Drie gevuld is vrijwel zeker, twee waarschijnlijk, één mogelijk.
- **Kader "Wat dit betekent"**: mistkleurig vlak met een zeegroene lijn links. Ook gebruikt voor wildcards.
- **Kerncijfers**: maximaal vier mistkleurige tegels onder één nachtblauwe lijn.
- **Kalender**: thema's tegen twaalf maanden, getint naar status.
- **Tabellen**: geen gekleurde vlakken. Kolomkoppen in kleine kapitalen boven een nachtblauwe lijn, rijen gescheiden door haarlijnen, tussenkoppen in zeegroene kapitalen.
- **Scorekaart**: tabel met alle verwachtingen en drie lege vakjes (ja, deels, nee).
- **Voettekst**: titel en naam links, paginanummer rechts, boven een haarlijn. Niet op het voorblad.

## Wat je niet doet

- Geen logo's, iconen, emoji's, foto's of illustraties. De naam is speels, de vormgeving niet: geen getekende glazen bol, geen sterren, raketten of pijlen omhoog. Het beeld is de horizon.
- Geen extra kleuren en geen verlopen of schaduwen. De horizon bestaat uit vlakke stroken.
- Zeegroen niet voor lopende tekst of hele vlakken. Het lichtgeel van de horizon nergens anders.
- Geen onderstrepingen en geen tekst in hoofdletters buiten de labels.
- Geen andere letters, ook niet voor citaten of cijfers.

## Buiten Word

Lever je dezelfde inhoud in een andere vorm, houd dan de volgorde van de hoofdstukken, de kleuren en de rolverdeling van de letters aan. Kan de omgeving geen Georgia of Calibri tonen, kies dan een schreefletter voor koppen en een schreefloze voor tekst. In de chat vervallen kleur en letter; de opbouw, de nummering van de verwachtingen, de zekerheid in woorden en de markeringen tussen blokhaken blijven.
