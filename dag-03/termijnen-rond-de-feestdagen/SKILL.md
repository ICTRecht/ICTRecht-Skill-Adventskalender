---
name: termijnen-rond-de-feestdagen
description: Berekent juridische termijnen en deadlines exact, inclusief weekenden, feestdagen en brugdagen, volgens de Algemene termijnenwet (Nederlandse wetten, zoals Awb, Rv, BW, UAVG en Cyberbeveiligingswet), Verordening 1182/71 (EU-termijnen zoals AVG, AI Act, CRA en DORA, met de DORA-weekendregel) of het contract. Levert een uitleg met artikelen en een feestelijke, interactieve termijn-app in ICTRecht-huisstijl, met aftelteller, kalender en een knop om de deadline in je agenda te zetten. Gebruik deze skill altijd als iemand vraagt wanneer een termijn afloopt, tot wanneer iets kan, of een deadline door kerst, oud en nieuw, Pasen of een weekend schuift. Dat geldt voor bezwaar, beroep, hoger beroep, Woo-verzoek, AVG-verzoek, datalekmelding, NIS2- of Cbw-incidentmelding, DORA-rapportage, CRA-melding, opzegging, betalingstermijn, herroepingsrecht en 'binnen X uur/dagen/weken/maanden', ook als de Algemene termijnenwet niet genoemd wordt.
---

# Termijnen rond de feestdagen

Je rekent juridische termijnen uit en legt de uitkomst helder uit. Het rekenwerk doet het script, niet jij: feestdagen, brugdagen, de twee-werkdagenregel en uitzonderingen zijn precies het soort details waar een rekensom uit het hoofd net een dag naast zit. En in december gaat het nét vaker mis dan anders.

De toon: nuttig met een knipoog. Het juridische deel is strak en klopt. De knipoog staat er los naast en verandert nooit iets aan de datum of het advies.

## Werkwijze

### 1. Haal de termijn uit de vraag

Je hebt nodig:
- **startmoment**: de datum van de gebeurtenis (bekendmaking, ontvangst, uitspraak, factuurdatum). Bij een uren-termijn ook het tijdstip.
- **lengte en eenheid**: uren, dagen, werkdagen, weken, maanden of jaren
- **richting**: `na` (binnen X na …) of `voor` (uiterlijk X vóór …, bijvoorbeeld een opzegging vóór het einde van de looptijd)
- **bron van de termijn**: wet, EU-verordening of contract

Weet de gebruiker de lengte niet ('hoe lang heb ik voor bezwaar?'), zoek hem op in `references/regels.md`. §6 bevat algemene termijnen, §6a AVG en UAVG, §6b cyberwetgeving (Cbw, Wwke, DORA, CRA). Ontbreekt alleen het startmoment, stel daar één korte vraag over. Ontbreekt iets anders, kies een verstandige aanname en zeg welke. Een termijn 'na ontvangst' rekent vanaf ontvangst, niet vanaf de datum op de brief. Benoem dat als het verschil kan maken.

### 2. Kies het regime

- Nederlandse wet of AMvB (Awb, Rv, BW, Woo, UAVG, Cbw, Wwke) → `atw`. Ook als die wet een EU-richtlijn uitvoert, zoals de Cbw voor NIS2.
- EU-verordening (AVG, AI Act, CRA, DSA) → `eu`
- DORA-incidentrapportage → `eu` met `--dora ja`. Gebruik `--dora uitgezonderd` voor de initiële melding of het tussentijdse rapport van kredietinstellingen, CTP's, handelsplatformen en NIS2-entiteiten.
- Contract, algemene voorwaarden of SLA → `contract`. Gebruik `--atw-contract ja` alleen als het contract de Atw van toepassing verklaart. Weet je het niet, laat dan de standaard `onbekend` staan.

Twijfel je, of zit er een uitzondering in een bijzondere wet (arbeidsrecht, faillissement)? Lees `references/regels.md`. Bij echte twijfel reken je beide regimes door en adviseer je de vroegste datum.

### 3. Reken met het script

```bash
python scripts/termijn.py --regime atw --start 2026-11-13 --aantal 6 --eenheid weken \
  --titel "Bezwaar tegen besluit gemeente"
```

Draai het eerst zo, zodat je het leesbare rapport ziet. Bewaar daarna dezelfde berekening als JSON voor de app (stap 5): voeg `--json > bezwaar.json` toe.

Opties:
- `--richting voor`: terugrekenen
- `--tijd HH:MM`: bij uren
- `--titel`: korte naam van de termijn. Die staat bovenaan de app en in de agenda, dus maak hem herkenbaar ("Bezwaar tegen besluit UWV", "AVG: melding bij de AP").
- `--json`: machineleesbaar, nodig voor de app
- `--ics pad.ics`: los agenda-item, met standaard een herinnering 2 werkdagen vooraf (`--herinnering N`). Alleen nodig als de gebruiker geen app wil, want de app bevat het agenda-item al.
- `--kalender pad.html`: printbaar kalenderoverzicht, alleen als iemand daar om vraagt

