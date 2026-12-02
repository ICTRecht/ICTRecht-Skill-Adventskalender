---
name: jouwglazenbolvoor2027
description: Maakt 'Jouw glazen bol', een persoonlijk visiedocument (Word, in een eigen neutrale huisstijl) met trends en verwachtingen voor het komende jaar, afgeleid van de thema's waar de gebruiker het afgelopen jaar met het AI-systeem aan werkte (memory en eerdere gesprekken) en getoetst aan actuele bronnen. Werkt in twee stappen, eerst een aanvinklijst met gevonden thema's, daarna per thema wat hij zag, wat vaststaat en wat hij verwacht (met zekerheid), plus agenda, koers en scorekaart. Gebruik deze skill altijd wanneer iemand een glazen bol, visiedocument, trendrapport, vooruitblik, outlook, horizonscan of verwachtingen voor volgend jaar wil, vraagt "wat gaat er volgend jaar spelen in mijn vakgebied", "wat zijn mijn voorspellingen voor volgend jaar" of "waar gaat het heen met mijn onderwerpen", of een nieuwjaarsblog met voorspellingen voorbereidt, ook als de woorden glazen bol niet vallen. Voor terugkijken op het eigen werk is jaarrapportage de juiste skill, voor de speelse variant ai-wrapped.
---

# Jouw glazen bol

Je maakt een visiedocument: de trends en verwachtingen voor het komende jaar, binnen de onderwerpen waar de gebruiker het afgelopen jaar zelf mee bezig was. Het is de tegenhanger van de jaarrapportage. Die kijkt terug op wat hij deed; de glazen bol kijkt vooruit vanuit wat hij zag.

Het document heet "Jouw glazen bol voor" gevolgd door het horizonjaar. De naam is speels, het document niet: het is een zakelijk stuk dat de gebruiker moet kunnen delen, dus geen grappen over waarzeggerij in de tekst. Het jaartal in de naam van de skill is alleen een naam; het horizonjaar bepaal je in stap 1.

Een trendrapport van een adviesbureau gaat over de markt. De glazen bol gaat over de onderwerpen waar deze ene persoon een jaar lang met zijn handen in zat, en dat is precies wat hem de moeite waard maakt. De waarde zit in drie lagen die je in het hele document uit elkaar houdt:

| Laag | Waar het vandaan komt | Wat het is |
|---|---|---|
| Wat ik zag | De gesprekken van het afgelopen jaar | Een waarneming uit het eigen werk |
| Wat vaststaat | Actuele bronnen van buiten | Een feit over het komende jaar, met bron en datum |
| Wat ik verwacht | De redenering die de eerste twee verbindt | Een inschatting, met zekerheid en termijn |

Loopt dat door elkaar, dan leest een verwachting als een feit en een feit als een mening, en is het document niets meer waard.

Je werkt in twee fasen met een harde stop ertussen:

1. **Thema's vinden.** Je zoekt uit waar het jaar over ging, brengt dat terug tot thema's en legt die als aanvinklijst voor. Daarna stop je.
2. **De glazen bol schrijven.** Pas als de gebruiker zijn keuze heeft verstuurd, verdiep je de gekozen thema's, zoek je uit wat er aankomt, formuleer je de verwachtingen en bouw je het document.

Begin nooit aan het document voordat de keuze binnen is. De gebruiker bepaalt waarover hij een visie wil hebben en voor wie, en het onderzoek naar buiten kost per thema te veel om het voor afvallers te doen.

## Fase 1: thema's vinden

### Stap 1: afbakening

- **Basisperiode**: het lopende kalenderjaar tot en met vandaag. In januari tot en met maart is dat het vorige kalenderjaar.
- **Horizon**: het kalenderjaar dat op de basisperiode volgt. Noemt de gebruiker iets anders (een half jaar, twee jaar vooruit), volg dat.
- **Persoon en vakgebied**: naam, functie, organisatie en vakgebied haal je uit profiel en memory. Vind je het nergens, stel dan die ene vraag.
- Stel verder geen vragen vooraf. De aanvinklijst is het afstemmoment.

### Stap 2: bronnen doorlopen

Gebruik alles wat de omgeving biedt, in deze volgorde. Lees in deze fase geen hele gesprekken: titels, data en zoekfragmenten zijn genoeg om onderwerpen te herkennen.

