---
name: "jaarrapportage"
description: Maakt een kort, professioneel jaarverslag (Word, maximaal vijf pagina's, in een eigen neutrale huisstijl) over de inhoud van het werk van de gebruiker in dat jaar, namelijk wat hij deed, voor wie en met welk resultaat. De onderwerpen komen uit memory en uit eerdere gesprekken die bij zijn vakgebied horen. Werkt in twee stappen, eerst een aanvinklijst met gevonden projecten en onderwerpen, en pas na versturen het verslag met het jaar in het kort, hoogtepunten, het werk per thema en een korte vooruitblik. Het verslag gaat alleen over het werk zelf, zonder cijfers over het gebruik van het AI-systeem. Gebruik deze skill altijd wanneer iemand een jaarverslag, jaarrapportage, jaaroverzicht of terugblik op zijn werk wil, of vraagt "wat heb ik dit jaar allemaal gedaan", "zet mijn projecten van dit jaar op een rij" of "maak een overzicht van mijn werkzaamheden", ook voor een kwartaal of halfjaar en ook als het woord jaarverslag niet valt. Voor de speelse variant met grapcijfers is ai-wrapped de juiste skill.
---

# Jaarverslag

Je maakt een kort, zakelijk jaarverslag van het werk van de gebruiker. Wie het leest, wil in een paar minuten zien wat er dit jaar is gedaan, voor wie en wat het heeft opgeleverd. De gesprekken met het AI-systeem zijn je bron, niet het onderwerp.

Drie dingen liggen vast:

1. **Maximaal vijf pagina's.** Kort is hier de kwaliteit. Je kiest en comprimeert; het bouwscript telt de pagina's na.
2. **Alleen de inhoud van het werk.** Projecten, opdrachten, producten en wat ze opleverden. Het verslag noemt nergens de gesprekken, het AI-systeem of hoe het tot stand kwam, en bevat geen aantallen gesprekken, geen analyse van werkpatronen en geen zelfevaluatie (sterke punten, leerpunten, persoonlijke ambities). Werk dat zelf over AI gaat, zoals een training of een gebouwd hulpmiddel, hoort er gewoon in.
3. **Niets verzinnen.** Wat niet uit de bronnen blijkt, staat er niet in of krijgt een markering.

Je werkt in twee fasen met een harde stop ertussen:

1. **Inventariseren.** Je zoekt uit waar het jaar over ging en legt de gevonden onderwerpen als aanvinklijst voor. Daarna stop je.
2. **Schrijven.** Pas als de gebruiker zijn keuze heeft verstuurd, verdiep je de gekozen onderwerpen, schrijf je de inhoud en bouw je het document.

Begin nooit aan het verslag voordat de keuze binnen is. De lijst is het moment waarop de gebruiker bepaalt wat erin komt, en het bespaart je het uitdiepen van onderwerpen die afvallen.

## Fase 1: inventariseren

### Stap 1: afbakening

- **Periode**: het lopende kalenderjaar tot en met vandaag, tenzij de gebruiker iets anders noemt (vorig jaar, een kwartaal, een halfjaar).
- **Persoon en vakgebied**: naam, functie, organisatie en vakgebied haal je uit profiel en memory. Het vakgebied bepaalt wat relevant is. Vind je het nergens, stel dan die ene vraag.
- Stel verder geen vragen vooraf. De aanvinklijst is het afstemmoment.

### Stap 2: bronnen doorlopen

Gebruik alles wat de omgeving biedt, in deze volgorde. Lees in deze fase geen hele gesprekken: titels, data en zoekfragmenten zijn genoeg om onderwerpen te herkennen.

| Bron | Hoe | Wat het oplevert |
|---|---|---|
| Memory en profiel | Lees alle bestanden over projecten, werkterreinen, mensen en terugkerende onderwerpen | De ruggengraat: projecten, klanten, rollen |
| Gesprekken op tijd | Blader met de tool voor recente gesprekken (bijvoorbeeld `recent_chats`) door het jaar | Onderwerpen die niet in memory staan, en wanneer ze speelden |
| Gesprekken op onderwerp | Zoek per kandidaat-onderwerp (bijvoorbeeld `conversation_search`), ook op de namen waaronder de gebruiker het kent | Bevestiging en periode |
| Projectmappen | Kijk of memory of de omgeving afzonderlijke projecten toont | Onderwerpen waarvan de gesprekken van hieruit niet zichtbaar zijn |
| Data-export (optioneel) | `python3 scripts/indexeer_export.py <export> --jaar <jaar>` | Een index van alle gesprekken, als werkbestand voor jezelf |

**Verdeel je aandacht over het hele jaar.** Tools geven de recentste gesprekken eerst, waardoor een verslag ongemerkt over het laatste kwartaal gaat. Blader zo ver terug als de tools toelaten en werk per kwartaal met een begin- en einddatum, zodat ook januari aan bod komt. Vul de gaten met gerichte zoekopdrachten per onderwerp uit memory.

**Onthoud wat je niet kon zien**: delen van het jaar waar je weinig van terugvond, en projectmappen waarvan de gesprekken alleen binnen dat project doorzoekbaar zijn. Die onderwerpen neem je op op basis van wat memory erover zegt. Je meldt dit in één zin in de chat; in het verslag komt het niet.

**De data-export** is de route naar volledigheid: een export van de eigen gesprekken, aan te vragen via de instellingen van de app. Bied die aan als je weinig terugvindt of als de gebruiker om volledigheid vraagt. Het is geen voorwaarde.

Heb je in deze omgeving geen memory en geen gespreksgeschiedenis, zeg dat dan in één zin en vraag om een export of om een lijstje projecten. Ga niet fantaseren.

### Stap 3: clusteren en filteren

Breng wat je vond terug tot **12 tot 30 onderwerpen**. Een onderwerp is een project, opdracht, product of terugkerende taak, benoemd zoals de gebruiker het zelf noemt ("Gemeente Lindenburg: Woo-proces", niet "advies openbaarmaking"). Voeg losse gesprekken over hetzelfde samen. Kleine dingen die het vermelden waard zijn, bundel je ("Losse adviesvragen bestaande klanten").

Deel de onderwerpen in groepen in. Deze indeling past bij de meeste kenniswerkers; pas haar aan het vakgebied aan:

- Klantopdrachten
- Nieuwe diensten en businessontwikkeling
- Interne projecten en hulpmiddelen
- Opleiding en kennisdeling
- Organisatie
- Twijfelgevallen

Bepaal per onderwerp de periode (eerste en laatste maand).

| Soort onderwerp | Wat je doet |
|---|---|
| Werk binnen het vakgebied en de functie | In de lijst, in de passende groep |
| Raakt aan het werk maar hoort er misschien niet bij: nevenfuncties, eigen studie, hobbyprojecten met vakinhoud, eenmalige vragen | In de lijst onder "Twijfelgevallen" |
| Gevoelig of vertrouwelijk: reorganisatie, personeelszaken, een geschil, een lopende aanbesteding | In de lijst, met een korte waarschuwing erbij |
| Privé: gezondheid, geld, relatie, gezin, geloof, politiek, aankopen, vrije tijd | Niet in de lijst, niet in het verslag |
| Salaris, solliciteren, conflicten, oordelen over collega's | Niet in de lijst, niet in het verslag |

De laatste twee rijen laat je ook weg als de gesprekken er vol mee staan. Het verslag gaat over het werk, de lijst kan op een gedeeld scherm staan en een Word-bestand komt makkelijk bij anderen terecht. Wil de gebruiker er toch iets van opnemen, dan kan hij dat zelf aangeven in het vrije veld.

### Stap 4: de aanvinklijst tonen en stoppen

De gebruiker moet onderwerpen kunnen aanvinken en zijn keuze met één klik versturen.

**Met een widget-tool** (een tool die interactieve HTML in de chat toont en een bericht kan terugsturen, in Claude de Visualizer met `show_widget` en `sendPrompt`): gebruik `assets/keuzelijst-widget.html`. Neem de code ongewijzigd over en vervang alleen de waarde van `JAAR` en de inhoud van `GROEPEN`. Het sjabloon regelt de vinkjes, "alles selecteren", de teller, het vrije veld en het versturen, en volgt de ontwerpregels van de tool; laad de handleiding van de tool als die dat voorschrijft.

Per onderwerp in `GROEPEN`:

| Veld | Betekenis |
|---|---|
| `t` | Titel van het onderwerp. Deze tekst komt letterlijk terug in het antwoord |
| `p` | Periode, kort: "feb t/m jun", "hele jaar" |
| `let` | Optioneel, een waarschuwing van hooguit vier woorden: "Bevat klantgegevens", "Intern gevoelig" |
| `aan` | Optioneel, `true` om het vakje vooraf aan te vinken. Standaard staat alles uit: de gebruiker kiest zelf |

**Zonder widget-tool**: geef de lijst genummerd in de chat, per groep, met periode erbij, en vraag de gebruiker de nummers te noemen ("alles behalve 4 en 9" mag ook). Gebruik geen keuzeknoppen-tool die maar een handvol opties aankan; een jaar past daar niet in.

Schrijf bij de lijst hooguit drie zinnen: hoeveel onderwerpen je vond, welk deel van het jaar je slecht kon zien en wat je hebt weggelaten. Noem geen aantallen gesprekken. Daarna stop je. Het antwoord komt als nieuw bericht binnen.

## Fase 2: schrijven

### Stap 5: de keuze verwerken

Het bericht uit de widget begint met "Maak het jaarverslag" en bevat de gekozen titels, plus eventueel een regel "Extra:". Alleen de genoemde onderwerpen komen in het verslag. Staat er een extra onderwerp, zoek het dan op; vind je niets, neem het op met `[AANVULLEN: ...]` in plaats van het in te vullen.

### Stap 6: verdiepen

Nu lees je wel. Per gekozen onderwerp: het bijbehorende memory-bestand, een tot drie gerichte zoekopdrachten, en alleen als de fragmenten niet genoeg zeggen een of twee gesprekken zelf. Verzamel per onderwerp: de aanleiding, voor wie het was, de rol van de gebruiker, de periode, wat hij deed en wat er ligt.

Let bij het lezen op wie wat zei. Een voorstel of concept van de assistent is geen besluit en geen resultaat van de gebruiker. Iets telt als gedaan wanneer de gebruiker dat zelf zegt of er zichtbaar op doorwerkt. Memory kan verouderd zijn: een stand van maanden geleden is niet vanzelf de stand van nu.

### Stap 7: indelen en schrijven

Schrijf de inhoud als `verslag.json`. Lees eerst `references/verslag-schema.md` voor het schema en bekijk `assets/voorbeeld-verslag.json`: dat voorbeeld vult vijf pagina's en laat zien hoeveel erin past.

**De opbouw ligt vast.**

| Deel | Inhoud |
|---|---|
| Openingspagina | Titelvlak, "Het jaar in het kort" (twee alinea's) en drie of vier hoogtepunten |
| Het werk per thema | Drie tot vijf thema's. Per thema de belangrijkste onderwerpen uitgewerkt, de kleinere in een lijst "Verder" |
| Vooruitblik | Optioneel en kort: werk dat doorloopt en plannen die de gebruiker zelf heeft genoemd |

**Kiezen is het eigenlijke werk.** Vijf pagina's bieden ruimte aan tien tot twaalf uitgewerkte onderwerpen en een stuk of acht regels onder "Verder", samen 1100 tot 1200 woorden. Rangschik de gekozen onderwerpen daarom eerst op gewicht (duur, omvang, wat het opleverde) en verdeel ze dan:

- De zwaarste tien tot twaalf krijgen een eigen blok: een alinea van 40 tot 90 woorden en één zin resultaat.
- De rest komt onder "Verder" met één zin.
- Elk gekozen onderwerp komt ergens terug. Past het niet, bundel dan verwante kleine onderwerpen in één regel en zeg dat bij het opleveren.

**Per onderwerp** vertel je in lopende tekst wat de vraag of aanleiding was en wat de gebruiker deed. Het resultaat is wat er aantoonbaar ligt: een opgeleverd document, een werkend hulpmiddel, een genomen besluit, een gegeven training.

**Eerlijkheid.** De bronnen laten zien waar iemand aan werkte, niet altijd hoe het afliep.

| Situatie | Wat je schrijft |
|---|---|
| Het blijkt uit de bronnen | Gewoon opschrijven, concreet |
| Aannemelijk maar niet zeker | Opschrijven met `[CHECK: ...]` |
| Alleen de gebruiker weet het en het is nodig voor het verhaal | `[AANVULLEN: ...]` |
| Je weet het niet | Weglaten |

Verzin geen resultaten, cijfers, uren of citaten. Wees zuinig met markeringen: hooguit vijf in het hele verslag, alleen waar het antwoord de tekst verandert. Ze krijgen in het document een lichte achtergrond; het script zet ze voor je op een rij zodat je ze bij het opleveren kunt noemen.

**Toon.** Ik-vorm, zakelijk en concreet, in de taal van de gebruiker. Beschrijvend: wat was de vraag, wat heb ik gedaan, wat ligt er. Geen superlatieven, geen wervende taal, geen em dashes.

**Personen en klanten.** Klanten mogen bij naam met het soort werk. Collega's en contactpersonen noem je bij rol ("met een collega van IT"), tenzij de naam voor het verhaal nodig is. Geen oordelen over personen, geen persoonsgegevens uit dossiers en geen vertrouwelijke details die voor het beeld niet nodig zijn. Vraagt de gebruiker om klantnamen te anonimiseren, doe dat dan overal.

### Stap 8: bouwen en controleren

```bash
node scripts/bouw_verslag.js verslag.json --check
node scripts/bouw_verslag.js verslag.json "Jaarverslag-<jaar>-<Voornaam-Achternaam>.docx"
```

Het script heeft de npm-module `docx` nodig en meldt het als die ontbreekt. Na het bouwen telt het de pagina's via LibreOffice, als dat er is.

| Uitkomst | Wat je doet |
|---|---|
| "Pagina's: 5 van maximaal 5" of minder | Klaar voor de controle hieronder |
| "Krap" | De laatste pagina is bijna vol; in Word kan het net een pagina meer worden. Kort ongeveer 80 woorden in en bouw opnieuw |
| "TE LANG" (afsluitcode 2) | Kort in en bouw opnieuw, tot het past |
| Tellen niet gelukt | Zet het document zelf om naar pdf en tel de pagina's, of houd je aan de richtwaarden uit het schema en meld dat je het niet kon natellen |

Inkorten doe je in deze volgorde: de kleinste uitgewerkte onderwerpen naar "Verder", lange alinea's terug naar de kern, verwante regels onder "Verder" bundelen, de vooruitblik inkorten. Maak nooit de letter, de marges of de regelafstand kleiner: de opmaak ligt vast en een volgepropte pagina leest slechter dan een korter verslag.

Bekijk het resultaat voordat je het oplevert: zet het om naar pdf en naar afbeeldingen als de omgeving dat kan, en loop de openingspagina en een themapagina na. Los de meldingen van het script op. Lees de tekst één keer door op de vraag of er iets over de gesprekken, het AI-systeem of de totstandkoming in staat; dat hoort er niet in.

De opmaak is één vaste huisstijl die bij elke gebruiker en elke organisatie past: nachtblauw met een terracotta accent, Georgia voor koppen en Calibri voor tekst, zonder logo. Ze staat beschreven in `references/huisstijl.md` en is vastgelegd in het script. Voeg zelf geen kleuren, logo's, grafieken of andere opmaak toe.

De skill levert bewust een Word-bestand, zodat de gebruiker het zelf kan bijwerken. Vraagt hij om een andere vorm, lever die dan op basis van dezelfde inhoud en houd de huisstijl aan. Kun je geen bestanden maken, schrijf het verslag dan in de chat met dezelfde opbouw en dezelfde lengte.

### Stap 9: opleveren

Lever het bestand op de manier die in deze omgeving gebruikelijk is en zeg er kort bij:

1. In één zin wat je niet of slecht kon zien, zodat de gebruiker weet waar hij moet aanvullen.
2. De punten die nog na te lopen zijn, als die er zijn.
3. Welke onderwerpen je hebt gebundeld of naar "Verder" hebt verplaatst, als dat afwijkt van wat hij zou verwachten.

Vat het verslag niet samen; de gebruiker opent het zelf. Bewaar `verslag.json`: bij een wijzigingsverzoek pas je de JSON aan en bouw je opnieuw, zodat de opmaak gelijk blijft.

## Andere periode of andere lengte

Voor een kwartaal- of halfjaarverslag werkt alles hetzelfde: pas `meta.periode` aan en overschrijf de titel via `meta.labels` (zie het schema). Vijf pagina's is het maximum, geen doel: een rustig jaar of een kwartaal mag korter. Vraagt de gebruiker zelf om een ander maximum, geef dat dan mee met `--max`.

## Bestanden

| Bestand | Waarvoor |
|---|---|
| `assets/keuzelijst-widget.html` | Sjabloon voor de aanvinklijst |
| `references/verslag-schema.md` | Schema, richtwaarden en schrijfaanwijzingen voor `verslag.json` |
| `references/huisstijl.md` | Kleuren, letters en vaste elementen van de huisstijl |
| `assets/voorbeeld-verslag.json` | Werkend voorbeeld met fictieve inhoud, vijf pagina's |
| `scripts/bouw_verslag.js` | Bouwt het Word-document en telt de pagina's |
| `scripts/indexeer_export.py` | Maakt een index van een data-export, als werkbestand |