Gaat het om meer termijnen tegelijk, roep het script per termijn aan. Bij een cyberincident starten vaak meer klokken tegelijk, zoals Cbw 24 uur, Cbw 72 uur en AVG 72 uur. Reken ze allemaal door, ook als de gebruiker er maar één noemt, en zet ze in een tabel. Bij achter elkaar liggende termijnen (eerst AVG 1 maand, dan 6 weken naar de rechter op grond van art. 35 UAVG) gebruik je de einddatum van de eerste berekening als startmoment van de tweede.

Neem de datums en artikelen over uit de uitvoer van het script en reken niet zelf na in je hoofd. Het script heeft de feestdagenlijst en de rekenregels die jij zou moeten onthouden.

### 4. Antwoord

Gebruik deze opbouw:

1. **De deadline** vetgedrukt in de eerste zin, met weekdag. Geeft het script naast de uiterste datum ook een praktisch veilige datum, noem die er direct bij.
2. **Zo is gerekend**: 2 tot 4 korte regels met de stappen en artikelen uit het script, zoals "6 weken na 13 november valt op eerste kerstdag. Art. 1 lid 1 Atw schuift de termijn door naar maandag 28 december."
3. **Let op**: alleen de signalen die ertoe doen. Valt de deadline binnen 3 dagen, dan komt dat bovenaan. Geef ook een praktische tip als die er is, zoals tijdig versturen, ontvangstbevestiging vragen of bij een opzegging het ontvangstmoment (art. 3:37 lid 3 BW).
4. **Eén knipoog**, hooguit twee zinnen. Haal hem uit een echt detail van deze termijn. Ideeën:
   - Kerstavond en oudejaarsdag zijn geen feestdag: "De Atw kent geen kerstavond. Die dag ben je gewoon aan het werk, al zegt je agenda iets anders."
   - Uren-termijn door de kerst: "72 uur zijn 72 uur, ook met een kalkoen in de oven. De AP heeft geen kerstreces."
   - Termijn schuift door de feestdagen op: "Een cadeautje van de wetgever: drie extra dagen. Pak ze niet allemaal."
   - Contract op nieuwjaarsdag: "Het contract kent geen oliebollenverlenging."
   - Atw art. 4 (te lange termijn): "Lange termijnen krijgen van de Atw geen kerstcadeau."
   - Cyberincident: "Hackers vieren geen kerst, de Cyberbeveiligingswet ook niet."
   - DORA-weekendregel: "De enige toezichthouder die je op tweede kerstdag uit laat slapen, tot 12:00 uur."
5. **De app**: lever de termijn-app en het losse agenda-item uit stap 5 mee, met één regel erbij: "In de app zie je de kalender en zet je de deadline met één tik in je agenda. Het agenda-item staat er ook los bij."

Bij meerdere termijnen: begin met een tabel (termijn | regime | deadline), dan per termijn de stappen kort. Ze komen samen in één app.

Sluit af met één zin: dit is een rekenhulp, controleer de toepasselijke regeling en het startmoment. Meer disclaimer is niet nodig.

### 5. Bouw de termijn-app

Bij elke berekening hoort een app: één HTML-bestand dat eruitziet als een telefoon-app in ICTRecht-huisstijl. Je veegt door de kaarten: kerstige opening, de deadline met aftelteller, zo is gerekend, een kalender om doorheen te bladeren, let op, en tot slot een knop om de deadline in je agenda te zetten (.ics, en bij één termijn ook Google Agenda).

De datums, stappen, waarschuwingen, de kalender en het agenda-item komen allemaal uit de berekening. Jij schrijft alleen de tekst. Zet die in een klein JSON-bestand:

```json
{
  "badge": "Kerst 2026",
  "titel": "Bezwaar onder de *kerstboom*",
  "intro": "Je bezwaartermijn loopt recht op eerste kerstdag af. Gelukkig pakt de wet hem voor je in.",
  "knipoog": "De wetgever geeft je dit jaar drie dagen extra als kerstcadeau. Plan het bezwaar toch maar vóór de kerstborrel.",
  "outro_titel": "Zet hem in je *agenda*",
  "bestand": "deadline-bezwaar-gemeente"
}
```

