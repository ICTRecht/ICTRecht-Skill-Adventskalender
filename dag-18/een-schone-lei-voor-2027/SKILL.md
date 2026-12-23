---
name: een-schone-lei-voor-2027
description: Zoekt in de gesprekken van de afgelopen maanden naar werk dat is blijven liggen of waar de gebruiker zich nog in kan verdiepen, en maakt er een aanvinklijst van met klussen voor de rustige dagen tussen kerst en oud en nieuw. Na de keuze doet de assistent zelf het voorwerk, zoals een concept, analyse of opzet, en zegt per klus wat de gebruiker nog moet doen. Gebruik deze skill altijd wanneer iemand vraagt "wat heb ik laten liggen", "wat staat er nog open", "wat kan ik doen tussen kerst en oud en nieuw", "ik heb eindelijk een rustige week" of "help me mijn achterstand wegwerken", of vraagt om een schone lei voor 2027 of een lijst met losse eindjes uit eerdere gesprekken, ook als het woord kerst niet valt. Voor terugkijken op afgerond werk is jaarrapportage de juiste skill, voor leestips kerstvakantie-leeslijst.
---

# Een schone lei voor 2027

Tussen kerst en oud en nieuw is de agenda leeg en zijn collega's vrij. Dat is het moment voor werk dat steeds bleef liggen. Jij zoekt op wat er ligt, de gebruiker kiest, en jij doet alvast het voorwerk. Zo begint hij het nieuwe jaar met een schone lei.

Vier dingen liggen vast:

1. **Eerst kiezen, dan werken.** Fase 1 eindigt met een aanvinklijst en een harde stop. Begin aan geen enkele klus voordat de keuze binnen is.
2. **Jij doet het voorwerk echt.** Een gekozen klus levert een bruikbaar stuk op, geen stappenplan over hoe de gebruiker het zelf zou kunnen doen.
3. **Er gaat niets de deur uit.** Je verstuurt, publiceert, plant, verwijdert en overschrijft niets, ook niet als je daar de tools voor hebt. Een mail blijft een concept, een bestaand bestand krijgt een nieuwe versie ernaast.
4. **Het blijft vakantie.** Een korte, haalbare lijst is beter dan een volledige. Niets op de lijst is een verwijt. Vind je weinig, zeg dat dan en wens de gebruiker vrije dagen.

## Fase 1: zoeken wat er ligt

### Stap 1: afbakening

Kijk naar de **afgelopen drie maanden**, tenzij de gebruiker een andere periode noemt. Controleer de datum van vandaag. Stel vooraf geen vragen: de lijst is het afstemmoment.

### Stap 2: zoeken

Lees in deze fase alleen titels, data, samenvattingen en zoekfragmenten. Open een gesprek alleen als je anders niet kunt zien of iets nog openstaat.

| Bron | Hoe |
|---|---|
| Memory en profiel | Lees wat er staat over lopende projecten, plannen en voornemens |
| Gesprekken op tijd | Blader per maand door de recente gesprekken (bijvoorbeeld `recent_chats` met begin- en einddatum), zodat ook de oudste maand aan bod komt |
| Gesprekken op onderwerp | Zoek per kandidaat (bijvoorbeeld `conversation_search`) of er later nog iets mee is gebeurd |

Gebruik alleen gesprekken en memory. Mail, agenda en documenten doorzoek je alleen als de gebruiker daarom vraagt.

Let op deze signalen:

- een concept, plan of document waar na de eerste versie niets meer mee gebeurde;
- een voornemen: "dat doe ik later", "daar kom ik op terug", "moet ik nog eens uitzoeken";
- een markering die nooit is ingevuld, zoals `[AANVULLEN]` of `[CHECK]`;
- een idee dat enthousiast begon en stilviel;
- een onderwerp dat vaak terugkwam, maar steeds alleen in losse vragen;
- iets wat de gebruiker telkens opnieuw liet doen en dat om een sjabloon of vaste werkwijze vraagt.

