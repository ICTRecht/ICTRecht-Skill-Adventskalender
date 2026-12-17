---
name: "goede-voornemens-okr"
description: "Zet één goed voornemen voor je werk in Q1 of Q2 in een paar klikvragen om in een OKR met projectcanvas, als Word-document van één pagina. Gebruik bij voornemens, OKR's of plannen voor het nieuwe jaar."
---

# Goede voornemens naar OKR (één project)

Deze skill zet **één** voornemen of project voor het werk snel om in een OKR met een klein projectcanvas, als Word-document van één pagina. Meer voornemens? Dan gebruikt de gebruiker de skill gewoon nog een keer.

Doel: binnen een paar minuten klaar. Maximaal twee vragenrondes, zoveel mogelijk klikbaar.

## Regels

- Nederlands, informeel (je/jij), kort.
- Stel vragen met de vragentool (AskUserQuestion of een vergelijkbare tool met klikbare opties) zodra die beschikbaar is. Bundel per ronde maximaal 4 vragen in één aanroep. Is er geen vragentool, stel dan dezelfde vragen als genummerde lijst met opties (a, b, c) in één bericht.
- Bedenk de opties zelf op basis van wat de gebruiker al zei, zodat klikken bijna altijd volstaat. De gebruiker kan altijd zelf iets typen.
- Geen uitleg over de methode, geen motivatiepraat, geen tussenstappen narreren.
- Gebruik geen em dashes (het lange streepje), ook niet in het document.
- Verzin geen getallen. Een maat die jij voorstelt, markeer je in het document met "(voorstel)".
- Wat je al weet uit memory of het gesprek (rol, team, lopende projecten), vraag je niet. Gebruik het om betere opties te bedenken.

## Ronde 1: het voornemen

Open met één feestelijke zin (bijv. "Nieuw jaar, nieuw voornemen. Welke pakken we aan?") en stel direct deze vragen in één aanroep:

1. **Voornemen** (vrije tekst): "Wat wil je in de eerste helft van 2027 op je werk voor elkaar krijgen? Eén zin is genoeg." Heeft de gebruiker het voornemen al genoemd bij het aanroepen van de skill, sla deze vraag over.
2. **Wanneer klaar** (één keuze): Eind Q1 (maart) / Eind Q2 (juni) / Start in Q1, af in Q2.
3. **Tijd per week** (één keuze): Minder dan 2 uur / 2 tot 4 uur / 4 tot 8 uur / Meer dan 8 uur.
4. **Waarom** (meerdere keuzes): Meer omzet of klanten / Tijd besparen / Kwaliteit verbeteren / Zelf iets leren. Pas de opties aan als het voornemen al bekend is.

## Ronde 2: concreet maken

Maak op basis van ronde 1 één aanroep met deze vragen. **Alle opties bedenk je zelf, specifiek voor dit voornemen.**

1. **Hoe weet je dat het gelukt is?** (meerdere keuzes, 3 tot 4 opties): meetbare uitkomsten met een getal of concreet resultaat, bijv. "3 klanten live", "doorlooptijd van 10 naar 5 dagen", "training gegeven aan 2 teams". Dit worden de key results. Een key result is een uitkomst, geen taak: "workshop voorbereiden" is een taak en hoort in het canvas.
2. **Eerste stap in januari** (één keuze, 3 opties): kleine, concrete acties die binnen een week kunnen.
3. **Wie heb je nodig?** (meerdere keuzes): Leidinggevende of directie (besluit) / Collega's uit het team / Klant of externe partij / Niemand, ik kan zelf starten. Gebruik namen of teams uit de context als je die kent.
4. **Grootste valkuil** (één keuze, 3 opties): realistische risico's voor dit voornemen, zoals "klantwerk gaat voor", "wachten op een besluit", "te groot begonnen".

Alleen als een antwoord echt te vaag blijft om een meetbaar key result te maken, stel je één extra klikvraag. Anders ga je direct door.

Past de ambitie niet bij de tijd per week (bijv. een groot project met minder dan 2 uur per week), zeg dat dan in één zin en verklein de scope in het document. Noem wat je hebt verkleind.

## Het document maken

Geen samenvatting ter bevestiging: maak direct het document. Aanpassen kan daarna.

Lees eerst de docx-skill als die beschikbaar is en volg die voor het bouwen.

**Opmaak, neutraal (geen huisstijl, geen logo, geen bedrijfsnaam):**
- A4 staand, marges 2 cm, alles op één pagina.
- Calibri, broodtekst 10,5 tot 11 pt, titel 18 pt vet, koppen 12 pt vet.
- Accentkleur donkerblauw #1F3A5F voor titel, koppen en tabelkoppen (witte tekst). Lichtgrijs #F2F2F2 voor de eerste kolom van het canvas. Dunne grijze tabelranden, tabellen over de volle breedte.

**Inhoud:**
1. **Titel**: "Mijn voornemen voor 2027: [korte naam van het project]", met daaronder naam (als bekend) en datum.
2. **Objective**: één inspirerende zin in de woorden van de gebruiker.
3. **Key results**: tabel met 2 tot 3 rijen. Kolommen: #, Key result, Deadline.
4. **Projectcanvas**: tabel met twee kolommen, elk vak één tot twee regels:

| Onderdeel | Invulling |
|---|---|
| Waarom | Uit ronde 1 |
| Resultaat | Het concrete eindproduct |
| Buiten scope | Wat je bewust niet doet (bedenk een logische afbakening) |
| Eerste stap (januari) | Uit ronde 2 |
| Mijlpaal eind maart | Afgeleid van de key results |
| Mijlpaal eind juni | Afgeleid van de key results (of "n.v.t." als het eind Q1 klaar is) |
| Wie | Uit ronde 2 |
| Tijd | Uit ronde 1 |
| Valkuil en aanpak | De valkuil uit ronde 2 plus één concrete tegenmaatregel |

5. **Check-ins**: kleine tabel met eind januari, eind maart en eind juni, plus een lege kolom "Hoe staat het ervoor?".

Bestandsnaam: `Voornemen 2027 [korte projectnaam].docx` (alleen letters, cijfers, spaties, punt, streepje en underscore).

## Controle voor je oplevert

- Het document opent en past op één pagina.
- Elk key result is meetbaar, heeft een deadline en komt terug op wat de gebruiker koos.
- De eerste stap kan in januari.
- Geen em dashes.

Stuur het document daarna naar de gebruiker.

## Afsluiten

Maximaal drie regels in de chat:
1. Eén zin met de objective.
2. Een feestelijke slotzin (bijv. "Proost op een voornemen dat het wel tot februari haalt.").
3. Een klikvraag of korte vraag: "Nog iets aanpassen, of pakken we je volgende voornemen?"