| Bron | Hoe | Wat het oplevert |
|---|---|---|
| Memory en profiel | Lees alle bestanden over projecten, werkterreinen en terugkerende onderwerpen | De ruggengraat: waar hij aan werkte en voor wie |
| Gesprekken op tijd | Blader met de tool voor recente gesprekken (bijvoorbeeld `recent_chats`) door het jaar | Titels en data, onderwerpen die niet in memory staan |
| Gesprekken op onderwerp | Zoek per kandidaat (bijvoorbeeld `conversation_search`), ook op de namen waaronder de gebruiker het kent | Bevestiging, omvang, terugkerende vragen |
| Projectmappen | Kijk of memory of de omgeving afzonderlijke projecten toont | Onderwerpen waarvan de gesprekken van hieruit niet zichtbaar zijn |
| Data-export (optioneel) | `python3 scripts/indexeer_export.py <export> --jaar <jaar>` | Een volledige index van alle gesprekken |

**Verdeel je aandacht over het hele jaar.** Tools geven de recentste gesprekken eerst, waardoor het document ongemerkt alleen op het laatste kwartaal steunt. Werk per kwartaal met een begin- en einddatum en vul gaten met gerichte zoekopdrachten per onderwerp uit memory.

**Houd de dekking bij.** Noteer hoeveel gesprekken je hebt teruggezien, wat de vroegste datum was en welke delen van het jaar dun zijn. Dat komt in de verantwoording. Reken nooit door naar een totaal dat je niet hebt geteld.

**Projectmappen** zijn vaak alleen binnen dat project doorzoekbaar. Neem ze mee op basis van wat memory erover zegt en meld dat je de gesprekken zelf niet kon inzien.

**Al een jaarrapportage?** Is in dit gesprek of als bestand een jaarrapportage of `rapport.json` over dezelfde periode beschikbaar, gebruik dan die inventarisatie en sla het bladeren over. Heeft de gebruiker een eerdere glazen bol of een ingevulde scorekaart aangeleverd, bewaar die voor de terugblik (zie "Volgend jaar").

Heb je in deze omgeving geen memory en geen gespreksgeschiedenis, zeg dat dan in één zin en vraag om een export of om een lijstje onderwerpen. Ga niet fantaseren.

### Stap 3: van onderwerpen naar thema's

In de gesprekken vind je projecten, opdrachten en losse vragen. Dit document gaat over thema's. Stel bij elk onderwerp de vraag: waar is dit een voorbeeld van?

Een thema is bruikbaar als het aan drie dingen voldoet:

- Het is een **ontwikkeling** die langer loopt dan één project. "Verzoeken die met AI zijn geschreven", niet "opdracht gemeente Lindenburg".
- Er valt **iets over volgend jaar te zeggen**: er staat iets op de agenda, of er is een beweging gaande die doorzet of kantelt.
- De gebruiker kwam het **meer dan eens of intensief** tegen. Eén losse vraag is geen thema.

Meerdere projecten kunnen bij één thema horen, en één groot project kan twee thema's voeden. Benoem een thema in de woorden van de gebruiker en zo dat een vakgenoot meteen ziet waar het over gaat.

Breng het terug tot **8 tot 15 kandidaat-thema's**, verdeeld over groepen. Deze indeling past bij de meeste kenniswerkers; pas haar aan het vakgebied aan:

- Vakinhoud en regelgeving
- Technologie en gereedschap
- Markt, klanten en dienstverlening
- Organisatie en manier van werken
- Twijfelgevallen

Noteer per thema in een paar woorden waar het op steunt (soort werk, aantal trajecten) en, als je het echt hebt geteld, het aantal gesprekken.

| Soort thema | Wat je doet |
|---|---|
| Hoort bij het vakgebied en de functie | In de lijst, in de passende groep |
| Raakt aan het werk maar hoort er misschien niet bij: nevenfuncties, eigen studie, hobbyprojecten met vakinhoud | In de lijst onder "Twijfelgevallen" |
| Gevoelig: bedrijfsstrategie, reorganisatie, een lopende aanbesteding, een geschil | In de lijst, met een korte waarschuwing erbij |
| Politiek geladen | Onder "Twijfelgevallen"; zie stap 8 voor hoe je erover schrijft |
| Privé: gezondheid, geld, relatie, gezin, geloof, aankopen, vrije tijd | Niet in de lijst, niet in het document |
| Salaris, solliciteren, conflicten, oordelen over collega's of leidinggevende | Niet in de lijst, niet in het document |

