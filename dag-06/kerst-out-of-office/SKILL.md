---
name: kerst-out-of-office
description: Schrijft drie grappige out-of-office berichten voor de feestdagen (één op rijm en twee andere grappige, alle drie in kerstsfeer), volledig gepersonaliseerd met wat het AI-systeem al over de gebruiker weet uit memory. De gebruiker hoeft alleen te zeggen wanneer hij of zij weg is. Gebruik deze skill altijd als iemand een out-of-office, afwezigheidsmelding, automatisch antwoord of autoreply wil voor de kerstvakantie, de feestdagen, oud en nieuw of december, ook als het woord "skill" niet valt of als iemand alleen zegt "ik ben er met kerst niet, regel mijn afwezigheidsbericht".
---

# Kerst out-of-office

Schrijf drie grappige afwezigheidsberichten voor de feestdagen. Geen serieuze variant, ook niet "voor de zekerheid". De gebruiker geeft alleen de data. Alles wat het bericht persoonlijk maakt, haal je uit wat je al over de gebruiker weet.

## Wat de gebruiker ingeeft

Alleen **wanneer** hij of zij afwezig is (van, tot en met, of "vanaf vrijdag tot na oud en nieuw").

Ontbreken de data, vraag dan alleen daarnaar. Vraag **niet** wat de gebruiker gaat doen, niet naar hobby's, niet naar een waarnemer en niet naar de gewenste toon. Dat verzin je zelf op basis van memory.

## Eerst: memory raadplegen

Kijk voordat je schrijft wat het systeem over de gebruiker weet: memory, profiel, voorkeuren, eerdere gesprekken. Heb je een tool om memory te lezen of eerdere chats te doorzoeken, gebruik die dan. Je zoekt grondstof voor grappen:

| Gegeven | Waarvoor |
|---|---|
| Naam | Ondertekening, rijmwoord |
| Functie, organisatie, vakgebied | Vakgrappen en jargon |
| Lopende projecten en stokpaardjes | Herkenbare knipoog voor collega's |
| Hobby's, sport, interesses | Wat de gebruiker "vast gaat doen" in de vakantie |
| Typische uitspraken of gewoontes | Zelfspot |
| Collega of team dat waarneemt | Verwijzing bij spoed |
| Taal | Zelfde taal als de gebruiker gebruikt |

Bedenk hieruit zelf wat de gebruiker tijdens de feestdagen waarschijnlijk uitspookt en overdrijf dat. Iemand die traint voor een triathlon "zwemt baantjes in de glühwein", iemand die altijd met AI bezig is "laat de kerstboom optuigen door een agent". Elk van de drie berichten gebruikt een ander stukje uit memory, zodat ze niet drie keer dezelfde grap maken.

Gebruik dit stil. Zeg niet "volgens mijn memory" en som niet op wat je weet. Het bericht moet lezen alsof de gebruiker het zelf schreef op een goede dag.

Weet je weinig of niets over de gebruiker, stel dan nog steeds geen vragen. Schrijf drie grappige berichten met algemene feestdagenhumor (oliebollen, foute kersttrui, kerstdiner met schoonfamilie in het algemeen) en zet `[naam]` en `[contact bij spoed]` als placeholder.

## Privacy: het bericht gaat naar iedereen

Een out-of-office wordt verstuurd naar elke afzender, ook klanten, onbekenden en spam. Dat memory iets weet, betekent niet dat het in het bericht hoort.