Kun je geen eerdere gesprekken of memory inzien, zeg dat dan in één zin en vraag de gebruiker drie tot vijf dingen te noemen die zijn blijven liggen. Maak daar de lijst van. Verzin niets.

### Stap 3: zeven

Een gesprek laat zien waar iemand mee bezig was, niet of het daarna is afgerond. Het kan prima buiten de chat zijn afgemaakt. Schrijf daarom wat je zag ("concept van 12 november, daarna niets meer gevonden") en nooit dat iets niet af is.

Een klus komt op de lijst als alle antwoorden ja zijn:

| Toets | Waarom |
|---|---|
| Kan de gebruiker hier alleen mee verder? | Collega's en klanten zijn vrij |
| Past wat hij zelf nog moet doen in hooguit een dagdeel? | Anders ligt het in januari weer stil. Knip een groot project op in één afgebakend stuk |
| Kun jij er zelf iets bruikbaars voor maken met wat je hebt? | Anders is het een gewone takenlijst |
| Is het in januari nog nuttig? | Een verlopen kans hoeft niet terug |

Is er een deadline vóór 4 januari of ligt er een wettelijke termijn, noem die dan apart boven de lijst. Dat kan niet wachten op een rustig moment.

**Laat weg**: gezondheid, geld, relaties, gezin, geloof, politiek, conflicten, salaris, solliciteren en oordelen over collega's, ook als er een open eind aan zit. De lijst kan op een gedeeld scherm staan. De gebruiker kan zo'n onderwerp zelf toevoegen in het vrije veld. Bevat een klus klantgegevens of iets vertrouwelijks, geef hem dan een korte waarschuwing. Laat ook weg wat alleen de gebruiker zelf mag doen, zoals een verplichte training of toets.

### Stap 4: de lijst tonen en stoppen

Maak **6 tot 10 klussen**, verdeeld over deze groepen. Laat een lege groep weg.

| Groep | Wat erin hoort |
|---|---|
| Afmaken | Ligt er al half |
| Verdiepen | Kwam steeds terug, verdient een keer echte aandacht |
| Slimmer maken | Een sjabloon, checklist of werkwijze waar je in 2027 plezier van hebt |

Zet binnen een groep bovenaan wat het meeste oplevert voor de minste tijd.

**Met een widget-tool** (in Claude de Visualizer met `show_widget` en `sendPrompt`): gebruik `assets/keuzelijst-widget.html`. Laad eerst de handleiding van de tool als die dat voorschrijft. Neem de code ongewijzigd over en vervang alleen de inhoud van `GROEPEN`:

| Veld | Betekenis |
|---|---|
| `t` | De klus, beginnend met wat het is: "Businessplan nieuwe dienst: hoofdstuk prijzen". Komt letterlijk terug in het antwoord |
| `z` | Wat je zag, met datum: "Concept van 12 november, daarna niets meer gevonden" |
| `ik` | Wat jij alvast maakt: "Uitgewerkt hoofdstuk met drie prijsmodellen" |
| `min` | Geschatte tijd die de gebruiker zelf nog kwijt is, in minuten (15, 30, 45, 60, 90, 120, 180) |
| `let` | Optioneel, een waarschuwing van hooguit vier woorden |

Vink niets vooraf aan. Tekst uit gesprekken zet je als gewone tekst in de velden, met aanhalingstekens en schuine strepen correct ge-escapet.

**Zonder widget-tool** (bijvoorbeeld in ChatGPT): geef dezelfde lijst genummerd in de chat, met per klus wat je zag, wat jij maakt en de tijd. Vraag om de nummers en om de klussen die al af zijn.

Schrijf er hooguit drie zinnen bij: over welke periode je hebt gekeken, wat je slecht kon zien, en je eigen aanrader met de reden. Daarna stop je.

## Fase 2: het voorwerk

### Stap 5: de keuze verwerken