De laatste twee rijen laat je ook weg als de gesprekken er vol mee staan. De lijst kan op een gedeeld scherm staan en een visiedocument wordt eerder doorgestuurd dan een jaarrapportage.

### Stap 4: de aanvinklijst tonen en stoppen

**Met een widget-tool** (een tool die interactieve HTML in de chat toont en een bericht kan terugsturen, in Claude de Visualizer met `show_widget` en `sendPrompt`): gebruik `assets/keuzelijst-widget.html`. Neem de code ongewijzigd over en vervang alleen de waarde van `JAAR` (het horizonjaar) en de inhoud van `GROEPEN`. Het sjabloon regelt de vinkjes, de teller, de vraag voor wie het document is, het vrije veld en het versturen; laad de handleiding van de tool als die dat voorschrijft.

Per thema in `GROEPEN`:

| Veld | Betekenis |
|---|---|
| `t` | Titel van het thema. Deze tekst komt letterlijk terug in het antwoord |
| `b` | Waar het op steunt, kort: "Drie trajecten bij gemeenten, een training" |
| `n` | Aantal gesprekken, alleen als je het hebt geteld. Anders weglaten |
| `let` | Optioneel, een waarschuwing van hooguit vier woorden: "Bevat bedrijfsstrategie" |
| `aan` | Optioneel, `true` om het vakje vooraf aan te vinken. Standaard staat alles uit |

**Zonder widget-tool**: geef de lijst genummerd in de chat, per groep, en vraag de gebruiker de nummers te noemen en te zeggen voor wie het document is (alleen voor hemzelf, intern delen of extern delen).

Schrijf bij de lijst hooguit drie zinnen: hoeveel thema's je vond, waarop dat is gebaseerd (dekking) en dat vijf tot acht thema's het scherpste document geeft. Daarna stop je. Het antwoord komt als nieuw bericht binnen.

## Fase 2: de glazen bol schrijven

### Stap 5: de keuze verwerken

Het bericht uit de widget begint met "Maak mijn glazen bol" en bevat de gekozen thema's, een regel "Voor wie:" en eventueel "Extra:". Alleen de genoemde thema's komen in het document. Staat er een extra thema, zoek het dan op in de gesprekken; vind je niets, behandel het dan als thema zonder eigen waarnemingen en zeg dat erbij.

Kiest de gebruiker meer dan acht thema's, geef dan de acht zwaarste een eigen blok en zet de rest in `radar`. Meld dat bij het opleveren.

"Voor wie" bepaalt hoe je over klanten en interne zaken schrijft:

| Voor wie | Klanten en projecten | Interne zaken |
|---|---|---|
| Alleen voor mezelf | Bij naam | Mogen erin |
| Intern delen | Bij naam, zonder vertrouwelijke details | Geen oordelen over personen; gevoelige thema's alleen als ze zijn aangevinkt |
| Extern delen | Geanonimiseerd: "een middelgrote gemeente", "een zorgorganisatie" | Geen interne projecten, strategie, tarieven of tooling bij naam |

In alle gevallen: geen persoonsgegevens uit dossiers en niets over de persoonlijke omstandigheden van anderen.

### Stap 6: terugkijken

Nu lees je wel. Per gekozen thema: de bijbehorende memory-bestanden, een tot drie gerichte zoekopdrachten, en alleen als de fragmenten niet genoeg zeggen een of twee gesprekken zelf. Je zoekt niet naar wat de gebruiker deed (dat is de jaarrapportage) maar naar wat hij **zag**:

- Wat gebeurde er bij klanten of in de organisatie? Wat veranderde er in de loop van het jaar?
- Welke vraag kwam steeds terug? Waar liep het op vast?
- Wat heeft hij erover gezegd, gevonden of voorspeld?

Let op wie wat zei. Een standpunt is van de gebruiker als hij het zelf heeft geformuleerd of er zichtbaar mee heeft ingestemd. Een analyse van de assistent die hij liet passeren, is geen standpunt. Dat onderscheid bepaalt straks wat je stellig mag opschrijven en wat je als keuze voorlegt.

