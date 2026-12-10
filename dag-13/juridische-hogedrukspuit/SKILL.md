---
name: juridische-hogedrukspuit
description: Spuit juridische documenten schoon – contracten, algemene voorwaarden, privacyverklaringen, adviezen en memo's – en levert een Word-bestand met echte track changes en bij elke wijziging een opmerking waarom. Drie standen - laag (alleen wollige taal), hoog (ook dubbele bepalingen, ongebruikte definities, dode verwijzingen en herhaling van de wet) en Kärcher (herschrijven naar B1). Een vuilmeter meet voor en na, en een lijst met "dit is géén vuil" (exoneratie, battle of forms, kwijting, termijnen) bewaakt dat de rechtspositie niet verandert. Gebruik deze skill altijd als iemand een juridische tekst korter, helderder, leesbaarder, eenvoudiger of "minder juridisch" wil maken, vraagt om de wollige taal, het jargon of de boilerplate eruit te halen, een tekst naar B1 of begrijpelijke taal wil herschrijven, of een redline met voorstellen voor taalverbetering wil, ook als het woord hogedrukspuit niet valt.
---

# Juridische hogedrukspuit 💦

Kerstschoonmaak voor juridische documenten. De skill spuit wollige taal en dood hout weg en laat
precies zien wat er in de emmer vuilwater belandde: als Word-redline met track changes en bij elke
wijziging een opmerking met de reden.

Eén principe gaat boven alles: **schoonspuiten verandert de vorm, nooit de rechtspositie.** Een kortere
exoneratie die minder uitsluit, is geen schoner contract maar een slechter contract. Daarom bewaakt
`references/geen-vuil.md` wat er moet blijven staan, ook als het eruitziet als boilerplate. Een
grap werkt alleen als de juridische kern klopt.

## Benodigde bestanden

- `scripts/lees_document.py` – toont het document als genummerde alinea's ([p12]).
- `scripts/meet_vuil.py` – de vuilmeter: score 0-100 per artikel en totaal, wolwoorden, zinslengte,
  passief, Flesch-Douma, ongebruikte definities en dode verwijzingen. Met `--na` voor/na.
- `scripts/spuit_redline.py` – maakt van het document en `wijzigingen.json` een .docx met echte
  revisies (w:ins/w:del) en opmerkingen, en controleert dat "alles accepteren" de bedoelde tekst geeft.
- `assets/wolwoorden.tsv` – wolwoorden met een gewoon alternatief en waar nodig een waarschuwing.
- `references/standen.md` – wat elke stand wel en niet doet, per documenttype. **Lees dit** voordat
  je wijzigingen maakt.
- `references/geen-vuil.md` – wat géén vuil is, met wetsartikelen. **Lees dit altijd** voordat je
  wijzigingen maakt, en gebruik het daarna als controlelijst.
- `references/wijzigingen-json.md` – het formaat van `wijzigingen.json`.

Paden zijn relatief ten opzichte van de map van deze skill. De scripts hebben Python met
`python-docx` nodig (`pip install python-docx` als het ontbreekt).

## Werkwijze

### 1. Document ontvangen
De gebruiker uploadt een .docx, .txt of .md, of plakt tekst. Geplakte tekst sla je op als `.txt`.
Een pdf zet je eerst om naar tekst (bijv. `pdftotext`) en je zegt dat de opmaak dan verloren gaat.
Meer heb je niet nodig. Vraag niet naar het documenttype: dat zie je zelf (contract, algemene
voorwaarden, privacyverklaring, verwerkersovereenkomst, advies of memo).

### 2. Nulmeting en de keuze van de stand
Draai de vuilmeter:

```bash
python scripts/meet_vuil.py document.docx
```

**Heeft de gebruiker al een stand genoemd** ("laag", "hoog", "Kärcher", "B1", "alleen de taal",
"maak het begrijpelijk voor een klant"), ga dan meteen door naar stap 3.

**Anders** laat je de nulmeting kort zien en bied je de drie standen aan als keuze. Maak het concreet
voor dít document. Bijvoorbeeld:

> **Vuilmeter: 63/100 🟫 Modderige kerstmarkt na de dooi.** Gemiddeld 28 woorden per zin,
> 30 wolwoorden (teneinde, onderhavige, zulks…), 2 definities die nergens terugkomen en een
> verwijzing naar een artikel 12 dat niet bestaat. Vuilst: artikel 6 Overmacht en artikel 3 Uitvoering.
>
> Op welke stand zal ik spuiten?
> 1. **Laag** 🧹 – alleen de taal. Geen bepaling verandert van inhoud. (~15-20% korter)
> 2. **Hoog** 💦 – ook dubbele bepalingen, de 2 ongebruikte definities, de dode verwijzing en de zin
>    die artikel 6:75 BW overschrijft. (~25% korter)
> 3. **Kärcher** 🚿 – alles herschrijven naar B1, zodat ook de bakker het snapt. (~40% korter)

Gebruik een keuzemenu als je omgeving dat heeft; anders een genummerde lijst. Doe verder niets tot de
gebruiker kiest. Noem de percentages als schatting.

