# Dag 18 · Een schone lei voor 2027

Tussen kerst en oud en nieuw is je agenda leeg en zijn je collega's vrij: het moment voor werk dat steeds bleef liggen. Deze skill zoekt in je gesprekken van de afgelopen drie maanden naar losse eindjes, zoals een concept waar na de eerste versie niets meer mee gebeurde, een idee dat stilviel of een onderwerp waar je je nog eens in wilde verdiepen. Je krijgt een aanvinklijst met zes tot tien klussen, je kiest wat je wilt oppakken en de assistent doet alvast het voorwerk. Per klus hoor je wat jij zelf nog moet doen en hoeveel tijd dat kost. Zo begin je het nieuwe jaar met een schone lei.

## Zo gebruik je hem

1. Download [`ICTRecht-een-schone-lei-voor-2027.skill`](ICTRecht-een-schone-lei-voor-2027.skill) en voeg hem toe aan Claude of ChatGPT (zie de [installatie-uitleg](../README.md#een-skill-installeren)).
2. Vraag bijvoorbeeld:
   - *"Wat heb ik laten liggen?"*
   - *"Wat kan ik doen tussen kerst en oud en nieuw?"*
   - *"Ik heb eindelijk een rustige week, help me mijn achterstand wegwerken."*
3. De skill stelt vooraf geen vragen en gaat direct zoeken. Je krijgt een lijst in drie groepen: *Afmaken*, *Verdiepen* en *Slimmer maken*. Bij elke klus staat wat de skill zag, wat hij voor je maakt en hoeveel tijd jij zelf nog kwijt bent.
4. Vink aan wat je wilt laten voorbereiden, geef aan wat al af is, vul eventueel zelf iets aan en klik op *Ga aan de slag*. In ChatGPT krijg je dezelfde lijst genummerd in de chat en antwoord je met de nummers.
5. Je krijgt per gekozen klus een bruikbaar stuk, zoals een volgende versie, een notitie, een sjabloon of een conceptbericht, en één overzicht van wat jij nog moet doen.

## Wat zit erin

| Bestand | Wat het is |
|---|---|
| `ICTRecht-een-schone-lei-voor-2027.skill` | Kant-en-klaar bestand om te uploaden in Claude of ChatGPT |
| `een-schone-lei-voor-2027/SKILL.md` | De instructies van de skill (leesbaar, aanpasbaar) |
| `een-schone-lei-voor-2027/assets/keuzelijst-widget.html` | De aanvinklijst die in Claude in de chat verschijnt, met een teller van de tijd die voor jou overblijft |
| `een-schone-lei-voor-2027/agents/openai.yaml` | Weergavenaam en korte omschrijving voor ChatGPT |

## Goed om te weten

- **Eerst kiezen, dan werken.** De skill begint aan geen enkele klus voordat jij je keuze hebt gemaakt.
- **Er gaat niets de deur uit.** De skill verstuurt, publiceert, plant, verwijdert en overschrijft niets. Een mail blijft een concept, een bestaand bestand krijgt een nieuwe versie ernaast.
- **Het blijft vakantie.** Een korte, haalbare lijst gaat voor een volledige. Kies je meer dan drie klussen, dan begint de skill met de drie die het meeste opleveren.
- **Geen verwijten.** Een gesprek laat zien waar je mee bezig was, niet of je het daarna hebt afgerond. De skill schrijft daarom wat hij zag en wanneer, en nooit dat iets niet af is.
- **Privézaken blijven van de lijst.** Onderwerpen als gezondheid, geld, relaties, salaris en solliciteren laat de skill weg, want de lijst kan op een gedeeld scherm staan. Je kunt zo'n onderwerp wel zelf toevoegen.
- **Jouw keuzes blijven van jou.** Beslissingen neemt de skill niet zelf: die staan in het stuk als `[KEUZE: ...]`, ontbrekende gegevens als `[AANVULLEN: ...]`.
- De skill kijkt alleen in je gesprekken en memory. Mail, agenda en documenten doorzoekt hij alleen als je daarom vraagt. Kan hij je eerdere gesprekken niet inzien, dan zegt hij dat en vraagt hij je drie tot vijf dingen te noemen die zijn blijven liggen.
- Een deadline vóór 4 januari of een wettelijke termijn staat apart boven de lijst: die kan niet wachten op een rustig moment.
- De skill werkt ook in een andere rustige periode, zoals de zomer of een week zonder afspraken.
