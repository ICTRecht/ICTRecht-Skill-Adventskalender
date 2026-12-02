# Dag 3 · Termijnen rond de feestdagen

Valt je bezwaartermijn op eerste kerstdag? Loopt de 72 uur voor een datalekmelding dwars door oud en nieuw? Deze skill rekent juridische termijnen exact uit, inclusief weekenden, feestdagen en brugdagen, en legt uit welk artikel de datum bepaalt. Hij kent de Algemene termijnenwet (Awb, Rv, BW, Woo, UAVG, Cyberbeveiligingswet), Verordening 1182/71 voor EU-termijnen (AVG, AI Act, CRA, DORA met de weekendregel) en termijnen uit contracten.

## Zo gebruik je hem

1. Download [`ICTRecht-termijnen-rond-de-feestdagen.skill`](ICTRecht-termijnen-rond-de-feestdagen.skill) en voeg hem toe aan Claude of ChatGPT (zie de [installatie-uitleg](../README.md#een-skill-installeren)).
2. Vraag bijvoorbeeld: *"Het besluit is op 13 november bekendgemaakt. Tot wanneer kunnen we bezwaar maken?"* of *"We hebben op 31 december om 16:00 een datalek ontdekt. Wanneer moeten we melden?"*
3. Je krijgt de deadline met weekdag, de rekenstappen met artikelen en de punten om op te letten. Daarbij hoort een kleine app in ICTRecht-huisstijl die je op je telefoon kunt openen: een kerstige opening, de deadline met aftelteller, de berekening, een kalender met de feestdagen en knoppen om de deadline in je agenda te zetten (Google Agenda, Outlook of als los `.ics`-bestand).

## Wat zit erin

| Bestand | Wat het is |
|---|---|
| `ICTRecht-termijnen-rond-de-feestdagen.skill` | Kant-en-klaar bestand om te uploaden in Claude of ChatGPT |
| `termijnen-rond-de-feestdagen/SKILL.md` | De instructies van de skill (leesbaar, aanpasbaar) |
| `termijnen-rond-de-feestdagen/references/regels.md` | De rekenregels per regime en een overzicht van veelvoorkomende termijnen |
| `termijnen-rond-de-feestdagen/assets/termijn-app.html` | Het ICTRecht-huisstijltemplate van de app, met een voorbeeld erin |
| `termijnen-rond-de-feestdagen/scripts/termijn.py` | De termijncalculator, die ook losse `.ics`-bestanden en een printbare kalender kan maken |
| `termijnen-rond-de-feestdagen/scripts/bouw_app.py` | Vult het template met de berekening en de kersttekst |
| `termijnen-rond-de-feestdagen/scripts/feestdagen.py` | Nederlandse feestdagen en de bij KB gelijkgestelde brugdagen |

## Goed om te weten

- De AI rekent niet uit het hoofd: het script doet het rekenwerk. Daarvoor moet je omgeving Python kunnen uitvoeren, dus code-uitvoering moet aanstaan.
- Kerstavond en oudejaarsdag zijn geen feestdag. Die dagen tellen gewoon mee.
- Termijnen in uren worden nooit verlengd door een feestdag. De enige uitzondering is de DORA-weekendregel.
- Bij een cyberincident lopen vaak meer klokken tegelijk (Cbw en AVG). De skill rekent ze allemaal door, ook als je er maar één noemt.
- Brugdagen zijn bekend tot en met 2028. Daarna waarschuwt het script.
- Alle datums in de app komen uit de berekening. De AI schrijft alleen de kerstige tekst eromheen.
- Het blijft een rekenhulp: controleer altijd de toepasselijke regeling en het startmoment.