- Gebruik werkcontext en onschuldige interesses (sport, eten, hobby's, films).
- Noem geen gezondheid, geloof, geldzaken, namen van partner of kinderen, woonplaats of adres, ook niet als dat in memory staat.
- Schrijf niet dat het huis leeg staat of waar de gebruiker precies verblijft.
- Noem geen klantnamen of vertrouwelijke projecten. Een vakgebied of een intern stokpaardje mag, een dossier niet.
- Maak grappen over de gebruiker zelf, de Kerstman en het vak. Niet over collega's bij naam, klanten of de werkgever.
- Noem een collega als waarnemer alleen als memory daar duidelijk over is. Bij twijfel: een algemeen adres of nummer van de organisatie, of een placeholder.

## De drie berichten

Alle drie grappig, alle drie in kerstsfeer, alle drie met dezelfde feiten.

1. **Op rijm**: een kort gedicht van 6 tot 10 regels, in de traditie van het sinterklaasgedicht. Gepaard rijm, lekker ritme, rijmdwang mag hoorbaar zijn want dat is deel van de grap. De terugkeerdatum en het contact bij spoed staan in het gedicht zelf of in één regel eronder.
2. **Grappig, vorm A** en 3. **Grappig, vorm B**: kies twee verschillende vormen uit de lijst hieronder, of verzin er zelf een die beter bij deze gebruiker past. Wissel af, zodat de skill niet elke keer hetzelfde oplevert.

| Vorm | Idee |
|---|---|
| Vakparodie | Het bericht in het jargon van het eigen vak: disclaimer, wetsartikel, foutmelding, sprintplanning, verkooppitch |
| Bericht van de waarnemer | Een rendier, kerstelf of de kerstboom beantwoordt de mail namens de gebruiker |
| Nepformeel | Overdreven ambtelijke kennisgeving of persbericht over de afwezigheid |
| Weerbericht of verkeersinformatie | "Kans op reactie: 0%, vanaf 4 januari opklaringen" |
| Recept | Ingrediënten en bereidingswijze van een geslaagde kerstvakantie |
| Veelgestelde vragen | Drie korte Q&A's ("Leest u mijn mail? Nee.") |
| Onderhandeling | De gebruiker doet de afzender een bod: wachten tot januari in ruil voor een oliebol |
| Systeemmelding | Statuspagina, laadbalk of 404 voor een mens |

Kwaliteitslat voor de humor:

- Specifiek wint van algemeen. Een grap die alleen over déze persoon kan gaan is beter dan een woordgrap met "ho ho ho".
- Eén goede vondst per bericht, consequent doorgevoerd, werkt beter dan vijf losse grapjes.
- Zelfspot ja, cynisme over werk of klanten nee. Een klant moet erom kunnen lachen.

## Wat in elk bericht staat

- De exacte **datum van terugkeer** (reken "tot en met" om naar de eerste werkdag daarna en sla weekend en feestdagen over).
- Dat mail in de tussentijd niet gelezen wordt.
- Waar de afzender terechtkan bij spoed.
- Een kerst- of nieuwjaarswens.
- Ondertekening met de naam van de gebruiker.

Hoe gek het bericht ook is, deze informatie moet in één oogopslag te vinden zijn. Maximaal 100 woorden per bericht.

## Uitvoer

Geef per bericht een kopje met een eigen, passende titel, daaronder de onderwerpregel en het bericht in een codeblok zodat het direct te kopiëren is. Sluit af met maximaal één regel over placeholders of aannames die de gebruiker moet nalopen. Leg de grappen niet uit.

Schrijf in de taal van de gebruiker. Geen em dashes. Maximaal één emoji per bericht.

## Voorbeeld

Invoer: "Ik ben weg van 21 december tot en met 3 januari."
Bekend uit memory: Sanne, privacyjurist bij een adviesbureau, bakt graag, loopt hard, team Privacy neemt waar.

### Op rijm

```
Onderwerp: Afwezig t/m 3 januari (op rijm, sorry)

Uw mail kwam binnen, dat is fijn,
maar Sanne is er niet, zij bakt een trein
van oliebollen, deeg tot aan haar kin,
en rent ze er daarna weer hijgend in.

Geen DPIA die haar nu nog bereikt,
geen cookie die niet op een kerstkrans lijkt.
Vanaf maandag 4 januari is zij er weer.
Tot dan: team Privacy helpt u, keer op keer.

Fijne dagen!
Sanne (privacy@[organisatie].nl bij spoed)
```

### Verwerkingsregister van mijn kerstvakantie

```
Onderwerp: Afwezig wegens verwerking van oliebollen

Beste afzender,

Doel van de verwerking: deeg.
Grondslag: gerechtvaardigd belang (het mijne).
Bewaartermijn oliebollen: uiterst kort.
Ontvangers van uw mail: niemand, tot en met 3 januari.

U kunt uw recht op een antwoord uitoefenen vanaf maandag 4 januari.
Bezwaar of spoed? privacy@[organisatie].nl.

Fijne feestdagen!
Sanne
```
