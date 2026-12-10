# Dag 11 · Sneeuwbol vol juridische dilemma's

Een interactieve, geanimeerde sneeuwbol. Je schudt hem en er dwarrelt een juridisch dilemma uit: een praktijkvraag over de AVG, de AI Act, NIS2, auteursrecht of ICT-contracten. Je denkt even na, klikt op *Bekijk antwoord* en ziet de uitleg met de wettelijke bron erbij. Er zitten 30 dilemma's in op drie niveaus (makkelijk, gemiddeld, moeilijk) en de bol onthoudt wat je al gehad hebt, dus je krijgt pas een herhaling als ze allemaal langs zijn geweest. Wil je verder praten over een dilemma, dan stuurt de knop *Naar chat* de vraag met het antwoord door naar je AI-assistent.

## Zo gebruik je hem

1. Download [`ICTRecht-sneeuwbol.skill`](ICTRecht-sneeuwbol.skill) en voeg hem toe aan Claude of ChatGPT (zie de [installatie-uitleg](../README.md#een-skill-installeren)).
2. Vraag: *"Schud de sneeuwbol"*, *"Geef me het juridisch dilemma van vandaag"* of *"Doe een kerstquiz over ICT-recht"*.
3. Je krijgt de sneeuwbol als HTML-pagina (in Claude als artifact, in ChatGPT als canvas of bestand). Klik op de bol of op *Schud* en het eerste dilemma verschijnt.

## Wat zit erin

| Bestand | Wat het is |
|---|---|
| `ICTRecht-sneeuwbol.skill` | Kant-en-klaar bestand om te uploaden in Claude of ChatGPT |
| `sneeuwbol/SKILL.md` | De instructies van de skill (leesbaar, aanpasbaar) |
| `sneeuwbol/assets/sneeuwbol.html` | De sneeuwbol zelf: animatie, de 30 dilemma's met antwoorden en bronnen, en de knoppen |

## Goed om te weten

- De sneeuwbol is één los HTML-bestand. Je kunt hem ook zonder AI-assistent gebruiken: open `sneeuwbol/assets/sneeuwbol.html` in je browser.
- Eigen dilemma's toevoegen kan door een regel aan de lijst `DILEMMAS` in het HTML-bestand toe te voegen; hoe dat eruitziet staat in `SKILL.md`.
- De antwoorden zijn kort en bedoeld als quiz, niet als advies. Voor een echte casus kijk je even verder dan de bron die de bol noemt.
- De skill is gemaakt voor het ICTRecht-platform en werkt daar met de ingebouwde HTML-weergave. In Claude en ChatGPT levert hij het bestand als pagina, de knop *Naar chat* kopieert dan de tekst naar je klembord als de chatomgeving geen directe doorstuurfunctie heeft.
