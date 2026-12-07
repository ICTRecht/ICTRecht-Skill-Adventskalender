# Dag 5 · Contractpakketanalyse

Een raamovereenkomst, een SOW, een SLA, een verwerkersovereenkomst, drie wijzigingen en twee sets algemene voorwaarden: wat geldt er nu eigenlijk? Deze skill analyseert een heel pakket samenhangende contracten in één keer. Hij stelt de rangorde vast, zet per onderwerp op een rij wat er nu geldt, en vindt conflicten, overlappingen, hiaten, definitieverschillen en ontbrekende bijlagen. Met een ketenkaart laat hij zien waar een partij haar klant meer belooft dan zij bij haar eigen leverancier kan verhalen, in euro's waar dat kan.

## Zo gebruik je hem

1. Download [`ICTRecht-contractpakket-analyse.skill`](ICTRecht-contractpakket-analyse.skill) en voeg hem toe aan Claude of ChatGPT (zie de [installatie-uitleg](../README.md#een-skill-installeren)).
2. Upload de contracten (pdf, Word of tekst) en vraag bijvoorbeeld: *"Wat zijn nu de finale afspraken in dit pakket?"*, *"Sluiten onze afspraken met de leverancier aan op wat we de klant beloven?"* of *"Maak een back-to-back-analyse van deze contracten."*
3. De skill stelt twee vragen vooraf: welke uitvoer je wilt (dashboard, pdf of beide) en voor welke partij hij analyseert. Daarna krijg je een interactief dashboard met een takenlijst, per taak twee of drie routes om het op te lossen en kant-en-klare clausuletekst, en een pdf-rapport met managementsamenvatting, actielijst, ketenkaart en alle citaten.

Wil je eerst zien wat hij doet? In `testdossier/` zit een fictief pakket van acht contracten met tien ingebouwde gebreken. Vraag: *"Analyseer het testdossier uit de skill."*

## Wat zit erin

| Bestand | Wat het is |
|---|---|
| `ICTRecht-contractpakket-analyse.skill` | Kant-en-klaar bestand om te uploaden in Claude of ChatGPT |
| `contractpakket-analyse/SKILL.md` | De instructies van de skill (leesbaar, aanpasbaar) |
| `contractpakket-analyse/references/rangorde.md` | Hoe de rangorde wordt bepaald: voorrangsclausules, wijzigingen, algemene voorwaarden en ongetekende stukken |
| `contractpakket-analyse/references/onderwerpen.json` | De onderwerpen waarop elk contract wordt uitgelezen, met eenheid per onderwerp |
| `contractpakket-analyse/scripts/extract_text.py` | Haalt de tekst uit pdf-, Word- en tekstbestanden |
| `contractpakket-analyse/scripts/verify_citations.py` | Controleert of elk citaat letterlijk in de bron staat |
| `contractpakket-analyse/scripts/compare.py` | Vergelijkt de bepalingen binnen een relatie en door de keten heen, en rekent de ongedekte aansprakelijkheid uit |
| `contractpakket-analyse/scripts/render.py` | Maakt het dashboard en het pdf-rapport |
| `contractpakket-analyse/scripts/eval.py` | Meet of een analyse de bekende gebreken uit het testdossier vindt |
| `contractpakket-analyse/scripts/common.py` | Gedeelde hulpfuncties voor de andere scripts |
| `contractpakket-analyse/assets/` | De opmaak van het dashboard en de pdf in ICTRecht-huisstijl |
| `contractpakket-analyse/testdossier/` | Acht fictieve contracten, de antwoordsleutel en een voorbeeldanalyse |

## Goed om te weten

- Geen bewering zonder citaat. Elk citaat wordt door een script letterlijk teruggezocht in de bron. Een citaat dat niet klopt, komt niet in het rapport.
- De skill verzint geen rangorde. Als geen clausule beslist welk document voorgaat, blijft het conflict onbeslist en staat de inschatting in de toelichting.
- De taakverdeling is bewust: de AI doet het juridische werk (rangorde, uitlezen, duiden, voorstellen), de scripts doen het controleren, vergelijken en rekenen. Daarvoor moet je omgeving Python kunnen uitvoeren, dus code-uitvoering moet aanstaan.
- E-mails en gespreksverslagen tellen als signaal, niet als onderdeel van de rangorde.
- Het dashboard bewaart status, gekozen route en notities in je browser. Er gaat niets naar een server. De lettertypen komen wel van Google Fonts.
- Voor het pdf-rapport is `weasyprint` nodig, voor pdf-invoer `pdftotext` en voor Word-invoer `pandoc` of `python-docx`. Zonder `weasyprint` krijg je alleen het dashboard.
- De partijen in het testdossier zijn verzonnen.
- Het blijft een analysehulp: laat de uitkomst nakijken door een jurist voordat je ermee gaat onderhandelen.