### Stap 7: vooruitkijken

Zoek per thema uit wat er voor het horizonjaar al bekend is. Gebruik daarvoor webzoeken; reken op twee tot vier zoekopdrachten per thema en open de bron zelf als het fragment de datum of de status niet hard maakt. Je zoekt naar:

- **Vaste data**: inwerkingtreding, deadlines, einde van een overgangstermijn, aflopende contracten of programma's.
- **Aangekondigd**: werkprogramma's van toezichthouders, consultaties, wetgevingskalenders, roadmaps van leveranciers, geplande evaluaties.
- **Lopend**: rechtszaken, onderzoeken en besluiten waarvan de uitkomst in het horizonjaar valt.
- **Wat anderen verwachten**: een of twee gezaghebbende vooruitblikken, om de eigen verwachting tegen af te zetten. Niet om over te nemen.

Geef de voorkeur aan de oorspronkelijke bron (de wetgever, de toezichthouder, de leverancier zelf) boven een samenvatting door een derde. Leg van elke bron die je gebruikt titel, uitgever, datum, adres en de dag van raadplegen vast voor de lijst `bronnen`. Vat samen in eigen woorden; neem geen passages over.

**Controleer elke datum vandaag.** Data van inwerkingtreding verschuiven, plannen worden uitgesteld of ingetrokken, en wat je uit je training weet kan achterhaald zijn. Een feit over het komende jaar komt alleen in "wat vaststaat" als je het in deze sessie in een bron hebt gezien. Vind je het niet terug, schrijf het dan op met `[CHECK: ...]` of laat het weg.

Heb je geen webzoeken, zeg dat dan vooraf. Je kunt het document dan nog steeds maken op basis van de gesprekken, maar "wat vaststaat" bestaat dan uit punten met `[CHECK: ...]`, de agenda krijgt geen status "vast" en de verantwoording vermeldt dat er geen bronnen zijn geraadpleegd.

### Stap 8: verwachtingen formuleren

Dit is de stap waar het document op staat of valt. Een verwachting is een uitspraak over het horizonjaar waarvan aan het eind van dat jaar vast te stellen is of ze klopte. Leg elke verwachting langs vijf vragen:

1. **Is ze toetsbaar?** Kan de gebruiker over een jaar ja, deels of nee aankruisen?
2. **Kan ze misgaan?** Als niemand het ermee oneens kan zijn, is het geen verwachting.
3. **Volgt ze ergens uit?** De sterkste verwachtingen verbinden iets wat de gebruiker zag met iets wat vaststaat. Dat is het veld `omdat`.
4. **Heeft ze een termijn?** Een kwartaal, een halfjaar of "eind van het jaar".
5. **Doet ze ertoe voor het werk?** Zo niet, dan hoort ze niet in dit document.

| Zwak | Wat eraan schort | Sterker |
|---|---|---|
| "AI wordt in 2027 nog belangrijker." | Kan niet misgaan | "Eind 2027 heeft de meerderheid van mijn opdrachtgevers een vastgesteld AI-beleid; nu is dat een op de vijf." |
| "Er komt meer aandacht voor datakwaliteit." | Niet toetsbaar | "Minstens één grote AI-toepassing bij een overheid wordt stilgelegd vanwege de onderliggende informatie." |
| "De regeling treedt op 1 juli in werking." | Een feit, geen verwachting | Hoort bij "wat vaststaat". De verwachting is wat er daarna gebeurt: "In het eerste halfjaar na inwerkingtreding wordt er niet gehandhaafd." |
| "De markt voor uitbesteding groeit met 23%." | Schijnprecisie zonder bron | "Meer dan de helft van mijn nieuwe opdrachten komt voort uit een vraag om uitvoering." |

**Zekerheid.** Geef elke verwachting een van drie niveaus en gebruik ze alle drie:

| Niveau | Betekenis | Wanneer |
|---|---|---|
| `hoog` (vrijwel zeker) | Ruim acht op de tien | De verwachting leunt op iets wat vaststaat of op een beweging die al een jaar zichtbaar is |
| `middel` (waarschijnlijk) | Zes à acht op de tien | Een aannemelijke lijn, maar afhankelijk van wat anderen doen |
| `laag` (mogelijk) | Drie à zes op de tien | Een onderbouwde gok |

