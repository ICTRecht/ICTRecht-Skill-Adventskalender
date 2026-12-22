# Dag 16 · Pre-DPIA voor de Kerstman

Wil je op de valreep jouw cadeau toetsen aan de AVG? Net op tijd! Deze skill voert in een paar vragen een pre-DPIA uit op een kerstcadeau, van AI-knuffel tot smartwatch of dagboek met vingerafdrukslot. Hoef je het enkel nog in te pakken, of is een DPIA verplicht?

Het cadeau is het onderwerp. De Kerstman is een schakel in de keten, en die kan het risico flink verhogen: houdt hij de inlog, of vertelt het cadeau hem of het kind lief was?

## Zo gebruik je hem

1. Download [`ICTRecht-pre-dpia-kerstman.skill`](ICTRecht-pre-dpia-kerstman.skill) en voeg hem toe aan Claude of ChatGPT (zie de [installatie-uitleg](../README.md#een-skill-installeren)).
2. Vraag bijvoorbeeld: *"Toets mijn kerstcadeau: een AI-knuffel die terugpraat."*
3. Je beantwoordt een paar vragen: wat het cadeau opmerkt, wat het ermee doet, voor wie het is, of de ontvanger het weet, en of de Kerstman klaar is na het inpakken.
4. Je krijgt het antwoord in de chat en een pre-DPIA-kaart in vijf lagen. Rechts in de banner staat de Kerstman: boos bij een verplichte DPIA, blij als er geen DPIA nodig is, en schouderophalend als het oordeel afhangt van iets wat je niet wist.
   1. **Het cadeau**: wat voor gegevens worden er verwerkt en waar gaan die heen?
   2. **Is een DPIA verplicht?** Volgens de AP-lijst en de negen EDPB-criteria
   3. **Mogelijke risico's**: hooguit drie, door het cadeau of door de Kerstman
   4. **Wat als?** Klikbare knoppen: wanneer was het geen DPIA geweest, en andersom
   5. **Goed om te weten**: rolverdeling, thuisgebruik en wat dit wel en niet is

## Wat zit erin

| Bestand | Wat het is |
|---|---|
| `ICTRecht-pre-dpia-kerstman.skill` | Kant-en-klaar bestand om te uploaden in Claude of ChatGPT |
| `pre-dpia-kerstman/SKILL.md` | De instructies van de skill |
| `pre-dpia-kerstman/references/regels.json` | De regels: vragen, criteria, AP-lijst, risico's en teksten |
| `pre-dpia-kerstman/references/toetsingskader.md` | De beslisregel en wat we precies toetsen |
| `pre-dpia-kerstman/references/functies.md` | Wat veelgevraagde cadeaus meestal doen, met voorbeelden en bronnen |
| `pre-dpia-kerstman/scripts/pre_dpia.py` | Past de regels toe en vult de kaart |
| `pre-dpia-kerstman/assets/pre-dpia-kaart.html` | Het sjabloon van de kaart |
| `pre-dpia-kerstman/agents/openai.yaml` | Weergavenaam en korte omschrijving voor ChatGPT |
| `pre-dpia-kerstman/evals/` | Zes testcases: AI-knuffel, prentenboek, vingerafdrukslot, smartwatch voor opa, een hele verlanglijst en een echte verwerking |

## Goed om te weten

- **Dit is een pre-DPIA, geen DPIA.** Het beantwoordt of een DPIA nodig is en noemt de grootste risico's. Wat niet gevraagd is, neemt de skill aan als nog niet geregeld; daarom is de ernst steeds "mogelijk".
- **Rolverdeling.** De DPIA-plicht rust op de verwerkingsverantwoordelijke. Wie dat is, laat de Kerstman in het midden: hij houdt niet van discussies over rolverdeling.
- **De hele keten, met de focus buiten huis.** De Kerstman toetst wat er met de gegevens gebeurt in de gehele keten: van de fabrikant van het cadeau en eventuele onderaannemers, tot mogelijk zelfs de Kerstman. Voor puur persoonlijk en huishoudelijk gebruik geldt de AVG niet (huishoudelijke uitzondering). Daarom gaat het om de gegevens die het huis na aanschaf verlaten, en om de vraag of anderen dan de ontvanger inzage krijgen. Wordt alles op het cadeau zelf opgeslagen, dan is er geen DPIA nodig, zolang het echt lokaal blijft.
- **De les.** Gaat er iets naar buiten, dan tellen "grootschalige verwerking" (het cadeau ligt in de winkel, dus mogelijk worden gegevens van veel afnemers verwerkt) en "gevoelige gegevens" (gesprekken, een gezichtsscan, emotieherkenning, medische informatie of een locatie) altijd mee. Twee criteria is genoeg: DPIA verplicht.
- **De AI telt en scoort niet zelf.** Het script past vaste regels toe. Daarvoor moet code-uitvoering aanstaan (Python 3, geen extra pakketten). Zonder code werkt de skill ook, maar dan past de AI de regels zelf toe en is er geen kaart.
- **Een echte verwerking?** Vraag je om een pre-DPIA voor bijvoorbeeld camera's op kantoor, dan toetst de skill alleen of een DPIA verplicht is, zonder grappen.
