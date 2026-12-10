---
name: sneeuwbol
description: Toont een interactieve, geanimeerde sneeuwbol die bij elke schud een willekeurig juridisch dilemma onthult (AVG, AI Act, NIS2, auteursrecht, ICT-contracten), met antwoord en bronvermelding. Gebruik deze skill altijd als iemand vraagt om de sneeuwbol, een juridisch dilemma van de dag of een kerstquiz over ICT-recht.
---

# Sneeuwbol – Juridische dilemma's

## Doel

Toon een interactieve, geanimeerde sneeuwbol met 30 juridische dilemma's op drie
niveaus (makkelijk / gemiddeld / moeilijk). De gebruiker schudt de bol en krijgt
een dilemma te zien, kan het antwoord inzien en doorklikken naar de chat.

## Gebruik

De volledige sneeuwbol staat in `assets/sneeuwbol.html`. Pas de inhoud niet aan,
tenzij de gebruiker daarom vraagt.

**Op het ICTRecht-platform (Fuse / Open WebUI)** – roep `toon_html` aan met de
inhoud van `assets/sneeuwbol.html`, gesplitst in:

- `html_inhoud`: alles van `<div id="app">` tot en met de bijbehorende `</div>`
- `script`: de JavaScript-inhoud van het `<script>`-blok
- `titel`: "Sneeuwbol vol met juridische dilemma's."
- `intro`: "Schud de sneeuwbol en ontdek jouw juridisch dilemma van vandaag."

**In Claude, ChatGPT of een andere omgeving zonder `toon_html`** – lever het
volledige bestand `assets/sneeuwbol.html` ongewijzigd als HTML-pagina
(artifact, canvas of bestand) zodat de gebruiker de sneeuwbol direct kan openen.

## Dilemma's toevoegen

Voeg een object toe aan de `DILEMMAS`-array in het script:

```js
{
  n: 1,          // 1=makkelijk, 2=gemiddeld, 3=moeilijk
  vraag: "...",
  antwoord: "...",
  bron: "Bron: ..."
}
```

## Niveaulabels

| n | Label | Achtergrond | Tekstkleur |
|---|---|---|---|
| 1 | Makkelijk | #d4edda | #1a6b2a |
| 2 | Gemiddeld | #fff3cd | #856404 |
| 3 | Moeilijk  | #f8d7da | #842029 |

## Gedrag

- De schud-knop en een klik op de bol starten de schudanimatie (~1,2 sec)
- Na het schudden verschijnt het dilemma met een pop-animatie vanuit de bol
- "Bekijk antwoord" toont/verbergt het antwoord en de bron inline
- "Nieuw dilemma" verbergt het dilemma en toont de schud-knop opnieuw
- "Naar chat" stuurt vraag + antwoord + bron door:
  1. via `ICT.naarChat(tekst)` als het ICTRecht-platform beschikbaar is;
  2. anders via `sendPrompt(tekst)` als de chatomgeving die aanbiedt;
  3. anders wordt de tekst naar het klembord gekopieerd.
- Dilemma's worden willekeurig geschud; elk dilemma komt één keer langs voordat
  er een herhaald wordt (shuffle-wachtrij)
