# Dag 2 · Jouw glazen bol voor 2027

Een persoonlijk visiedocument met de trends en verwachtingen voor volgend jaar, afgeleid van de onderwerpen waar jij het afgelopen jaar met Claude of ChatGPT aan werkte. De skill kijkt eerst terug in je gesprekken en memory, zoekt daarna per thema op wat er voor 2027 al vaststaat (wetgeving, deadlines, aangekondigde plannen) en formuleert daaruit toetsbare verwachtingen met een zekerheidsniveau. Het resultaat is een Word-document van 10 tot 20 pagina's, met een agenda voor het jaar, jouw koers en een scorekaart om over een jaar na te lopen.

## Zo gebruik je hem

1. Download [`ICTRecht-jouwglazenbolvoor2027.skill`](ICTRecht-jouwglazenbolvoor2027.skill) en voeg hem toe aan Claude of ChatGPT (zie de [installatie-uitleg](../README.md#een-skill-installeren)).
2. Vraag: *"Maak mijn glazen bol voor 2027"* of *"Wat gaat er volgend jaar spelen in mijn vakgebied?"*
3. Je krijgt eerst een aanvinklijst met de thema's die de skill in je gesprekken vond. Kies er vijf tot acht en zeg voor wie het document is (alleen voor jezelf, intern delen of extern delen).
4. Daarna schrijft de skill het document en levert het op als Word-bestand.

## Wat zit erin

| Bestand | Wat het is |
|---|---|
| `ICTRecht-jouwglazenbolvoor2027.skill` | Kant-en-klaar bestand om te uploaden in Claude of ChatGPT |
| `jouwglazenbolvoor2027/SKILL.md` | De instructies van de skill (leesbaar, aanpasbaar) |
| `jouwglazenbolvoor2027/assets/keuzelijst-widget.html` | De aanvinklijst met thema's die je in stap 3 te zien krijgt |
| `jouwglazenbolvoor2027/assets/voorbeeld-glazenbol.json` | Een werkend voorbeeld met fictieve inhoud |
| `jouwglazenbolvoor2027/references/glazenbol-schema.md` | De opbouw van het document en de schrijfaanwijzingen per onderdeel |
| `jouwglazenbolvoor2027/references/huisstijl.md` | Kleuren, letters en vaste elementen van de opmaak |
| `jouwglazenbolvoor2027/scripts/bouw_glazenbol.js` | Bouwt het Word-document |
| `jouwglazenbolvoor2027/scripts/indexeer_export.py` | Maakt een index van een data-export van je gesprekken |

## Goed om te weten

- De skill houdt drie dingen strikt uit elkaar: wat jij zag in je werk, wat vaststaat voor volgend jaar (met bron en datum) en wat de skill verwacht (met zekerheid en termijn).
- Elke verwachting is toetsbaar en kan misgaan. Achterin zit een scorekaart om eind 2027 na te lopen wat er uitkwam.
- De skill verzint geen bronnen, cijfers of citaten. Wat alleen jij weet of nog moet kiezen, staat gemarkeerd in het document en wordt achterin op een rij gezet.
- Privézaken, salaris, sollicitaties en oordelen over collega's blijven buiten het document, ook als je gesprekken er vol mee staan.
- Heeft je AI-omgeving geen webzoeken, dan maakt de skill het document toch, maar markeert hij alle feiten over volgend jaar als nog te controleren.