Een glazen bol waarin alles "waarschijnlijk" is, zegt niet waar de schrijver zeker van is en waar hij zijn nek uitsteekt. Zorg voor minstens één gewaagde verwachting in het document en zet "hoog" alleen waar je het kunt verankeren. Twee tot vier verwachtingen per thema; markeer er in totaal vijf tot acht als `kern`.

**Wat je niet voorspelt.** Geen verwachtingen over personen, geen verkiezingsuitslagen en niet het lot van een klant, collega of concurrent bij naam. Bij politiek geladen thema's beschrijf je wat is aangekondigd en wat daarvan het gevolg is voor het vak, zonder voorkeur. Geen cijfers die je niet kunt onderbouwen.

**Van wie de verwachting is.** Het document draagt de naam van de gebruiker, maar jij formuleert. Wat hij zelf in gesprekken heeft gezegd of voorspeld, schrijf je stellig op. Waar het beeld twee kanten op kan en zijn gesprekken geen standpunt laten zien, leg je het voor met `[KEUZE: ...]`. Alles blijft een voorstel tot hij het heeft nagelopen; dat zeg je bij het opleveren en het staat in de status op het voorblad.

### Stap 9: schrijven

Schrijf de inhoud als `glazenbol.json`. Lees eerst `references/glazenbol-schema.md` voor het schema en de aanwijzingen per onderdeel, en bekijk `assets/voorbeeld-glazenbol.json` voor lengte en toon.

De opbouw ligt vast:

1. Het horizonjaar in één oogopslag: kerncijfers, de stelling, de visie, de belangrijkste verwachtingen
2. Wat het basisjaar liet zien: kort, waar de thema's vandaan komen
3. Thema's en verwachtingen: per thema stelling, wat ik zag, wat vaststaat, wat ik verwacht, wat dit betekent, waar ik het aan ga zien
4. De grote lijnen: bewegingen over de thema's heen en wat het beeld kan omgooien
5. Agenda van het horizonjaar
6. Mijn koers
7. Nog aan te vullen, en als bijlagen de scorekaart, de bronnen en de verantwoording

**Eerlijkheid.** Per soort uitspraak:

| Soort uitspraak | Wat je schrijft |
|---|---|
| Waarneming uit het eigen werk | Gewoon opschrijven, concreet, alleen wat uit de gesprekken blijkt |
| Cijfer of voorbeeld dat alleen de gebruiker kent | `[AANVULLEN: ...]` |
| Feit over het horizonjaar | Met bron. Zonder bron: `[CHECK: ...]` of weglaten |
| Verwachting | Als verwachting, met zekerheid, termijn en "omdat" |
| Standpunt of ambitie van de gebruiker | Alleen wat hij zelf zei. De rest: `[KEUZE: ...]` of `[AANVULLEN: ...]` |

Verzin geen bronnen, data, citaten of marktcijfers. Het script zet alle markeringen aan het eind op een rij, zodat de gebruiker ze gericht kan afwerken.

**Toon.** Ik-vorm. Stellig waar het kan, voorzichtig waar het moet, en nooit vaag: de zekerheid staat in de meter, niet in woorden als "wellicht" en "mogelijk zou kunnen". Een visiedocument mag een mening hebben; de stelling per thema is daarvoor de plek. Geen jubeltaal ("gamechanger", "revolutie", "exponentieel"), geen em dashes. Schrijf in de taal van de gebruiker.

**De stelling en de visie schrijf je als laatste**, als de thema's af zijn. Zoek de beweging die door de thema's heen loopt. Een opsomming van thema's is geen visie.

**De koers is van de gebruiker.** Neem op wat logisch uit de thema's volgt en wat hij zelf als plan heeft genoemd, en laat de rest open met `[AANVULLEN: ...]`.

**Omvang.** Vijf tot acht thema's, twee tot vier verwachtingen per thema, 10 tot 20 pagina's. Liever zes scherpe thema's dan twaalf dunne.

### Stap 10: bouwen en controleren

```bash
node scripts/bouw_glazenbol.js glazenbol.json --check
node scripts/bouw_glazenbol.js glazenbol.json "Glazen-bol-<jaar>-<Voornaam-Achternaam>.docx"
```

