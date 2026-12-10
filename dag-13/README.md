# Dag 13 · Juridische hogedrukspuit

Kerstschoonmaak voor je juridische documenten. Geef een contract, algemene voorwaarden, privacyverklaring of advies, en de hogedrukspuit spuit de wollige taal en het dode hout eruit. Je krijgt een Word-bestand met echte track changes terug, met bij elke wijziging een opmerking waarom. Een vuilmeter laat zien hoe vuil het document was en hoe schoon het nu is, van 🟫 *Modderige kerstmarkt na de dooi* tot ❄️ *Zo schoon als verse sneeuw*.

Het belangrijkste zit in wat hij níét wegspuit. Sommige zinnen lijken boilerplate, maar zonder die zin verandert de rechtspositie. Denk aan het uitdrukkelijk van de hand wijzen van andermans voorwaarden (art. 6:225 lid 3 BW), de uitzondering voor opzet en bewuste roekeloosheid in een exoneratie of een overmachtsopsomming die het risico van toeleveranciers verschuift. Die blijven staan, met een opmerking in de kantlijn waarom.

## Zo gebruik je hem

1. Download [`ICTRecht-juridische-hogedrukspuit.skill`](ICTRecht-juridische-hogedrukspuit.skill) en voeg hem toe aan Claude of ChatGPT (zie de [installatie-uitleg](../README.md#een-skill-installeren)).
2. Upload een document (.docx, .txt of .md, of plak de tekst) en vraag bijvoorbeeld:
   - *"Spuit de onzin uit deze SaaS-overeenkomst, standje hoog."*
   - *"Onze privacyverklaring leest als een belastingformulier. Kun je hem begrijpelijk maken voor bezoekers?"*
   - *"Spuit dit memo even schoon voordat het naar de klant gaat."*
3. Noem je geen stand, dan krijg je eerst de vuilmeter en een keuze uit drie standen:
   - **Laag** 🧹: alleen de taal. *Teneinde*, *onderhavige* en *zulks* gaan eruit, er verandert geen bepaling van inhoud.
   - **Hoog** 💦: ook dubbele bepalingen, definities die nergens terugkomen, verwijzingen naar artikelen die niet bestaan en zinnen die alleen de wet herhalen.
   - **Kärcher** 🚿: alles herschreven naar B1, voor lezers die geen jurist zijn.
4. Je krijgt een `…-schoongespoten.docx`. Open hem in Word en accepteer of weiger elke wijziging via *Controleren*. In de chat staan de vuilmeter voor en na, de emmer vuilwater (wat eruit is) en wat bewust is blijven staan.

In `evals/` zitten drie testcases met verzonnen documenten: een SaaS-overeenkomst met een bakkerij, een privacyverklaring van een kerstmarkt en een memo over kerstborrelfoto's op LinkedIn.

## Wat zit erin

| Bestand | Wat het is |
|---|---|
| `ICTRecht-juridische-hogedrukspuit.skill` | Kant-en-klaar bestand om te uploaden in Claude of ChatGPT |
| `juridische-hogedrukspuit/SKILL.md` | De instructies van de skill |
| `juridische-hogedrukspuit/scripts/meet_vuil.py` | De vuilmeter: vuilscore per artikel, woorden per zin, wolwoorden, passieve zinnen, leesbaarheid (Flesch-Douma), ongebruikte definities en dode verwijzingen, ook voor en na |
| `juridische-hogedrukspuit/scripts/spuit_redline.py` | Maakt een Word-bestand met echte revisies (`w:ins`/`w:del`) en opmerkingen. Vergelijkt per woord, behoudt de opmaak en controleert dat *alles accepteren* precies de bedoelde tekst geeft |
| `juridische-hogedrukspuit/scripts/lees_document.py` | Zet het document om naar genummerde alinea's, zodat elke wijziging op de goede plek landt |
| `juridische-hogedrukspuit/references/geen-vuil.md` | Wat géén vuil is, met wetsartikelen: battle of forms, exoneratie, overmacht, verzuim, verrekening, termijnen, forumkeuze, finale kwijting, de verplichte inhoud van privacyverklaringen (art. 13 AVG) en verwerkersovereenkomsten (art. 28 lid 3 AVG), en voorbehouden in adviezen |
| `juridische-hogedrukspuit/references/standen.md` | Wat elke stand wel en niet doet, per documenttype |
| `juridische-hogedrukspuit/references/wijzigingen-json.md` | Het formaat waarin de skill zijn wijzigingen aan het script geeft |
| `juridische-hogedrukspuit/assets/wolwoorden.tsv` | 80 wolwoorden met een gewoon alternatief, en waar nodig een waarschuwing (zoals bij *onverminderd* en *behoudens*) |
| `juridische-hogedrukspuit/agents/openai.yaml` | Weergavenaam en korte omschrijving voor ChatGPT |
| `juridische-hogedrukspuit/evals/` | Drie testcases met verzonnen documenten, de vraag en waar een goed antwoord aan moet voldoen |

## Goed om te weten

- Schoonspuiten verandert de vorm, nooit de rechtspositie. *Spant zich in* wordt nooit *zorgt dat*, *naar onze verwachting* wordt nooit *zeker*, en gedefinieerde begrippen houden hun naam.
- Eenvoudige taal is ook juridisch verstandig. Een onduidelijk beding in algemene voorwaarden wordt tegenover een consument uitgelegd in diens voordeel (art. 6:238 lid 2 BW), en een privacyverklaring moet in duidelijke en eenvoudige taal zijn opgesteld (art. 12 lid 1 AVG).
- De vuilmeter is een meetlat, geen oordeel. Een lange zin met een noodzakelijke uitzondering is geen vuil. Juridische teksten halen zelden ❄️, en van 🟫 naar 🎄 is al mooi.
- Nummering blijft heel. Schrapt de skill een artikel waarnaar verwezen kan worden, dan blijft het nummer staan.
- Alinea's met voetnoten, velden of links herschrijft het script niet. Het voorstel staat dan als opmerking in de kantlijn.
- Voor de scripts moet code-uitvoering aanstaan, met Python en `python-docx`.
- Bij een getekend contract is de redline een wijzigingsvoorstel, geen correctie.
- De bakkerij, de kerstmarkt en het logistieke bedrijf in de testcases zijn verzonnen.
- Het blijft een hulpmiddel: laat een jurist de redline nalopen voordat hij de deur uitgaat.