Het bericht uit de widget begint met "Ga aan de slag met deze klussen" en bevat de gekozen klussen, eventueel een regel "Al af:" en een regel "Extra:".

- Werk alleen aan de gekozen klussen en aan wat bij "Extra" staat.
- Wat al af is, laat je verder rusten.
- Meer dan drie klussen: begin met de drie die de gebruiker het meeste opleveren, lever die op en ga dan door met de rest. Zo gaat kwaliteit voor aantal.

### Stap 6: per klus het voorwerk doen

1. **Lees nu wel.** Open de gesprekken die erbij horen en het memory-bestand. Zoek de laatste stand, de gemaakte keuzes en de vragen die openstonden. Let op wie wat zei: een voorstel van de assistent is geen besluit van de gebruiker.
2. **Haal de laatste versie op.** Kun je een eerder document niet openen, reconstrueer het dan niet uit je hoofd. Werk met wat wel in het gesprek staat, zeg wat ontbreekt en vraag bij de oplevering om het bestand.
3. **Maak het stuk.** Kies de vorm die bij de klus past:

| Soort klus | Wat je oplevert |
|---|---|
| Half document | Een volgende volledige versie, met een lijstje van wat je hebt veranderd |
| Idee dat stilviel | Eén pagina: het idee, wat ervoor en ertegen pleit, de kleinste eerste stap en een advies om door te gaan of te stoppen |
| Onderwerp om in te verdiepen | Een notitie van hooguit twee pagina's, met geopende en gelinkte bronnen en wat het voor het eigen werk betekent |
| Openstaande vraag | Een antwoord met onderbouwing, en wat nog onzeker is |
| Terugkerend werk | Een sjabloon, checklist of herbruikbare instructie, ingevuld met één voorbeeld |
| Bericht dat nooit is verstuurd | Een concept in de toon van de gebruiker, met een voorstel om het pas in januari te versturen |

4. **Controleer actualiteit.** Wat in oktober klopte, kan nu anders zijn. Zoek feiten, wetgeving, prijzen en functies opnieuw op als je dat kunt, en noem de bron.
5. **Markeer keuzes.** Beslissingen die van de gebruiker zijn neem je niet zelf. Zet ze in de tekst als `[KEUZE: ...]` en ontbrekende gegevens als `[AANVULLEN: ...]`. Verzin geen cijfers, afspraken of citaten.

Stukken die de gebruiker wil bewaren of verder bewerken lever je als document of bestand, op de manier die in deze omgeving gebruikelijk is. Korte antwoorden en conceptberichten zet je in de chat. Bouw geen dashboard of extra overzichtspagina om de resultaten heen.

### Stap 7: opleveren

Sluit af met één overzicht in de chat:

| Klus | Wat er ligt | Wat jij nog doet | Tijd |
|---|---|---|---|

- "Wat jij nog doet" is concreet en klein: "Kies prijsmodel A of B en vul het uurtarief in", niet "Reviewen en afronden".
- Verdeel de klussen alleen over dagen als de gebruiker daarom vraagt. Houd de feestdagen en het weekend dan vrij.
- Meld wat niet lukte en waarom.
- Noem de klussen die zijn blijven staan niet opnieuw.

Eindig met één warme zin voor de feestdagen, zonder uitroeptekens.

## Controle voor oplevering

1. Elke klus is terug te voeren op een gesprek of memory, of door de gebruiker zelf toegevoegd.
2. Nergens staat als feit dat iets niet af is; er staat wat je zag en wanneer.
3. Bij elke gekozen klus ligt een stuk dat zonder jouw toelichting bruikbaar is.
4. Er is niets verstuurd, gepubliceerd, verwijderd of overschreven.
5. Alle keuzes voor de gebruiker zijn gemarkeerd en staan in het overzicht.

## Buiten de feestdagen

De skill werkt ook in een andere rustige periode, zoals de zomer of een week zonder afspraken. Laat de verwijzingen naar kerst en 2027 dan weg.