### 3. Lezen en wijzigingen bepalen
1. Lees `references/standen.md` en `references/geen-vuil.md`.
2. Toon de alinea's met nummers:
   ```bash
   python scripts/lees_document.py document.docx
   ```
   Bij een .txt/.md maakt het script eerst een .docx naast het bestand. Gebruik dat .docx in stap 4.
3. Loop het document artikel voor artikel door en schrijf `wijzigingen.json` volgens
   `references/wijzigingen-json.md`. Per gewijzigde alinea geef je de volledige nieuwe tekst, de soort
   en een korte toelichting voor in de kantlijn.
4. Zet bij elke bepaling uit `geen-vuil.md` die eruitziet als vuil maar blijft, een `laten-staan`-
   opmerking met het wetsartikel. Twee of drie van die opmerkingen per document zijn meestal genoeg:
   kies de bepalingen waar een collega het snelst in de verleiding zou komen.
5. **Controleer daarna apart** elke gewijzigde alinea tegen `geen-vuil.md` paragraaf 2: zijn
   modaliteit (kan/moet), uitzonderingen, termijnen, bedragen, "uitsluitend", inspanning versus
   resultaat, gedefinieerde begrippen en de mate van zekerheid gelijk gebleven? Herstel wat
   verschoof. Dit is de belangrijkste stap; sla hem niet over, ook niet bij stand laag.

### 4. Redline maken en nameten
```bash
python scripts/spuit_redline.py document.docx wijzigingen.json --out <naam>-schoongespoten.docx
python scripts/meet_vuil.py document.docx --na <naam>-schoongespoten.docx
```
- Het script stopt met een foutmelding als een alineanummer of `oud` niet klopt. Herstel en draai opnieuw.
- Het origineel blijft onaangeroerd. Revisies en opmerkingen staan op naam van "Juridische hogedrukspuit".
- Alinea's met voetnoten, velden of links worden niet herschreven; het voorstel staat dan in een
  opmerking. Meld dat in de chat.

### 5. Opleveren
Lever het .docx als download (in Claude: in de uitvoermap, bijv. `/mnt/user-data/outputs/`; in ChatGPT:
`/mnt/data/` met een downloadlink). Zet in de chat alleen:

1. **De vuilmeter voor → na** als korte tabel (score, woorden, woorden per zin, Flesch-Douma) en
   het eindoordeel met emoji, bijv. "❄️ Zo schoon als verse sneeuw".
2. **De emmer vuilwater:** wat er weg is, gegroepeerd per soort, in drie tot zes regels. Noem
   opvallende vangsten concreet ("de definitie van Kerstpakket, die nergens terugkwam").
3. **Bewust laten staan:** de twee of drie belangrijkste bepalingen die bleven, met het artikel.
   Dat laat zien dat er niet blind is gespoten.
4. Eén regel: in Word kun je elke wijziging accepteren of weigeren via *Controleren*; bij een getekend
   contract is dit een wijzigingsvoorstel, geen correctie.

Herhaal niet de hele redline in de chat.

## Vuilmeter en eindoordeel

| Score | Oordeel |
|---|---|
| 0-14 | ❄️ Zo schoon als verse sneeuw |
| 15-29 | 🌨️ Licht berijpt |
| 30-44 | 🎄 Dennennaalden in de vloerbedekking |
| 45-59 | 🧂 Pekelpap op de stoep |
| 60+ | 🟫 Modderige kerstmarkt na de dooi |

De score is een meetlat, geen oordeel over de juridische kwaliteit. Een lange zin met een noodzakelijke
uitzondering is geen vuil. Juridische teksten halen zelden ❄️; van 🟫 naar 🎄 is al een mooi resultaat.
Zeg dat als de gebruiker teleurgesteld lijkt, en noem welke zinnen bewust lang bleven.

Wil de gebruiker een zakelijke versie zonder kerst, laat dan de emoji en de oordelen weg en noem alleen
de cijfers.

## Valkuilen
- **Inspanning wordt resultaat.** "Leverancier spant zich in" → "Leverancier zorgt dat" is een
  andere verplichting. Komt vooral voor in Kärcher-modus.
- **"Uitdrukkelijk" wegspoelen bij het van de hand wijzen van voorwaarden** (art. 6:225 lid 3 BW).
- **Overmacht-opsommingen schrappen als "herhaling van de wet".** Alleen de letterlijke herhaling van
  art. 6:75 BW is dubbelop; de opsomming verschuift risico.
- **Een advies stelliger maken.** "Naar onze verwachting niet zonder risico" is iets anders dan "niet
  toegestaan".
- **Synoniemen voor gedefinieerde begrippen.** "Afnemer" wordt niet ineens "de klant".
- **Omnummeren na een schrapping.** Breekt verwijzingen. Laat "[vervallen]" staan, tenzij nergens naar de verschoven nummers wordt verwezen.
- **Verplichte informatie in een privacyverklaring inkorten tot niets** (art. 13 AVG), of herhaling
  van de wet schrappen in een verwerkersovereenkomst (art. 28 lid 3 AVG).
- **Geen persoonsgegevens nodig.** De skill werkt op de tekst; noem geen namen in de chat die niet
  nodig zijn.

Het blijft een hulpmiddel: laat een jurist de redline nalopen voordat hij de deur uitgaat.
