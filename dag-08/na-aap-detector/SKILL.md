---
name: na-aap-detector
description: Vergelijkt twee uitingen – twee teksten of twee visuele uitingen (foto, illustratie, logo, kaart, poster, of een 3D-product met meerdere foto's per uiting) – en beschrijft analytisch de overeenkomsten en verschillen, met scripts voor letterlijke tekstoverlap en beeldgelijkenis. Plaatst die vergelijking daarna in auteursrechtelijk perspectief naar Nederlands en EU-recht (werktoets, herkenbare overname van creatieve elementen volgens Mio/konektra, ontlening, citaat, parodie en pastiche) met een risico-inschatting en een feestelijk kerstoordeel. Gebruik deze skill altijd als iemand twee teksten, ontwerpen, afbeeldingen of producten naast elkaar wil leggen, vraagt "is dit gejat?", "is dit plagiaat?", "lijkt dit te veel op ons ontwerp?", "maken ze inbreuk op ons auteursrecht?", "mag ik dit zo gebruiken?", "hoe verschillend moet het zijn?", of een kopie, namaak, nabootsing of copycat wil laten beoordelen, ook als het woord auteursrecht niet valt.
---

# Na-aap-detector

Deze skill legt twee uitingen naast elkaar en beantwoordt twee vragen, in deze volgorde:
1. **Wat is er precies hetzelfde en wat is anders?** Een neutrale, analytische vergelijking.
2. **Wat betekent dat auteursrechtelijk?** De vergelijking getoetst aan het actuele recht.

Die volgorde is bewust. Wie meteen oordeelt, ziet wat hij verwacht. Wie eerst beschrijft, ziet wat er
is. Bovendien is de juridische toets sinds het Mio/konektra-arrest (HvJ EU, 4 december 2025) een toets
per element: zijn *creatieve elementen* van A *herkenbaar* overgenomen in B? De totaalindruk beslist niet
meer. Een vergelijking element voor element is dus precies wat de juridische analyse nodig heeft.

De skill werkt voor collega's zonder kennis van auteursrecht: geef twee uitingen en hij doet de rest.

## Benodigde bestanden

- `scripts/vergelijk_teksten.py` – meet letterlijke overlap, parafrase en structuur tussen twee teksten.
- `scripts/vergelijk_beelden.py` – meet beeldgelijkenis (vorm, structuur, randen, kleur, ook gespiegeld)
  en maakt naast-elkaar-bladen met een verschilkaart; werkt met meerdere afbeeldingen per uiting.
- `references/vergelijkingsmethode.md` – hoe je elementen inventariseert en per element vergelijkt,
  met checklists voor tekst, 2D-beeld en 3D. **Lees dit altijd** voordat je de vergelijking schrijft.
- `references/juridisch-kader.md` – werktoets, inbreuktoets, ontlening, beperkingen, per soort uiting,
  met artikelen en rechtspraak. **Lees dit altijd** voordat je de auteursrechtelijke duiding schrijft.
- `assets/rapport-sjabloon.md` – de vaste opbouw van het rapport (inhoud, en de vorm voor een rapport in tekst).
- `scripts/maak_rapport.py` + `assets/rapport.html` – maken van jouw analyse en de meting één interactief
  HTML-rapport in ICTRecht-stijl, met een beeldschuif of gemarkeerde teksten naast elkaar.
- `references/rapport-json.md` – welke velden de analyse voor het HTML-rapport nodig heeft.
  **Lees dit** voordat je het rapport maakt. Voorbeeld: `assets/voorbeeld-analyse.json`.

De paden zijn relatief ten opzichte van de map van deze skill.

## Werkwijze

### 1. Invoer verzamelen (weinig vragen, verstandige standaarden)

Je hebt twee uitingen nodig: **A** (het vermeende origineel) en **B** (de latere of vermeende kopie).
Ze kunnen komen als geplakte tekst, geüploade bestanden (txt, docx, pdf, png, jpg, webp), of meerdere
foto's per uiting bij een 3D-voorwerp.

- **Wie is A?** Standaard: de uiting die de gebruiker "ons", "origineel", "eerst" of "mijn" noemt, of
  anders de eerst genoemde. Zijn datums bekend, dan is de oudste A. Is de volgorde echt onbekend, ga dan
  door met deze aanname en vermeld die bovenaan het rapport.
- **Context is welkom maar niet verplicht**: wie maakte A, wanneer, waar dook B op, kende de maker van
  B uiting A? Vraag hier niet om als je kunt beginnen; noem in het rapport wat de inschatting zou
  veranderen.
- Een link naar een webpagina mag je ophalen als je daar een tool voor hebt. Kun je een afbeelding niet
  ophalen, vraag dan om een upload.
- Stel hooguit één vraag, en alleen als je zonder antwoord echt niet verder kunt (bijv. er is maar één
  uiting aangeleverd).

### 2. Soort uiting bepalen

- **Tekst** → tekstscript.
- **2D-beeld** (foto, illustratie, logo, kaart, poster, verpakkingsvlak) → beeldscript.
- **3D-vorm** (product, meubel, figuur, verpakking als vorm), met meestal meerdere foto's per uiting →
  beeldscript met alle foto's van A na `--a` en alle foto's van B na `--b`.
- **Gemengd** (poster met veel tekst, webpagina, verpakking): beeldscript op het geheel; zet de tekst
  apart in twee bestanden en draai ook het tekstscript.

### 3. Objectieve meting (als je code kunt uitvoeren)

Sla aangeleverde teksten op als bestand als ze geplakt zijn. Draai dan:

```bash
python scripts/vergelijk_teksten.py A.txt B.txt            # .txt .md .docx .pdf
python scripts/vergelijk_beelden.py --a A1.jpg [A2.jpg ...] --b B1.jpg [B2.jpg ...] --out vergelijking
```

- Bij korte teksten (onder ~150 woorden) of slogans: gebruik `--min-woorden 4`.
- Bij beelden: **bekijk daarna zelf** `vergelijking/overzicht.png` en elk `paar_A*_B*.png`. De cijfers
  helpen, maar jouw waarneming van vorm, compositie en details is de eigenlijke analyse.
- Bij 3D: controleer of het script de juiste aanzichten aan elkaar koppelde; corrigeer zo nodig.
- Kan je geen code uitvoeren (bijvoorbeeld in een omgeving zonder Python), sla deze stap over, vergelijk
  handmatig en vermeld in het rapport dat er geen meting is gedaan.

### 4. Vergelijken per element

Volg `references/vergelijkingsmethode.md`:
- inventariseer de onderscheidende elementen van A (E1, E2, …) en geef elk een status
  (C creatief · S standaard · T technisch · I idee/stijl · D derden/publiek domein · ? onbekend);
- zoek elk element op in B (identiek · herkenbaar · verwant · afwezig) en noteer wat is veranderd;
- beschrijf wat B zelf toevoegt;
- noteer ontleningssignalen voor en tegen.

Wees concreet en controleerbaar: "de vijfpuntige ster met afgeronde punten staat in B linksboven in
plaats van rechtsboven en is groen in plaats van rood" is bruikbaar; "B heeft dezelfde vibe" niet.

### 5. Auteursrechtelijke duiding

Volg `references/juridisch-kader.md` en het schema daar:
1. Is A (het deel dat ertoe doet) een werk? Wijs de vrije en creatieve keuzes concreet aan.
2. Zijn die creatieve elementen herkenbaar overgenomen in B? (Mio/konektra; art. 13 Aw.)
3. Ontlening of zelfstandige schepping?
4. Beperkingen of nieuw werk – alleen wat in deze casus echt speelt.
5. Wie kan optreden? Benoem dit als A door een externe ontwerper of schrijver is gemaakt of als dat
   onbekend is (art. 1, 2, 7 en 8 Aw).
6. Andere routes in één regel elk (slaafse nabootsing, modellenrecht, merkenrecht), alleen als relevant.

Verwijs naar echte artikelen en uitspraken uit het referentiebestand; verzin geen bronnen. Vraagt de
casus om rechtspraak die daar niet staat en heb je zoektools (bijv. ICTRecht Knowledge of het web), zoek
dan gericht en noem de vindplaats.

### 6. Rapport maken: interactief HTML-rapport

Het standaardresultaat is één HTML-bestand dat de gebruiker in de browser opent. De inhoud volgt
`assets/rapport-sjabloon.md`; je schrijft die als JSON volgens `references/rapport-json.md`.
Schrijf in het Nederlands, zakelijk en helder. De kern staat in `in_het_kort`, de details in de elementen.

1. Schrijf `analyse.json` (zie `assets/voorbeeld-analyse.json`).
2. Draai het script met dezelfde bestanden als de meting:

```bash
python scripts/maak_rapport.py analyse.json --tekst A.txt B.txt [--min-woorden 4] --out rapport.html
python scripts/maak_rapport.py analyse.json --beeld-a A1.jpg [A2.jpg ...] --beeld-b B1.jpg [...] --out rapport.html
```

   Bij gemengde uitingen mag je `--tekst` en de beeldopties samen gebruiken. Het script controleert de
   JSON en meldt wat ontbreekt.
3. Lever het bestand op als download, met een passende naam (bijv. `na-aap-detector-kerstkaart.html`):
   - **Claude (claude.ai, Cowork):** sla het op in de uitvoermap (bijv. `/mnt/user-data/outputs/`) en
     deel het bestand; kun je het ook als artifact tonen, doe dat dan.
   - **ChatGPT:** sla het op in `/mnt/data/` en geef een downloadlink. Zeg dat de gebruiker het bestand
     opent in de browser; de interactie werkt niet in het voorbeeldvenster van de chat.
4. Zet in de chat alleen een korte samenvatting: de inschatting, twee of drie zinnen waarom, en het
   kerstoordeel. Herhaal niet het hele rapport.

**Zonder code-uitvoering:** kopieer de inhoud van `assets/rapport.html`, vervang `__RAPPORT_DATA__` door
de JSON en lever dat als HTML-bestand of artifact. De vergelijker ontbreekt dan, omdat er geen meting is.
Lukt ook dat niet, of vraagt de gebruiker om een tekstrapport (Word, e-mail, Markdown), schrijf het
rapport dan als tekst volgens `assets/rapport-sjabloon.md`.

Verder:
- Citeer in je eigen analyse alleen korte fragmenten (een zinsdeel, hooguit een zin) en verwijs naar
  zin- of alineanummers. De tekstvergelijker toont beide aangeleverde teksten volledig, met markeringen;
  dat is werkmateriaal. Zeg erbij dat de gebruiker het rapport alleen deelt met wie beide uitingen al mag
  zien, en niet publiceert.
- Geef een inschatting (hoog / middel / laag / onzeker) en zeg welke informatie die kan veranderen.
- De disclaimer staat standaard in het rapport.
- Wil de gebruiker een zakelijk of klantklaar rapport, laat dan `kerstoordeel` weg. Anders staat er
  een knop "Zakelijke weergave" in het rapport die de kerstelementen verbergt.

### 7. Kerstoordeel 🎄

Sluit af met een kerstbalmeter en een korte grappige zin die past bij deze casus. In het HTML-rapport
staat die in `kerstoordeel` (`ballen` 1 tot 5); in de chat en in een tekstrapport als één regel met de
emoji-meter hieronder. De meter
volgt je juridische inschatting, niet de ruwe scriptscore, zodat de grap altijd klopt met de inhoud.

| Meter | Betekenis | Voorbeeldtoon |
|---|---|---|
| 🔴⚪⚪⚪⚪ | geen overname van creatieve elementen | "Origineel als verse sneeuw." |
| 🔴🔴⚪⚪⚪ | zelfde idee of stijl, eigen uitwerking | "Zelfde kerstsfeer, eigen boom." |
| 🔴🔴🔴⚪⚪ | enkele creatieve elementen herkenbaar | "Hier heeft iemand bij de buren door het raam gekeken." |
| 🔴🔴🔴🔴⚪ | meerdere creatieve elementen herkenbaar | "Dit lijkt verdacht veel op het cadeau dat je vorig jaar zelf gaf." |
| 🔴🔴🔴🔴🔴 | (vrijwel) integrale overname | "Fotokopie van je verlanglijstje." |

Varieer de zin en maak hem specifiek (bijv. over het rendier, de ster of de oliebol in de uitingen).
Laat het kerstoordeel weg als de gebruiker vraagt om een zakelijk of klantklaar rapport.

## Valkuilen

- **Score ≠ oordeel.** Een hoge beeldscore bij twee productfoto's op witte achtergrond kan vooral de
  achtergrond meten; een lage score kan een ingekleurde kopie missen. Kijk altijd zelf.
- **Idee ≠ uitwerking.** Twee kerstkaarten met een rendier delen een idee; dezelfde eigenzinnige
  rendiertekening is iets anders.
- **Clichés tellen niet.** Gedeelde standaardformuleringen in voorwaarden of een "Fijne feestdagen en
  een gezond nieuwjaar" bewijzen niets.
- **Verschillen redden B niet automatisch.** Als creatieve elementen herkenbaar terugkomen, maakt een
  andere kleur of extra element de overname niet ongedaan.
- **Ontbrekend aanzicht.** Heeft B voor een 3D-vorm geen foto van een aanzicht waar een creatief
  element van A zit, markeer dat element met '?' en vraag dat aanzicht in de vervolgstappen op.
- **Wie was eerst?** Zonder datums is de rolverdeling A/B een aanname. Zeg dat.
- **Geen persoonsgegevens nodig.** Noem makers alleen als de gebruiker ze aanlevert en het ertoe doet.