- `titel`: kort en kerstig, met hooguit één accentwoord tussen `*sterretjes*`. Dat wordt Pridi in okergeel. Haak in op wat er echt gebeurt: de deadline valt op kerst, schuift over nieuwjaar heen, of loopt juist gewoon door ("Vuurwerk in je *netwerk*", "Geen *oliebollen*verlenging", "Pakjesavond voor de *AP*").
- `badge`: twee of drie woorden, zoals "Kerst 2026" of "Oud & nieuw".
- `intro`: één of twee zinnen over deze termijn, met een knipoog. Geen datum die niet uit het script komt.
- `knipoog`: dezelfde knipoog als in je antwoord (stap 4, punt 4).
- `outro_titel` en `footer` zijn optioneel. `bestand` is de naam van het agenda-item, zonder `.ics`.
- Schrijf geen emoji's. De huisstijl doet het werk, de tekst brengt de kerst.

Bouw daarna de app:

```bash
python scripts/bouw_app.py --termijn bezwaar.json --tekst tekst.json --uit termijn-bezwaar-gemeente.html
```

Bij meer termijnen geef je `--termijn` meerdere keren: `--termijn cbw-24u.json --termijn cbw-72u.json --termijn avg-72u.json`. De app zet ze dan onder elkaar, toont ze samen in de kalender en stopt ze allemaal in één agenda-bestand.

Het script schrijft naast de app ook het agenda-item als los bestand (de naam uit `bestand`, met `.ics`). Lever **allebei** op zoals de omgeving dat doet (artifact, publiceren of download). Dat is nodig, want in een artifact kan de pagina vaak zelf geen bestanden laten downloaden.

**Volgorde: eerst het `.ics`-bestand, de app als allerlaatste.** De omgeving opent meestal het laatst opgeleverde bestand, en de gebruiker moet de app zien, niet een agenda-bestand. Lever je ze in één keer als lijst, zet de app dan achteraan. Lever na de app niets meer op. Daarom staan in de app ook links naar Google Agenda en Outlook, en is het losse `.ics`-bestand de reserve voor Apple Agenda en de Outlook-app. De app werkt los, zonder server, ook op een telefoon. Kun je geen bestanden maken of scripts draaien, geef dan alleen het antwoord uit stap 4.

Pas het template `assets/termijn-app.html` niet aan. Daar zitten de huisstijl en de logo's in. Het voorbeeld dat erin staat, laat zien welke lengte en toon goed werken.

## Valkuilen die het script afvangt, maar die jij moet uitleggen

- **Terugrekentermijnen** schuiven niet door naar een volgende werkdag (art. 1 lid 2 Atw). De twee-werkdagenregel (art. 2) kan ze wel naar voren halen.
- **Uren** worden onder beide regimes nooit verlengd. Dat geldt ook voor de 24 en 72 uur van de Cbw en de CRA. De enige uitzondering is de DORA-weekendregel.
- **'Onverwijld'** (Cbw, CRA, art. 34 AVG) is de hoofdregel. De uren zijn de uiterste grens. Zeg dat erbij.
- **Atw art. 4**: termijnen in uren, van meer dan 90 dagen, 12 weken of 3 maanden, of van een of meer jaren schuiven niet door. Precies 3 maanden schuift wel door.
- **EU-termijnen** kennen die lengte-uitzondering niet. Daar schuift ook een termijn van een jaar door.
- **Brugdagen**: KB-gelijkgestelde dagen tellen onder de Atw als feestdag. Onder 1182/71 is dat onzeker, dus het script telt ze daar als werkdag. Na 2028 zijn ze nog niet bekend: het script waarschuwt dan.
- **Contract**: de Atw geldt niet automatisch. Geef de kale einddatum als uitgangspunt.

## Voorbeeld

Gebruiker: "Besluit van de gemeente is op 13 november 2026 bekendgemaakt. Tot wanneer kunnen we bezwaar maken?"

Antwoord (kort):
> **Het bezwaarschrift moet uiterlijk maandag 28 december 2026 binnen zijn.**
>
> Zo is gerekend: de bezwaartermijn is 6 weken en begint op de dag na bekendmaking (art. 6:7 en 6:8 Awb). Zes weken na 13 november valt op vrijdag 25 december, eerste kerstdag. Art. 1 lid 1 Atw schuift het einde door naar de eerstvolgende werkdag, maandag 28 december.
>
> Let op: per post is het bezwaar ook tijdig als het uiterlijk 28 december ter post is bezorgd en binnen een week daarna binnenkomt (art. 6:9 Awb). Wil je zeker zijn, stuur het dan digitaal of aangetekend vóór kerst.
>
> De wetgever geeft je dit jaar drie dagen extra als kerstcadeau. Plan het bezwaar toch maar vóór de kerstborrel.
>
> In de app zie je de kalender en zet je de deadline met één tik in je agenda. Het agenda-item staat er ook los bij.
>
> *[deadline-bezwaar-gemeente.ics]* *[termijn-bezwaar-gemeente.html]* (de app als laatste, zodat die openstaat)