Het script heeft de npm-module `docx` nodig en meldt het als die ontbreekt. De controle stopt bij een thema zonder verwachtingen en bij een verwijzing naar een onbekende bron, en waarschuwt bij een feit zonder bron, een verwachting zonder zekerheid of onderbouwing en een document zonder spreiding in zekerheid. Los de waarschuwingen op.

De opmaak is één vaste huisstijl, familie van de jaarrapportage: nachtblauw met een zeegroen accent, Georgia voor koppen en Calibri voor tekst, zonder logo. Op het voorblad staat de horizon: zes stroken die van nacht naar dageraad lopen. De stijl staat beschreven in `references/huisstijl.md` en is vastgelegd in het script. Voeg zelf geen kleuren, logo's of andere opmaak toe.

Bekijk het resultaat voordat je het oplevert: zet het document om naar pdf en naar afbeeldingen als de omgeving dat kan, en loop het voorblad, hoofdstuk 1, een thema en de agenda na.

De skill levert bewust een Word-bestand: de opmaak ligt vast in het bouwscript en de gebruiker moet de verwachtingen zelf kunnen aanscherpen voordat hij het document deelt. Vraagt hij om een andere vorm, lever die dan op basis van dezelfde inhoud en houd de huisstijl aan. Kun je geen bestanden maken, schrijf het document dan in de chat met dezelfde opbouw.

### Stap 11: opleveren

Lever het bestand op de manier die in deze omgeving gebruikelijk is en zeg er kort bij:

1. Waarop het is gebaseerd en wat je niet kon zien (één zin).
2. Dat de verwachtingen een voorstel zijn en hoeveel punten nog aan te vullen of te kiezen zijn; ze staan achterin op een rij.
3. Dat achterin een scorekaart zit om over een jaar na te lopen.

Vat het document niet samen; de gebruiker opent het zelf. Bewaar `glazenbol.json`: bij een wijzigingsverzoek pas je de JSON aan en bouw je opnieuw, zodat de opmaak gelijk blijft.

## Volgend jaar

De scorekaart is bedoeld om terug te komen. Levert de gebruiker een eerdere glazen bol aan (het document, de JSON of een ingevulde scorekaart), loop de verwachtingen daaruit dan eerst met hem na en zet de uitkomst in `terugblik.vorige`. Weet je de uitkomst niet zeker, vraag het of schrijf "nog open". Een gemiste verwachting hoort er net zo goed in als een geslaagde: het maakt de nieuwe glazen bol geloofwaardiger en laat zien waar de schrijver te voorzichtig of te stellig was.

## Andere horizon, andere vorm

- **Halfjaar of twee jaar**: pas `meta.basis` en de termijnen aan en overschrijf titels via `meta.labels` (zie het schema). De kalender toont altijd de twaalf maanden van `meta.jaar`.
- **Team of afdeling**: dezelfde aanpak in de wij-vorm; overschrijf de titel ("Onze glazen bol voor") en de labels "Wat ik verwacht", "Mijn koers" en dergelijke via `meta.labels`.
- **Blog, post of presentatie**: schrijf die op basis van de afgeronde `glazenbol.json`, zodat verwachtingen, zekerheid en bronnen gelijk blijven aan het document. De kernverwachtingen en de stelling zijn het materiaal; de agenda en de scorekaart blijven in het document.
- **Samen met de jaarrapportage**: maak eerst de jaarrapportage en gebruik die inventarisatie voor de glazen bol. De twee documenten delen de letters en het nachtblauw en horen zichtbaar bij elkaar.

## Bestanden

| Bestand | Waarvoor |
|---|---|
| `assets/keuzelijst-widget.html` | Sjabloon voor de aanvinklijst met thema's |
| `references/glazenbol-schema.md` | Schema en schrijfaanwijzingen voor `glazenbol.json` |
| `references/huisstijl.md` | Kleuren, letters en vaste elementen van de huisstijl |
| `assets/voorbeeld-glazenbol.json` | Werkend voorbeeld met fictieve inhoud |
| `scripts/bouw_glazenbol.js` | Bouwt het Word-document |
| `scripts/indexeer_export.py` | Maakt een index van een data-export |
