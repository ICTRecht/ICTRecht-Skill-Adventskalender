# Dag 8 · Na-aap-detector

Is dit nou inspiratie of gewoon gejat? Deze skill legt twee uitingen naast elkaar: twee teksten of twee beelden, zoals een foto, illustratie, logo of poster, of een product met een paar foto's per uiting. Eerst meet hij nuchter wat gelijk is en wat anders: letterlijke zinnen, parafrases, vormen, kleuren en of iemand stiekem heeft gespiegeld. Daarna legt hij dat langs het auteursrecht. Sinds het Mio/konektra-arrest (HvJ EU, 4 december 2025) telt niet meer de totaalindruk, maar of creatieve elementen herkenbaar zijn overgenomen. Daarom vergelijkt de skill element voor element. Je krijgt een elementtabel, een risico-inschatting met vervolgstappen en een kerstoordeel.

## Zo gebruik je hem

1. Download [`ICTRecht-na-aap-detector.skill`](ICTRecht-na-aap-detector.skill) en voeg hem toe aan Claude of ChatGPT (zie de [installatie-uitleg](../README.md#een-skill-installeren)).
2. Upload of plak de twee uitingen en vraag bijvoorbeeld:
   - *"Lijkt de kerstkaart van onze concurrent niet te veel op de onze?"* met twee afbeeldingen
   - *"Hier is onze productomschrijving en die van een webshop. Hebben ze onze tekst overgenomen?"* met twee teksten
   - *"Ik wil iets maken in de stijl van deze poster. Hoe ver moet ik afwijken?"* met het origineel en je eigen schets
3. Je krijgt een interactief HTML-rapport in ICTRecht-stijl om te downloaden en in je browser te openen. Bij beelden schuif je A en B over elkaar, laat je B knipperen of zie je de verschillen oplichten; bij teksten staan ze naast elkaar met de overgenomen passages gemarkeerd. Het rapport volgt een vaste volgorde: wat objectief gelijk en anders is, wat dat auteursrechtelijk betekent (is het een werk, zijn creatieve elementen herkenbaar overgenomen, is er ontleend, gelden er beperkingen zoals citaat, parodie of pastiche, wie kan optreden en welke andere routes er zijn), een inschatting van hoog tot laag en een kerstoordeel met de kerstbalmeter.

Wil je eerst zien wat hij doet? In `evals/` zitten drie testcases met verzonnen materiaal: een kerstnieuwsbrief met een overgeschreven eindejaarsbericht, een kerstkaart met een oliebollenboom die gespiegeld en groen ingekleurd opduikt, en een houten designkerstboom met drie tegen twee aanzichten. Upload de bestanden uit de map `files` van een case en stel de vraag uit `prompt.md`.

## Wat zit erin

| Bestand | Wat het is |
|---|---|
| `ICTRecht-na-aap-detector.skill` | Kant-en-klaar bestand om te uploaden in Claude of ChatGPT |
| `na-aap-detector/SKILL.md` | De instructies van de skill (leesbaar, aanpasbaar) |
| `na-aap-detector/scripts/vergelijk_teksten.py` | Vindt letterlijke passages (ook als ze verplaatst zijn), dekking, parafrases per zin, volgorde en gedeelde zeldzame woorden. Leest txt, md, docx en pdf |
| `na-aap-detector/scripts/vergelijk_beelden.py` | Meet beeldgelijkenis op vorm, structuur, randen en kleurenpalet, ook gespiegeld. Koppelt bij meerdere foto's per uiting de aanzichten en maakt een overzichtsblad met verschilkaart |
| `na-aap-detector/references/juridisch-kader.md` | Werktoets, inbreuktoets, ontlening en beperkingen, met de Auteurswet, de InfoSoc-richtlijn en rechtspraak van Infopaq en Painer tot Mio/konektra en Pelham II, plus modellenrecht en slaafse nabootsing |
| `na-aap-detector/references/vergelijkingsmethode.md` | Hoe je elementen inventariseert en een status geeft (creatief, standaard, technisch, idee, derden), met checklists voor tekst, 2D en 3D en een risicotabel |
| `na-aap-detector/assets/rapport-sjabloon.md` | De vaste opbouw van het rapport |
| `na-aap-detector/scripts/maak_rapport.py` | Maakt van de analyse en de meting één interactief HTML-rapport |
| `na-aap-detector/assets/rapport.html` | Het sjabloon van het HTML-rapport: ICTRecht-kleuren, beeldschuif, tekstmarkering, filterbare elemententabel, afvinkbare vervolgstappen en een knop voor een zakelijke weergave zonder kerst |
| `na-aap-detector/references/rapport-json.md` | Welke velden de analyse voor het rapport nodig heeft, met `assets/voorbeeld-analyse.json` als voorbeeld |
| `na-aap-detector/agents/openai.yaml` | Weergavenaam en korte omschrijving voor ChatGPT |
| `na-aap-detector/evals/` | Drie testcases met verzonnen materiaal, de vraag en waar een goed antwoord aan moet voldoen |

## Goed om te weten

- Eerst beschrijven, dan oordelen. Wie meteen oordeelt, ziet wat hij verwacht. De juridische duiding bouwt daarom voort op een neutrale vergelijking per element.
- De scripts meten, de AI beoordeelt. Een hoge beeldscore kan vooral een witte achtergrond meten en een lage score kan een ingekleurde kopie missen. De skill bekijkt de beelden daarom altijd zelf en de kerstbalmeter volgt de juridische inschatting, niet de score.
- Een idee is vrij, de uitwerking niet. Twee kerstkaarten met een rendier delen een idee. Dezelfde eigenzinnige rendiertekening is iets anders. Clichés als "fijne feestdagen en een gezond nieuwjaar" bewijzen niets, en een andere kleur redt een kopie niet.
- Voor de scripts moet je omgeving Python kunnen uitvoeren, dus code-uitvoering moet aanstaan. Het beeldscript heeft `pillow` en `numpy` nodig, het tekstscript `python-docx` voor Word en `pdftotext` of `pypdf` voor pdf. Zonder code vergelijkt de skill handmatig en zegt hij dat in het rapport.
- Bij een product heb je van beide uitingen dezelfde aanzichten nodig. Ontbreekt er een, dan markeert de skill de elementen die daar zitten als onbekend en vraagt hij om die foto.
- Zonder datums is "wie was eerst" een aanname. Die staat dan bovenaan het rapport.
- Het rapport citeert alleen korte fragmenten en verwijst verder naar zinnummers, zodat het zelf geen kopie wordt.
- Wil je een zakelijk rapport voor een klant, vraag dan om het zonder kerstoordeel.
- De bakkerijen, nieuwsbrieven en kerstbomen in de testcases zijn verzonnen.
- Het blijft een analysehulp, geen juridisch advies. Wel een stevig begin van je dossier: laat een jurist meekijken voordat je iemand aanschrijft.
