# Dag 10 · Jaarrapportage

Een kort, zakelijk jaarverslag van je eigen werk: wat je dit jaar deed, voor wie en wat het opleverde. De skill zoekt in je memory en je eerdere gesprekken met Claude of ChatGPT uit waar je jaar over ging, legt de gevonden projecten en onderwerpen als aanvinklijst voor en schrijft pas daarna het verslag. Het resultaat is een Word-document van maximaal vijf pagina's in een rustige, neutrale opmaak, met het jaar in het kort, drie of vier hoogtepunten, het werk per thema en een korte vooruitblik. Handig voor je jaargesprek, je team of gewoon voor jezelf.

## Zo gebruik je hem

1. Download [`ICTRecht-jaarrapportage.skill`](ICTRecht-jaarrapportage.skill) en voeg hem toe aan Claude of ChatGPT (zie de [installatie-uitleg](../README.md#een-skill-installeren)).
2. Vraag: *"Maak mijn jaarverslag"*, *"Wat heb ik dit jaar allemaal gedaan?"* of *"Zet mijn projecten van dit jaar op een rij"*. Een kwartaal of halfjaar kan ook.
3. Je krijgt eerst een aanvinklijst met de projecten en onderwerpen die de skill vond. Vink aan wat erin moet en vul eventueel aan wat ontbreekt.
4. Daarna schrijft de skill het verslag en levert het op als Word-bestand, dat je zelf kunt bijwerken.

## Wat zit erin

| Bestand | Wat het is |
|---|---|
| `ICTRecht-jaarrapportage.skill` | Kant-en-klaar bestand om te uploaden in Claude of ChatGPT |
| `jaarrapportage/SKILL.md` | De instructies van de skill (leesbaar, aanpasbaar) |
| `jaarrapportage/assets/keuzelijst-widget.html` | De aanvinklijst met onderwerpen die je in stap 3 te zien krijgt |
| `jaarrapportage/assets/voorbeeld-verslag.json` | Een werkend voorbeeld met fictieve inhoud, goed voor vijf pagina's |
| `jaarrapportage/references/verslag-schema.md` | De opbouw van het verslag en de schrijfaanwijzingen per onderdeel |
| `jaarrapportage/references/huisstijl.md` | Kleuren, letters en vaste elementen van de opmaak |
| `jaarrapportage/scripts/bouw_verslag.js` | Bouwt het Word-document en telt de pagina's |
| `jaarrapportage/scripts/indexeer_export.py` | Maakt een index van een data-export van je gesprekken |

## Goed om te weten

- Het verslag gaat alleen over de inhoud van je werk. Er staan geen aantallen gesprekken in en niets over je AI-assistent of hoe het verslag tot stand kwam. Voor de speelse variant met cijfers is er [AI Wrapped](../dag-01/) van dag 1.
- De skill verzint geen resultaten, cijfers of citaten. Wat niet zeker is of wat alleen jij weet, staat gemarkeerd in het document (`[CHECK]` en `[AANVULLEN]`) en wordt bij het opleveren voor je op een rij gezet.
- Privézaken, salaris, sollicitaties en oordelen over collega's blijven buiten de lijst en buiten het verslag, ook als je gesprekken er vol mee staan. Gevoelige werkonderwerpen krijgen in de aanvinklijst een waarschuwing.
- Vijf pagina's is het maximum, geen doel. De skill kiest en kort in tot het past en maakt de letter of de marges nooit kleiner.
- De opmaak is bewust neutraal (nachtblauw met een terracotta accent, zonder logo), zodat het verslag bij elke organisatie past.
- De skill is het volledigst als je AI-assistent memory en gespreksgeschiedenis heeft. Zonder kun je een data-export van je gesprekken aanleveren of zelf een lijstje projecten geven.
